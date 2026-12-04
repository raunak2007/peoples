"""Costa Rica: X Censo Nacional de Población 2011 (INEC) by distrito (472).

Before (Dec 2026) Costa Rica was a Tier 4 country: `national_targets.csv` (census 2011 national
shares) on the homeland map. Now each distrito has its own census composition:

- Ethnicity: INEC's ethnic-racial indicators by cantón and distrito (Censo 2011, Cuadro 4: % indígena,
  afrodescendiente, mulata, china, blanca o mestiza; the rest is "otro", "ninguna" and not stated).
  * Indígena -> the eight Indigenous peoples. The 24 indigenous territories' indigenous population
    with a stated people (INEC, "Territorios indígenas", Censo 2011, Cuadros 1 and 2;
    `indigenous_territories_2011.csv`) goes to the territory's distritos (split by the number of the
    territory's communities in each distrito), up to the distrito's indigenous count. The rest of each
    distrito's indigenous people are split over the peoples by iterative fitting to the national 2011
    totals of each people outside the territories (rows: the distrito's indigenous people outside
    territories), seeded by where each people's territories are (same cantón 1, same province 0.25,
    elsewhere 0.02; Chorotega: all of Guanacaste). Indigenous people of other countries and of no
    stated people (34,514) -> ind.other_isthmo_caribbean, spread like the remainder.
  * Afrodescendiente (negro/a, afrodescendiente) -> afd.afro_costa_rican; mulato/a -> mix.mulato_cri;
    chino/a -> eas.han.unspecified (less the China-, Taiwan-, Hong Kong- and Macao-born of the distrito,
    who are counted by birthplace); otro / ninguna / no declarado -> unk.no_response (spread over the
    unit's mix by resolve).
  * Blanco o mestizo is one census category. It is split white / mestizo with the national ratio of
    `national_targets.csv` (seu.white_cri 36.0% vs mix.mestizo_cri 40.1% of the population: LAPOP
    AmericasBarometer 2026 white 38% less ~2 points of white immigrants), the same in every distrito,
    so the white overlay (latam_selfid.csv) need not take whites from mulato and Nicaraguan leaves
    (audit 5). No source gives the white share below national level.
- Foreign-born (385,899): the Redatam frequency of country of birth (P05C) by distrito, each country
  with its own ethnic mix (`pipeline.origin.origin_mix`, with taxonomy/diaspora_overrides.csv; EPR 2021
  shares when the origin has no build; unk.foreign_unspecified as a last resort). The census's
  ethnic answers include the foreign-born; they are taken out of "blanco o mestizo", mulato and
  "other" in proportion (their answers are not tabulated by birthplace), and out of "chino" for the
  China-born first. Growth since 2011 (Nicaraguans since 2018, Venezuelans) is added by the growth
  and second-generation overlays (taxonomy/overlays/growth_since_census.csv), not here.

Boundaries: geoBoundaries gbOpen CRI ADM3 (INEC 2022 distritos, 492 polygons, CC BY 4.0), dissolved
to the 472 distritos of 2011 (`prep_boundaries.py`; the 20 distritos created since 2011 join the
2011 distrito they share the longest border with inside their cantón;
`distritos_2022_to_2011.csv`). The census population of each distrito is rescaled to the 2025 grid.
"""
from __future__ import annotations

import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
RAW = ROOT / "data" / "raw" / "cri" / "fine"
BND = ROOT / "data" / "raw" / "cri" / "bound"
ISO3, SOURCE_ID, YEAR = "CRI", "CRI_Censo2011_distrito", 2011
ETH_FILE = "ethnic_indicators_by_distrito_2011.xlsx"
BIRTH_FILE = "country_of_birth_by_distrito_2011.xlsx"

# Censo 2011, people by Indigenous people (pueblo) of self-identification, whole country (INEC via
# CEPAL CR_IndicProvinciales_2011; same figures as national_targets.csv before scaling): 69,629 of
# the 104,143 Indigenous people named one of the eight Costa Rican peoples.
PUEBLO_2011 = {"ind.bribri": 18198, "ind.cabecar": 16985, "ind.chorotega": 11442, "ind.ngabe": 9543,
               "ind.brunca": 5555, "ind.huetar": 3461, "ind.naso": 2665, "ind.maleku": 1780}
OTHER_IND = "ind.other_isthmo_caribbean"
CHINESE_BIRTH = {"CHN", "TWN", "HKG", "MAC"}


def _n(s) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z ]", "", s).strip()


