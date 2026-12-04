"""Peru: INEI Censos Nacionales 2017 by district (1,874), fitted to the 2025 census national shares.

Before (Dec 2026) Peru was a Tier 4 country: `national_targets.csv` (2025 census, national only)
fitted to the GREG homeland map, plus `relocate` rows for Lima, Arequipa and the 2025 Afro-Peruvian
departments. Now:

- Counts per district: ethnic self-identification of people aged 12+ (P25, Redatam CPV2017DI,
  crosstab Distrito x P25), applied to all ages as the national targets do.
  * "Nativo o indígena de la Amazonía" and "Parte de otro pueblo indígena u originario" are split
    over named Amazonian peoples by the district's mother tongues (P11, ages 3+): Asháninka ->
    ind.ashaninka, Awajún -> ind.awajun, ... Districts without Amazonian native speakers put
    Amazonian natives in ind.other_amazonian and "other people" in ind.other_andean.
  * Other / don't know -> unk.no_response (resolve spreads it over the district's stated mix).
  * Nikkei -> eas.japanese, Tusán -> eas.han.unspecified.
- National totals: the district shares are raked (IPF) to the 2025 census national shares in
  `national_targets.csv`, with each district's 2025 grid population as row total, so Lima's 43
  districts keep their 2017 contrast while the country moves to 2025 (Quechua 22% -> 16%, Afro 3.6%
  -> 6.0%). The Amazonian peoples are one category in the rake (their 2025 total, 1.5%).
- Immigrants: the 5% of foreigners in the targets are mostly post-2017 Venezuelans. The
  second-generation overlay raises the Venezuelan groups to the UN DESA 2024 stock (1.60 M) for
  every adapter country; other origins (208k: Argentina, Colombia, Bolivia, Chile, Spain ...) are
  added here with each origin's mix, placed by the district's 2017 speakers of a foreign mother
  tongue. Natives are raked to the rest of each district.

Boundaries: OCHA COD-AB Peru ADM3 (IGN 2020; 1,873 districts, ubigeo pcodes), matched by
department / province / district name (Mazamari and Pangoa share one polygon).
"""
from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
RAW = ROOT / "data" / "raw" / "per" / "fine"
ISO3, SOURCE_ID, YEAR = "PER", "PER_CPV2017_district", 2017

P25 = {
    "Quechua": "Q", "Aimara": "AY", "Nativo o indígena de la amazonía": "AMZ",
    "Parte de otro pueblo indígena u originario": "OTH_IND",
    "Negro, moreno, zambo, mulato / pueblo afroperuano o afrodescendiente": "AFRO",
    "Blanco": "WHITE", "Mestizo": "MEST", "Otro": "UNK", "No sabe /  No responde": "UNK",
    "Nikkei": "NIK", "Tusán": "TUS",
}
LEAF = {"Q": "ind.quechua", "AY": "ind.aymara", "AFRO": "afd.afro_peruvian", "WHITE": "edn.blanco_per",
        "MEST": "mix.mestizo_per", "UNK": "unk.no_response", "NIK": "eas.japanese", "TUS": "eas.han.unspecified"}
# P11 Amazonian mother tongues -> leaves (others -> ind.other_amazonian)
LANG = {
    "Ashaninka": "ind.ashaninka", "Awajún / Aguaruna": "ind.awajun", "Shipibo - Konibo": "ind.shipibo_konibo",
    "Shawi/Chayahuita": "ind.shawi", "Matsigenka/Machiguenga": "ind.matsigenka", "Kichwa": "ind.kichwa.amazonian",
    "Tikuna": "ind.tikuna", "Nomatsigenga": "ind.nomatsigenga", "Achuar": "ind.achuar", "Wampis": "ind.wampis",
    "Yine": "ind.yine", "Kakataibo": "ind.kakataibo", "Matses": "ind.matses", "Urarina": "ind.other_amazonian",
    "Kukama kukamiria": "ind.kukama", "Yanesha": "ind.yanesha", "Kandozi-Chapra": "ind.kandozi",
    "Yagua": "ind.yagua", "Secoya": "ind.siona_secoya",
}
NOT_AMAZONIAN = {"Castellano", "Quechua", "Aimara", "Jaqaru", "Portugués", "Otra lengua extranjera",
                 "Lengua de señas peruanas", "No escucha, ni habla", "No sabe / No responde", "Total",
                 "Otra lengua nativa u originaria"}
