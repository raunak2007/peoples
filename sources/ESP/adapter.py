"""Spain: INE Censo anual de población, 1 January 2026, population by sección censal and country of
birth (principales países), Tier 3.

Per sección censal (36,701): born in Spain -> seu.spanish (residual, brief section 5; Basques,
Catalans, Galicians and Gitanos are not counted by any source, so rule 8 keeps them in the residual
and the overlays add them). 14 named birth countries -> their country's ethnic mix
(pipeline.origin.origin_mix). The five remainders of each section ("Otros países de Europa / África
/ América / Asia", "Oceanía") are split two-level by country of birth in the same census:
- the 151 provincial capitals and main cities: INE table 68548 (municipio x 60 birth countries);
- other municipios: INE table 68525 (province x 102 birth countries), minus those cities;
- "Otros países de X" left in those tables: UN DESA 2024 migrant stock in European destinations.
Country of birth, not nationality (owner decision, Dec 2026): naturalised Latin Americans and
Moroccans are counted by origin; people born in Venezuela, Argentina, Cuba ... take that country's
mix whatever their nationality.
Units: INE seccionado 1 Jan 2025 (republished by Esri España, CC BY 4.0) with the sections created
for 2026 merged into the 2025 section they were split from; rescaled to the grid per province.
"""
from __future__ import annotations

import csv
import glob
import gzip
import json
import sys
from functools import lru_cache
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "esp"
CENSO = RAW / "city" / "censo2026"
SECC = RAW / "city" / "secciones2025" / "secciones2025_esri.parquet"
ISO3 = "ESP"
SOURCE_ID = "ESP"
YEAR = 2026
MAJORITY = "seu.spanish"
ROUND_BELOW = 1.0     # rows under one person: systematic rounding per (municipio, leaf), see _round_small

# INE birth-country names (tables 68525, 68548 and the section tables) -> ISO3
NAME_ISO = {
    "España": "ESP", "Austria": "AUT", "Bélgica": "BEL", "Bulgaria": "BGR", "Dinamarca": "DNK", "Finlandia": "FIN",
    "Francia": "FRA", "Grecia": "GRC", "Hungría": "HUN", "Irlanda": "IRL", "Italia": "ITA", "Países Bajos": "NLD",
    "Polonia": "POL", "Portugal": "PRT", "Alemania": "DEU", "Rumanía": "ROU", "Suecia": "SWE", "Letonia": "LVA",
    "Estonia": "EST", "Lituania": "LTU", "República Checa": "CZE", "República Eslovaca": "SVK", "Croacia": "HRV",
    "Albania": "ALB", "Noruega": "NOR", "Andorra": "AND", "Reino Unido": "GBR", "Suiza": "CHE", "Ucrania": "UKR",
    "Moldavia": "MDA", "Belarús": "BLR", "Georgia": "GEO", "Armenia": "ARM", "Rusia": "RUS", "Serbia": "SRB",
    "Turquía": "TUR", "Angola": "AGO", "Argelia": "DZA", "Cabo Verde": "CPV", "Camerún": "CMR",
    "Costa de Marfil": "CIV", "Egipto": "EGY", "Etiopía": "ETH", "Gambia": "GMB", "Ghana": "GHA", "Guinea": "GIN",
    "Guinea-Bissau": "GNB", "Guinea Ecuatorial": "GNQ", "Mali": "MLI", "Marruecos": "MAR", "Mauritania": "MRT",
    "Nigeria": "NGA", "Sudáfrica": "ZAF", "Senegal": "SEN", "Túnez": "TUN", "Canadá": "CAN", "México": "MEX",
    "Estados Unidos de América": "USA", "Costa Rica": "CRI", "Cuba": "CUB", "El Salvador": "SLV",
    "Guatemala": "GTM", "Honduras": "HND", "Nicaragua": "NIC", "Panamá": "PAN", "República Dominicana": "DOM",
    "Argentina": "ARG", "Bolivia": "BOL", "Brasil": "BRA", "Colombia": "COL", "Chile": "CHL", "Ecuador": "ECU",
    "Paraguay": "PRY", "Perú": "PER", "Uruguay": "URY", "Venezuela": "VEN", "Bangladesh": "BGD", "China": "CHN",
    "Filipinas": "PHL", "India": "IND", "Indonesia": "IDN", "Iraq": "IRQ", "Irán": "IRN", "Israel": "ISR",
    "Jordania": "JOR", "Líbano": "LBN", "Japón": "JPN", "Nepal": "NPL", "Pakistán": "PAK", "Corea": "KOR",
    "Siria": "SYR", "Tailandia": "THA", "Vietnam": "VNM", "Kazajstán": "KAZ", "Australia": "AUS"}