def _xlsx_rows(name: str) -> list[list]:
    import openpyxl
    wb = openpyxl.load_workbook(RAW / name, read_only=True, data_only=True)
    return [[x for x in r if x is not None] for r in wb.worksheets[0].iter_rows(values_only=True)]


@lru_cache(maxsize=1)
def read_birth() -> tuple[pd.DataFrame, pd.DataFrame]:
    """(distritos: code, name, native, foreign, pop; long: code, country, n) from the Redatam output."""
    rows = _xlsx_rows(BIRTH_FILE)
    dist, long, cur = [], [], None
    for v in rows:
        if not v:
            continue
        if isinstance(v[0], str) and v[0].strip() == "RESUMEN":
            break                                   # national summary block at the end
        if isinstance(v[0], str) and v[0].startswith("AREA #"):
            cur = {"code": v[0].split("#")[1].strip(), "name": v[1] if len(v) > 1 else "", "native": 0, "foreign": 0}
            dist.append(cur)
            continue
        if cur is None:
            continue
        if v[0] == "No Aplica :":
            cur["native"] = int(v[1])               # P05C applies to the foreign-born only
        elif v[0] == "Total" and len(v) > 1:
            cur["foreign"] = int(v[1])
        elif len(v) >= 2 and isinstance(v[1], (int, float)) and v[0] != "P05C Código de País":
            long.append((cur["code"], v[0], float(v[1])))
    d = pd.DataFrame(dist)
    d["pop"] = d.native + d.foreign
    lg = pd.DataFrame(long, columns=["code", "country", "n"])
    chk = lg.groupby("code").n.sum().reindex(d.code).fillna(0).to_numpy()
    if np.abs(chk - d.foreign.to_numpy()).max() > 0.5:
        raise ValueError("country-of-birth counts do not add up to the distrito totals")
    return d, lg


@lru_cache(maxsize=1)
def read_ethnic() -> pd.DataFrame:
    """Percentages by 2011 distrito code. The table lists cantón totals (first row after a blank
    line) then the distritos, in INEC code order; codes come from the country-of-birth file."""
    rows = _xlsx_rows(ETH_FILE)
    start = next(i for i, v in enumerate(rows) if v and v[0] == "Distrito") + 1
    ents, canton, new = [], None, True
    for v in rows[start:]:
        if not v:
            new = True
            continue
        if new:
            new = False
            if len(v) > 1:
                canton = v[0]                       # cantón total row (skipped)
            continue
        ents.append((canton, v[0], *[float(x) for x in v[1:6]]))
    e = pd.DataFrame(ents, columns=["canton", "name", "IND", "AFRO", "MUL", "CHN", "WM"])
    d, _ = read_birth()
    if len(e) != len(d):
        raise ValueError(f"{len(e)} distritos in the ethnic table, {len(d)} in the birthplace table")
    import difflib
    # two spellings differ between the tables (Rincón de Sabanilla / Rincón Sabanilla, Puerto / Puente Carrillo)
    bad = [(a, b) for a, b in zip(e.name, d.name) if difflib.SequenceMatcher(None, _n(a), _n(b)).ratio() < 0.85]
    if bad:
        raise ValueError(f"distrito order differs between the two tables: {bad[:5]}")
    e["code"] = d.code.to_numpy()
    return e.set_index("code")


def white_ratio() -> float:
    t = pd.read_csv(HERE / "national_targets.csv").set_index("group_id").share
    return float(t["seu.white_cri"] / (t["seu.white_cri"] + t["mix.mestizo_cri"]))


@lru_cache(maxsize=1)
def _leaves() -> frozenset:
    from pipeline.build import leaf_table
    lt = leaf_table()
    return frozenset(lt.index[lt["leaf"]])


def origin_shares(origin: str) -> tuple[dict, str]:
    """Origin country's ethnic mix: its own build (with diaspora overrides), else EPR 2021 shares."""
    from pipeline.model_tier4 import epr_targets
    from pipeline.origin import origin_mix
    leaves = _leaves()
    m = {g: s for g, s in (origin_mix(origin, destination=ISO3) or {}).items() if g in leaves}
    if m:
        t = sum(m.values())
        return {g: s / t for g, s in m.items()}, "build_or_override"
    e = {g: s for g, s in epr_targets().get(origin, {}).items() if g in leaves}
    if e and sum(e.values()) > 0:
        t = sum(e.values())
        return {g: s / t for g, s in e.items()}, "epr2021"
    return {"unk.foreign_unspecified": 1.0}, "fallback"