FOREIGN_TONGUE = {"Portugués", "Otra lengua extranjera"}
# 2025 targets -> rake categories (the Amazonian leaves form one category)
TARGET_CAT = {"mix.mestizo_per": "MEST", "ind.quechua": "Q", "edn.blanco_per": "WHITE", "afd.afro_peruvian": "AFRO",
              "unk.no_response": "UNK", "ind.aymara": "AY", "ind.other_amazonian": "IND", "ind.ashaninka": "IND",
              "ind.awajun": "IND", "ind.shipibo_konibo": "IND", "eas.japanese": "NIK", "eas.han.unspecified": "TUS"}
# Ministerio de Cultura / INEI, "Identificación étnica en el Perú" (Censos Nacionales 2025), departments
# with the largest share of the country's indigenous (Quechua, Aimara, other peoples) and Afro-Peruvian
# people. Lima = Lima Metropolitana + Lima Provincias (department 15; Callao is 07).
DEPT_2025 = {("Q", "AY", "IND"): {"21": 0.162, "15": 0.137, "08": 0.136, "05": 0.086, "04": 0.063},
             ("AFRO",): {"20": 0.216, "13": 0.153, "15": 0.133, "06": 0.121, "14": 0.104}}
NAME_FIX = {("ayacucho", "victor fajardo", "hualla"): "huaya", ("lima", "huarochiri", "san pedro de laraos"): "laraos",
            ("junin", "satipo", "mazamari"): "mazamari pangoa", ("junin", "satipo", "pangoa"): "mazamari pangoa"}


def _fix(s: str) -> str:
    try:
        return s.encode("latin-1").decode("utf-8")       # Redatam output: UTF-8 read as Latin-1
    except (UnicodeEncodeError, UnicodeDecodeError):
        return s


def _n(s) -> str:
    s = _fix(str(s))
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return s.replace("maraaon", "maranon").replace("zuaiga", "zuniga")


def _key(dep, prov, dist) -> tuple[str, str, str]:
    d, p, x = _n(dep), _n(prov), _n(dist)
    if d.startswith("prov constitucional del callao"):
        d, p = "callao", "callao"
    x = NAME_FIX.get((d, p, x), x)
    return d, p, x


def read_tables() -> tuple[pd.DataFrame, pd.DataFrame]:
    out = []
    for f in ("cpv2017_p25_etnia_distrito.csv.gz", "cpv2017_p11_lengua_materna_distrito.csv.gz"):
        t = pd.read_csv(RAW / f)
        t["category"] = t["category"].map(_fix)
        t["key"] = [_key(*r) for r in zip(t.departamento, t.provincia, t.distrito)]
        out.append(t)
    return out[0], out[1]


def districts() -> gpd.GeoDataFrame:
    g = gpd.read_parquet(RAW / "cod" / "per_adm3_s20m.parquet")
    g["key"] = [(_n(a), _n(b), _n(c)) for a, b, c in zip(g.adm1_name, g.adm2_name, g.adm3_name)]
    g["geometry"] = g.geometry.make_valid()
    return g


def amazonian_split(p11: pd.DataFrame) -> pd.DataFrame:
    """unit x leaf shares of Amazonian natives, from Amazonian mother tongues."""
    a = p11[~p11.category.isin(NOT_AMAZONIAN)].copy()
    a["leaf"] = a.category.map(LANG).fillna("ind.other_amazonian")
    s = a.groupby(["unit_id", "leaf"])["count"].sum()
    s = s[s > 0]
    return (s / s.groupby(level=0).transform("sum")).rename("w").reset_index()