# "Otros países de X" buckets -> region (members: the region's countries not named in that table)
BUCKET = {"Otros países de la Unión Europea": "EU", "Otros países de Europa": "EUR",
          "Otros países de África": "AFR", "Otros países de Centro América y Caribe": "CAM",
          "Otro país de Centro América y Caribe": "CAM", "Otros países de Sudamérica": "SAM",
          "Otros países de Asia": "ASIA", "Otros países de Oceanía": "OCE", "Oceanía": "OCE"}
# Section-table remainders -> regions they cover (minus the countries the section table names)
SECTION_REST = {"Otros países de Europa": ("EU", "EUR"), "Otros países de África": ("AFR",),
                "Otros países de América": ("NAM", "CAM", "SAM"), "Otros países de Asia": ("ASIA",),
                "Oceanía": ("OCE",)}
SECTION_NAMED = ["Francia", "Reino Unido", "Rumanía", "Ucrania", "Marruecos", "Cuba", "República Dominicana",
                 "Argentina", "Bolivia", "Colombia", "Ecuador", "Perú", "Venezuela", "China"]
INE_EUROPE_EXTRA = {"GEO", "ARM", "AZE"}   # INE lists Georgia and Armenia under Europe
FALLBACK = {
    "CHN": {"eas.han.unspecified": 1.0}, "RUS": {"eeu.russian": 1.0}, "USA": {"edn.american": 1.0},
    "CAN": {"edn.canadian": 1.0},
    "BRA": {"mix.pardo_bra": 0.453, "edn.branco_bra": 0.435, "afd.afro_brazilian": 0.102},
    "PER": {"mix.mestizo_per": 0.602, "ind.quechua": 0.223, "edn.blanco_per": 0.059, "afd.afro_peruvian": 0.036, "ind.aymara": 0.024},
    "ECU": {"mix.mestizo_ecu": 0.775, "mix.montubio": 0.077, "ind.kichwa.unspecified": 0.077, "afd.afro_ecuadorian": 0.048, "edn.blanco_ecu": 0.022},
    "GTM": {"mix.ladino_gtm": 0.56, "ind.central_american_indigenous_unspecified": 0.437},
}


# ---------------------------------------------------------------- regions

@lru_cache(maxsize=1)
def regions() -> dict[str, str]:
    """ISO3 -> INE region (EU, EUR, AFR, NAM, CAM, SAM, ASIA, OCE), from taxonomy/country_groups.csv."""
    g = pd.read_csv(ROOT / "taxonomy" / "country_groups.csv", dtype=str, keep_default_na=False)
    out = {}
    for r in g.itertuples():
        if r.iso3 == "ESP":
            continue
        if r.eu27_2020 == "1":
            out[r.iso3] = "EU"
        elif r.europe == "1" or r.iso3 in INE_EUROPE_EXTRA:
            out[r.iso3] = "EUR"
        elif r.continent == "Africa":
            out[r.iso3] = "AFR"
        elif r.iso3 in ("CAN", "USA"):
            out[r.iso3] = "NAM"
        elif r.continent == "Americas":
            out[r.iso3] = "SAM" if r.un_region == "South America" else "CAM"
        elif r.continent == "Asia":
            out[r.iso3] = "ASIA"
        else:
            out[r.iso3] = "OCE"
    return out