def indigenous_split(ind: pd.Series, canton_of: pd.Series) -> tuple[pd.DataFrame, dict]:
    """distrito x people counts summing to `ind` per distrito (see module docstring)."""
    from pipeline.rake import rake
    terr = pd.read_csv(HERE / "indigenous_territories_2011.csv")
    key = {(_n(c), _n(d)): code for code, c, d in zip(canton_of.index, canton_of, read_ethnic().name)}
    terr["code"] = [key.get((_n(c), _n(d))) for c, d in zip(terr.canton, terr.distrito)]
    if terr.code.isna().any():
        raise ValueError(f"territory distritos not found: {terr[terr.code.isna()][['canton', 'distrito']].values.tolist()}")
    peoples = list(PUEBLO_2011)
    T = pd.DataFrame(0.0, index=ind.index, columns=peoples)
    for t, g in terr.groupby("territorio"):
        want = (g.communities / g.communities.sum() * g.indigenous_with_pueblo_territory.iloc[0]).to_numpy()
        T.loc[g.code.to_numpy(), g.group_id.iloc[0]] += want
    # a distrito cannot hold more territory people than its indigenous count; the excess goes to the
    # territory's other distritos with room, else stays with the people's national remainder
    for _ in range(3):
        tot = T.sum(1)
        over = (tot - ind).clip(lower=0.0)
        if over.sum() < 1:
            break
        f = (1 - over / tot.replace(0, np.nan)).fillna(1.0)
        moved = T.mul(1 - f, axis=0).sum(0)
        T = T.mul(f, axis=0)
        room = (ind - T.sum(1)).clip(lower=0.0)
        for p, amt in moved.items():
            cand = terr.loc[terr.group_id == p, "code"].unique()
            r = room.reindex(cand).fillna(0.0)
            if r.sum() > 0:
                add = r / r.sum() * min(amt, r.sum())
                T.loc[add.index, p] += add.to_numpy()
                room.loc[add.index] -= add.to_numpy()
    R = (ind - T.sum(1)).clip(lower=0.0)
    out_p = pd.Series({p: max(PUEBLO_2011[p] - T[p].sum(), 0.0) for p in peoples})
    other = R.sum() - out_p.sum()
    if other < 0:
        out_p *= R.sum() / out_p.sum()
        other = 0.0
    cols = pd.concat([out_p, pd.Series({OTHER_IND: other})])
    prov = pd.Series(ind.index.str[0], index=ind.index)
    cant = pd.Series(ind.index.str[:3], index=ind.index)
    seed = pd.DataFrame(0.02, index=ind.index, columns=cols.index)
    for p in peoples:
        codes = terr.loc[terr.group_id == p, "code"]
        seed.loc[cant.isin(set(codes.str[:3])), p] += 1.0
        seed.loc[prov.isin(set(codes.str[0])), p] += 0.25
    seed.loc[prov == "5", "ind.chorotega"] += 1.0          # Guanacaste: the Chorotega region
    seed[OTHER_IND] = 1.0
    X = rake(seed, R, cols)
    out = X.add(T.reindex(columns=X.columns, fill_value=0.0), fill_value=0.0)
    info = {"in_territories": round(float(T.values.sum())), "outside": round(float(R.sum())),
            "other_or_foreign_indigenous": round(float(other))}
    return out, info