def build(units: gpd.GeoDataFrame | None = None, gpop: pd.Series | None = None):
    from pipeline.rake import grid_pop, migrant_counts, place_chunks, post_census_stock, rake_margins, rake_to_final
    p25, p11 = read_tables()
    g = districts() if units is None else units
    k2u = dict(zip(g.key, g.adm3_pcode))
    for t in (p25, p11):
        t["unit_id"] = t.key.map(k2u)
        if t.unit_id.isna().any():
            raise ValueError(f"districts without polygon: {sorted(set(t.key[t.unit_id.isna()]))[:10]}")
    p25 = p25[p25.category != "Total"].copy()
    p25["cat"] = p25.category.map(P25)
    if p25.cat.isna().any():
        raise ValueError(f"unmapped P25 categories {sorted(p25.category[p25.cat.isna()].unique())}")
    seed = p25.pivot_table(index="unit_id", columns="cat", values="count", aggfunc="sum", fill_value=0)
    seed["IND"] = seed.AMZ + seed.OTH_IND
    # 2025 grid population per district; foreigners other than Venezuelans placed by 2017 speakers of
    # a foreign mother tongue
    if gpop is None:
        gpop = grid_pop(ISO3, g, id_col="adm3_pcode", urban=True)
    gpop = gpop.groupby(level=0).sum()
    urban = gpop["urban"].reindex(seed.index, fill_value=0.0)
    gpop = gpop["pop"]
    mig = migrant_counts(ISO3, exclude={"VEN"})
    ft = p11[p11.category.isin(FOREIGN_TONGUE)].groupby("unit_id")["count"].sum()
    ft = (ft / ft.sum()).reindex(seed.index, fill_value=0.0)
    mig_tot = sum(mig.values())
    native = (gpop.reindex(seed.index, fill_value=0.0) - ft * mig_tot).clip(lower=0.0)
    tg = pd.read_csv(HERE / "national_targets.csv")
    tg["cat"] = tg.group_id.map(TARGET_CAT)
    cols = tg.dropna(subset=["cat"]).groupby("cat").share.sum()
    # fitted so that the totals come out at the targets after the overlay adds the Venezuelans
    X = rake_to_final(seed.drop(columns=["AMZ", "OTH_IND"]), native, cols, urban, post_census_stock(ISO3))
    # 2025 census: the five departments with the most indigenous and the most Afro-Peruvian people
    cf = X.sum(0)
    margins = []
    for cats, deps in DEPT_2025.items():
        tot = float(cf[list(cats)].sum())
        for dep, share in deps.items():
            margins.append(([u for u in X.index if u[2:4] == dep], list(cats), share * tot))
    X = rake_margins(X, native, cf, margins)
    long = X.stack().rename("count").reset_index()
    long.columns = ["unit_id", "c", "count"]
    rows = [long[long.c != "IND"].assign(group_id=lambda d: d.c.map(LEAF))]
    # indigenous (Amazonian natives + other peoples) -> named Amazonian peoples by mother tongue
    ind = long[long.c == "IND"].merge(seed[["AMZ", "OTH_IND"]].reset_index(), on="unit_id")
    tot = (ind.AMZ + ind.OTH_IND).replace(0, np.nan)
    ind["n_amz"], ind["n_oth"] = ind["count"] * ind.AMZ / tot, ind["count"] * ind.OTH_IND / tot
    sp = amazonian_split(p11)
    has = set(sp.unit_id)
    a = ind[ind.unit_id.isin(has)]
    a = a.assign(n=a.n_amz + a.n_oth).merge(sp, on="unit_id")
    rows.append(pd.DataFrame({"unit_id": a.unit_id, "group_id": a.leaf, "count": a.n * a.w}))
    b = ind[~ind.unit_id.isin(has)]
    rows.append(pd.DataFrame({"unit_id": b.unit_id, "group_id": "ind.other_amazonian", "count": b.n_amz}))
    rows.append(pd.DataFrame({"unit_id": b.unit_id, "group_id": "ind.other_andean", "count": b.n_oth}))
    rows.append(place_chunks(ft, mig, quantum=20.0))
    counts = pd.concat([r[["unit_id", "group_id", "count"]] for r in rows], ignore_index=True)
    counts = counts[counts["count"] > 0].copy()
    counts["basis"] = np.where(counts.group_id.isin(mig.keys()), "birthplace", "self_id")
    counts["confidence"] = np.where(counts.group_id.isin(mig.keys()), "medium", "high")
    counts.loc[counts.group_id == "unk.no_response", "basis"] = "self_id"
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    return counts, p25.groupby("unit_id")["count"].sum(), gpop


def run():
    from pipeline.build import AdapterResult
    g = districts()
    counts, pop12, gpop = build(g)
    units = g.rename(columns={"adm3_pcode": "unit_id", "adm3_name": "name"})[["unit_id", "name", "geometry"]].copy()
    units["admin_level"] = 3
    units["source_pop"] = units.unit_id.map(counts.groupby("unit_id")["count"].sum()).fillna(0.0)
    meta = {"sources": ["INEI Censos Nacionales 2017 (CPV2017DI Redatam): P25 by district, P11 by district",
                        "Censos Nacionales 2025 national shares (national_targets.csv)", "UN DESA 2024 migrant stock"],
            "unit_level": "district (1,873 polygons; 1,874 census districts)", "boundaries": "OCHA COD-AB PER ADM3 (IGN 2020)",
            "census_pop_12plus_2017": int(pop12.sum()), "grid_pop": round(float(gpop.sum()))}
    return AdapterResult(counts=counts, units=units, meta=meta)