def members(regs, exclude) -> set[str]:
    return {i for i, r in regions().items() if r in regs and i not in exclude}


# ---------------------------------------------------------------- census tables

def _label_parts(nombre: str) -> tuple[str, str, str] | None:
    p = [t.strip() for t in nombre.split(". ")]
    rest = [t for t in p[1:] if t not in ("Todas las edades", "Dato base", "")]
    if len(rest) != 2 or rest[0] not in ("Total", "Hombres", "Mujeres"):
        return None
    return p[0], rest[0], rest[1]


def sections() -> pd.DataFrame:
    """Section x birth-country counts (wide; index = 10-digit section code), cached."""
    cache = ROOT / "data" / "interim" / ISO3 / "censo2026_nacim_secciones.parquet"
    if cache.exists():
        return pd.read_parquet(cache)
    rows = []
    files = sorted(glob.glob(str(CENSO / "nacim_*.json.gz"))) + sorted(glob.glob(str(CENSO / "nacim_*" / "chunk_*.json.gz")))
    for f in files:
        f = Path(f)
        table = (f.parent.name if f.name.startswith("chunk_") else f.name.split(".")[0]).split("_")[1]
        for x in json.load(gzip.open(f)):
            p = _label_parts(x["Nombre"])
            if p is None or p[1] != "Total" or " sección " not in p[0] or not x["Data"]:
                continue
            v = x["Data"][0]
            if v["Anyo"] != YEAR:
                continue
            rows.append((table, p[0], p[2], float(v["Valor"] or 0)))
    d = pd.DataFrame(rows, columns=["table", "geo", "cat", "n"]).drop_duplicates(["table", "geo", "cat"])
    # Codes from the same tables' metadata (DATOS_TABLA ...&tip=AM), matched on (table, name, total):
    # a few section names repeat inside a province (municipios of the same name).
    codes = pd.read_parquet(CENSO / "geo_codes_nacim.parquet")
    codes = codes[codes["var"] == "Secciones"][["table", "name", "total", "code"]]
    tot = d[d.cat == "Total"].merge(codes, left_on=["table", "geo", "n"], right_on=["table", "name", "total"], how="left")
    miss = tot.code.isna()
    if miss.any():  # sections missing from the metadata: municipio code + DDSSS
        mun = codes.assign(mname=codes.name.str.rsplit(" sección ", n=1).str[0], mun=codes.code.str[:5])
        mun = mun.drop_duplicates(["table", "mname"]).set_index(["table", "mname"]).mun
        for i in tot.index[miss]:
            mname, ddsss = tot.at[i, "geo"].rsplit(" sección ", 1)
            tot.at[i, "code"] = mun.get((tot.at[i, "table"], mname), "") + ddsss
    d = d.merge(tot[["table", "geo", "code"]], on=["table", "geo"])
    w = d.pivot_table(index="code", columns="cat", values="n", aggfunc="sum").fillna(0)
    w.index.name = "sec"
    w.columns.name = None
    cache.parent.mkdir(parents=True, exist_ok=True)
    w.to_parquet(cache)
    return w


def _detail(table: str, geo_var: str) -> pd.DataFrame:
    rows = []
    for x in json.load(gzip.open(CENSO / f"detail_{table}.json.gz")):
        md = {m["T3_Variable"]: m for m in x["MetaData"]}
        if md["Sexo"]["Nombre"] != "Total" or md["Nacionalidad"]["Nombre"] != "Total" or not x["Data"]:
            continue
        if geo_var in md:
            geo = md[geo_var]["Codigo"]
        elif "Total Nacional" in md:
            geo = "00"
        else:                       # autonomous-community rows (their codes look like province codes)
            continue
        rows.append((geo, md["Países"]["Nombre"], float(x["Data"][0]["Valor"] or 0)))
    return pd.DataFrame(rows, columns=["geo", "name", "n"])