def build():
    d, lg = read_birth()
    e = read_ethnic()
    d = d.set_index("code")
    pop = d["pop"].astype(float)
    E = e[["IND", "AFRO", "MUL", "CHN", "WM"]].mul(pop, axis=0) / 100.0
    E["OTH"] = (pop - E.sum(1)).clip(lower=0.0)
    xw = pd.read_csv(HERE / "country_iso3.csv")
    lg["iso3"] = lg.country.map(dict(zip(xw.country_es, xw.iso3)))
    if lg.iso3.isna().any():
        raise ValueError(f"countries without ISO3: {sorted(lg.country[lg.iso3.isna()].unique())}")
    # foreign-born out of the ethnic categories: China-born from "chino" first, the rest from
    # "blanco o mestizo", mulato and other in proportion
    fb = lg.groupby("code").n.sum().reindex(E.index, fill_value=0.0)
    fchn = lg[lg.iso3.isin(CHINESE_BIRTH)].groupby("code").n.sum().reindex(E.index, fill_value=0.0)
    take_chn = np.minimum(fchn, E.CHN)
    E["CHN"] -= take_chn
    rest = fb - take_chn
    pool = E[["WM", "MUL", "OTH"]].sum(1)
    f = (rest / pool.replace(0, np.nan)).clip(upper=1.0).fillna(0.0)
    E[["WM", "MUL", "OTH"]] = E[["WM", "MUL", "OTH"]].mul(1 - f, axis=0)
    left = (rest - pool).clip(lower=0.0)          # distritos where the foreign-born exceed that pool
    if left.sum() > 0:
        p2 = E[["AFRO", "IND"]].sum(1)
        g2 = (left / p2.replace(0, np.nan)).clip(upper=1.0).fillna(0.0)
        E[["AFRO", "IND"]] = E[["AFRO", "IND"]].mul(1 - g2, axis=0)
    r = white_ratio()
    canton_of = e["canton"]
    ind, ind_info = indigenous_split(E["IND"], canton_of)
    rows = []
    for col, gid, basis, conf in [("AFRO", "afd.afro_costa_rican", "self_id", "high"), ("MUL", "mix.mulato_cri", "self_id", "high"),
                                  ("CHN", "eas.han.unspecified", "self_id", "high"), ("OTH", "unk.no_response", "self_id", "medium")]:
        rows.append(pd.DataFrame({"unit_id": E.index, "group_id": gid, "count": E[col].to_numpy(), "basis": basis, "confidence": conf}))
    rows.append(pd.DataFrame({"unit_id": E.index, "group_id": "mix.mestizo_cri", "count": E.WM.to_numpy() * (1 - r),
                              "basis": "self_id", "confidence": "medium"}))
    rows.append(pd.DataFrame({"unit_id": E.index, "group_id": "seu.white_cri", "count": E.WM.to_numpy() * r,
                              "basis": "modelled", "confidence": "low"}))
    il = ind.stack().rename("count").reset_index()
    il.columns = ["unit_id", "group_id", "count"]
    il["basis"] = "self_id"
    il["confidence"] = np.where(il.group_id == OTHER_IND, "low", "medium")
    rows.append(il)
    how = {}
    mig = []
    for o, g in lg.groupby("iso3"):
        mix, h = origin_shares(o)
        how[o] = h
        for gid, s in mix.items():
            mig.append(pd.DataFrame({"unit_id": g.code.to_numpy(), "group_id": gid, "count": g.n.to_numpy() * s}))
    m = pd.concat(mig, ignore_index=True)
    m["basis"], m["confidence"] = "birthplace", "medium"
    rows.append(m)
    counts = pd.concat(rows, ignore_index=True)
    counts = counts[counts["count"] > 1e-6].copy()
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    tot = counts.groupby("unit_id")["count"].sum().reindex(pop.index)
    if (tot - pop).abs().max() > 1.0:
        raise ValueError("unit counts do not add up to the census population")
    info = {"census_pop": int(pop.sum()), "foreign_born": int(fb.sum()), "white_ratio_of_blanco_mestizo": round(r, 4),
            "indigenous": ind_info, "origin_mix_source": {k: v for k, v in how.items() if v != "build_or_override"}}
    return counts, info


def units():
    import geopandas as gpd
    u = gpd.read_parquet(BND / "cri_distritos2011.parquet")
    d, _ = read_birth()
    u = u.merge(d[["code", "name", "pop"]].rename(columns={"code": "unit_id"}), on="unit_id", how="inner")
    u["admin_level"] = 3
    u["source_pop"] = u["pop"].astype(float)
    return gpd.GeoDataFrame(u[["unit_id", "name", "admin_level", "source_pop", "geometry"]], crs=4326)


def run():
    from pipeline.build import AdapterResult
    counts, info = build()
    u = units()
    if set(u.unit_id) != set(counts.unit_id):
        raise ValueError(f"distritos without polygon: {sorted(set(counts.unit_id) - set(u.unit_id))[:10]}")
    meta = {"sources": ["INEC Costa Rica, X Censo Nacional de Población 2011: indicadores étnico-raciales por distrito (Cuadro 4)",
                        "INEC Costa Rica, Censo 2011 Redatam: población por país de nacimiento (P05C) según distrito",
                        "INEC Costa Rica, Censo 2011: Territorios indígenas (2013), Cuadros 1 and 2",
                        "geoBoundaries gbOpen CRI ADM3 (INEC 2022 distritos), dissolved to the 2011 distritos"],
            "unit_level": "distrito (472, census 2011)", **info}
    return AdapterResult(counts=counts, units=u, meta=meta)