@lru_cache(maxsize=1)
def _europe_stock() -> dict[str, float]:
    """Weights for countries no INE table names: UN DESA 2024 stock in European destinations."""
    sys.path.insert(0, str(ROOT))
    from pipeline.migrants import stock
    europe = {i for i, r in regions().items() if r in ("EU", "EUR")} | {"ESP"}
    w: dict[str, float] = {}
    for dest, orig in stock().items():
        if dest in europe:
            for o, v in orig.items():
                w[o] = w.get(o, 0.0) + v
    return w


def _expand(tab: dict[str, float], parent: dict[str, float]) -> dict[str, float]:
    """One table's counts (named countries and 'Otros países de X' buckets) -> counts by ISO3;
    each bucket is split over its members (region minus the countries this table names) in
    proportion to `parent`, else to the European-stock weights, else 'UNK'."""
    named = {NAME_ISO[n] for n in tab if n in NAME_ISO}
    out: dict[str, float] = {}
    for n, v in tab.items():
        if v <= 0 or n in ("Total", "España"):
            continue
        if n in NAME_ISO:
            out[NAME_ISO[n]] = out.get(NAME_ISO[n], 0.0) + v
            continue
        mem = members((BUCKET[n],), named)
        for src in (parent, _europe_stock()):
            w = {i: src.get(i, 0.0) for i in mem if src.get(i, 0.0) > 0}
            if w:
                break
        else:
            w = {"UNK": 1.0}
        t = sum(w.values())
        for i, x in w.items():
            out[i] = out.get(i, 0.0) + v * x / t
    return out


@lru_cache(maxsize=1)
def area_dists() -> tuple[dict[str, dict[str, float]], dict[str, str]]:
    """Foreign-born counts by ISO3 per mix area: 'M<municipio>' for the 151 cities of table 68548,
    'P<province>' for the rest of each province, 'NAT' for Spain; and municipio -> area."""
    prov = _detail("68525", "Provincias")
    city = _detail("68548", "Municipios")
    nat_iso = _expand(prov[prov.geo == "00"].set_index("name").n.to_dict(), {})
    pexp = {p: _expand(g.set_index("name").n.to_dict(), nat_iso)
            for p, g in prov[prov.geo != "00"].groupby("geo")}
    out: dict[str, dict[str, float]] = {"NAT": nat_iso}
    rest = {p: dict(v) for p, v in pexp.items()}
    area_of = {}
    for m, g in city.groupby("geo"):
        p = m[:2]
        e = _expand(g.set_index("name").n.to_dict(), pexp.get(p, nat_iso))
        out["M" + m] = e
        area_of[m] = "M" + m
        for i, v in e.items():
            rest[p][i] = rest[p].get(i, 0.0) - v
    for p, r in rest.items():
        r = {i: v for i, v in r.items() if v > 0}
        out["P" + p] = r if sum(r.values()) > 0 else pexp[p]
    return out, area_of


def rest_country_mix(area: str, cat: str) -> dict[str, float]:
    """Section remainder `cat` in a mix area -> shares by ISO3 (falling back to province, Spain)."""
    dists, _ = area_dists()
    named = {NAME_ISO[n] for n in SECTION_NAMED}
    mem = members(SECTION_REST[cat], named) | {"UNK"}
    for a in (area, "P" + area[1:3] if area.startswith("M") else None, "NAT"):
        if a is None or a not in dists:
            continue
        w = {i: v for i, v in dists[a].items() if i in mem and v > 0}
        if w:
            t = sum(w.values())
            return {i: v / t for i, v in w.items()}
    return {"UNK": 1.0}


# ---------------------------------------------------------------- crosswalk (per birth country)

def mix_for(iso3: str) -> tuple[dict[str, float], str, str]:
    sys.path.insert(0, str(ROOT))
    from pipeline.origin import origin_mix
    m = origin_mix(iso3, destination=ISO3)
    if m:
        return m, f"origin_mix({iso3})", "medium"
    if iso3 in FALLBACK:
        fb = FALLBACK[iso3]
        return {g: v / sum(fb.values()) for g, v in fb.items()}, f"fallback for {iso3} (no build yet)", "low"
    return {"unk.foreign_unspecified": 1.0}, f"no build for {iso3}", "low"


def write_crosswalk() -> None:
    import pycountry
    rows = []

    def add(src, label, mix, basis, conf, note):
        items = sorted(mix.items(), key=lambda x: -x[1])
        shares = [round(s, 8) for _, s in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        rows.extend([src, label, g, s, basis, conf, note] for (g, _), s in zip(items, shares))

    add("ES|ESP", "Born in Spain", {MAJORITY: 1.0}, "residual", "medium", "brief section 5: majority residual")
    dists, _ = area_dists()
    isos = sorted({i for d in dists.values() for i in d} | {NAME_ISO[n] for n in SECTION_NAMED})
    for iso in isos:
        if iso == "UNK":
            continue
        m, note, conf = mix_for(iso)
        c = pycountry.countries.get(alpha_3=iso)
        add(f"ES|{iso}", f"Born in {c.name if c else iso}", m, "birthplace", conf, note)
    add("ES|UNK", "Born abroad, country not identified", {"unk.foreign_unspecified": 1.0}, "birthplace", "low", "rule 7")
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


# ---------------------------------------------------------------- units

def units_and_parent(w: pd.DataFrame) -> tuple[gpd.GeoDataFrame, dict[str, str]]:
    """2025 section polygons; each 2026 section without a 2025 polygon is merged into the 2025
    section of its census district that lost the most people between 2025 and 2026 (the one it was
    split from)."""
    p = gpd.read_parquet(SECC).rename(columns={"Codigo": "unit_id", "Total": "pop2025"})
    have = set(p.unit_id)
    new = [s for s in w.index if s not in have]
    old = pd.DataFrame({"sec": [s for s in w.index if s in have]})
    old["drop"] = old.sec.map(p.set_index("unit_id").pop2025) - old.sec.map(w["Total"])
    old["dist"] = old.sec.str[:7]
    parent = {}
    for s in sorted(new, key=lambda s: -w.at[s, "Total"]):
        c = old[old.dist == s[:7]]
        if not len(c):
            c = old[old.sec.str[:5] == s[:5]]
        if not len(c):
            continue
        j = c["drop"].idxmax()
        parent[s] = old.at[j, "sec"]
        old.at[j, "drop"] -= w.at[s, "Total"]   # a second child goes to the next-best section
    return p, parent


# ---------------------------------------------------------------- counts

def _round_small(m: pd.DataFrame, key: str) -> pd.DataFrame:
    """Rows under ROUND_BELOW people become 0 or 1 by systematic rounding inside each (key, leaf)
    group, in a fixed pseudo-random order: group totals are kept to within one person and each
    section keeps its expected count, while the table shrinks several times."""
    small = m["count"] < ROUND_BELOW
    s = m[small].copy()
    s["_o"] = pd.util.hash_pandas_object(s[["unit", "group_id"]], index=False).to_numpy()
    s = s.sort_values([key, "group_id", "_o"])
    cum = s.groupby([key, "group_id"], sort=False)["count"].cumsum().to_numpy()
    u = (pd.util.hash_pandas_object(s[[key, "group_id"]], index=False).to_numpy() % 1_000_003) / 1_000_003.0
    s["count"] = np.floor(cum + u) - np.floor(cum - s["count"].to_numpy() + u)
    s = s[s["count"] > 0].drop(columns="_o")
    return pd.concat([m[~small], s], ignore_index=True)


def run():
    from pipeline.build import AdapterResult
    w = sections()
    polys, parent = units_and_parent(w)
    sec_unit = pd.Series(w.index, index=w.index).replace(parent)
    w = w.groupby(sec_unit.to_numpy()).sum()          # 2026 children merged into their 2025 parents
    w.index.name = "sec"
    unmatched = sorted(set(w.index) - set(polys.unit_id))
    _, area_of = area_dists()
    xw = crosswalk()
    # (section, birth country) rows: Spain and the named countries directly, remainders by area mix
    parts = [pd.DataFrame({"unit": w.index, "source_code": "ES|ESP", "n": w["España"].to_numpy()})]
    for nme in SECTION_NAMED:
        parts.append(pd.DataFrame({"unit": w.index, "source_code": f"ES|{NAME_ISO[nme]}", "n": w[nme].to_numpy()}))
    area = pd.Series([area_of.get(s[:5], "P" + s[:2]) for s in w.index], index=w.index)
    for cat in SECTION_REST:
        v = w[cat]
        v = v[v > 0]
        for a, idx in v.groupby(area[v.index]).groups.items():
            for iso, sh in rest_country_mix(a, cat).items():
                parts.append(pd.DataFrame({"unit": idx, "source_code": f"ES|{iso}", "n": v[idx].to_numpy() * sh}))
    long = pd.concat(parts, ignore_index=True)
    long = long[long.n > 0].groupby(["unit", "source_code"], as_index=False)["n"].sum()
    xw_full = xw.sort_values("basis", key=lambda b: b != "residual")   # seu.spanish keeps 'residual'
    lacking = set(long.source_code) - set(xw.source_code)
    if lacking:
        raise ValueError(f"crosswalk.csv lacks {sorted(lacking)[:10]}; run `python3 sources/ESP/adapter.py crosswalk`")
    xw = xw[["source_code", "group_id", "share"]].copy()
    xw["group_id"] = xw.group_id.astype("category")
    long["source_code"] = pd.Categorical(long.source_code, categories=sorted(set(xw.source_code)))
    xw["source_code"] = pd.Categorical(xw.source_code, categories=long.source_code.cat.categories)
    out = []
    for _, part in long.groupby(long.unit.str[:4]):      # blocks of whole municipios (memory)
        m = part.merge(xw, on="source_code")
        m["count"] = m.n * m.share
        m = m.groupby(["unit", "group_id"], as_index=False, observed=True)["count"].sum()
        m["mun"] = m.unit.str[:5]
        out.append(_round_small(m, "mun").drop(columns="mun"))
    counts = pd.concat(out, ignore_index=True).rename(columns={"unit": "unit_id"})
    counts["group_id"] = counts.group_id.astype(str)
    leaf_basis = xw_full.drop_duplicates("group_id").set_index("group_id")
    counts["basis"] = counts.group_id.map(leaf_basis.basis)
    counts["confidence"] = counts.group_id.map(leaf_basis.confidence)
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    units = polys[polys.unit_id.isin(w.index)].copy()
    units["name"] = units.unit_id
    units["admin_level"] = 6
    units["source_pop"] = units.unit_id.map(w["Total"]).fillna(0)
    units["rescale_group"] = units.unit_id.str[:2]
    total = float(w["Total"].sum())
    meta = {"sources": ["INE Censo anual de población 1 Jan 2026: población por sexo y país de nacimiento (principales "
                        "países) por sección censal (52 provincial tables)",
                        "INE Censo 2026 tables 68525 (province x country of birth) and 68548 (151 cities x country of birth)",
                        "INE seccionado 1 Jan 2025 via Esri España (CC BY 4.0)", "UN DESA International Migrant Stock 2024"],
            "unit_level": "sección censal",
            "mix_level": "sección (14 named birth countries); city or rest of province (remainders)",
            "units": int(len(units)), "sections_2026": int(len(sec_unit)), "sections_merged_into_2025_parent": len(parent),
            "unmatched_units": unmatched, "population": total, "born_abroad": total - float(w["España"].sum()),
            "count_rows": int(len(counts))}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], meta=meta)


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
