"""Philippines: 2020 Census of Population and Housing, household population by ethnicity.

Philippine Statistics Authority (PSA), *Household Population by Ethnicity, Region, Province and
Highly Urbanized City: Philippines, 2020* (sheet "Table": 108,667,043 people x ~290 ethnicities) and
*Table D. Household Population by Foreign Country of Citizenship* (sheet "Country of Citizenship_w
PH", same rows). Downloaded by the owner (psa.gov.ph blocks scripts) into
data/raw/phl/fine/psa2020_ethnicity.xlsx.

Units (116): the 17 NCR cities/municipality, 18 other cities listed separately (highly urbanised
cities plus Isabela City) and 81 provinces. Region rows and the national row are subtotals and are
only used as checks. The Special Geographic Area ("Interim Province", 63 barangays of six Cotabato
municipalities placed under BARMM in 2019) has no polygon of its own and is merged with Cotabato;
Cotabato City is inside the census's Maguindanao row.

Polygons: geoBoundaries gbOpen PHL ADM3 (1,647 municipalities/cities, NAMRIA/PSA/OCHA 2020, CC BY
3.0 IGO). Each ADM3 polygon is assigned to its ADM2 province by representative point; a city unit
is its ADM3 polygon (Manila: the 14 districts); a province unit is the union of its ADM3 polygons
minus the separately listed cities. Inside a unit, dots follow the 2025 population grid.

Ethnicities -> leaves: crosswalk.csv. `ETH|<label>` rows hold the default mapping; `ETH|<label>@<unit
name>` rows override it in one unit (Other Local Ethnicity is Aklanon in Aklan, Sambal in Zambales
and Olongapo, Butuanon in Butuan; generic Bukidnon/Ata in Negros and Panay are not the Mindanao
groups; Batangan outside Mindoro are Batangueno Tagalogs). Foreign ethnicities take their origin
country's ethnic mix (`CIT|<ISO3>` rows, written from pipeline.origin.origin_mix by `--crosswalk`).
"Other Foreign Ethnicity" is split by the unit's foreign citizens of countries without an
ethnicity column; "Chinese" up to the unit's PRC/Hong Kong/Macao citizens takes those countries'
mixes, the rest (Chinese Filipinos) eas.han.unspecified.

Leaves proposed in taxonomy/proposed/phl_new_leaves.csv are used when present in groups.yaml;
until then `FALLBACK` maps them to the existing leaf they were folded into before.

    python3 sources/PHL/adapter.py --crosswalk   # rewrite crosswalk.csv (CIT rows read other countries' stats)
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "phl"
XLSX = RAW / "fine" / "psa2020_ethnicity.xlsx"
SOURCE_ID = "PHL_CPH2020_ETH"
YEAR = 2020
ISO3 = "PHL"

REGION_PREFIX = ("Philippines", "National Capital Region", "Cordillera Administrative Region", "Region ",
                 "MIMAROPA", "Bangsamoro")

# proposed leaf -> existing leaf used until the proposal is merged
FALLBACK = {
    "aun.yogad": "aun.gaddang",
    "aun.kamigin": "aun.other_philippine_highland",
    "aun.negros_bukidnon": "aun.other_philippine_highland",
}

# ---------------------------------------------------------------- units

# census row -> geoBoundaries ADM2 names (provinces)
PROVINCE_ADM2 = {
    "Davao de Oro (Compostela Valley)": ["Compostela Valley"],
    "Cotabato (North Cotabato)": ["Cotabato"],
    "Samar (Western Samar)": ["Samar"],
    "Maguindanao (including the City of Cotabato)": ["Maguindanao", "Cotabato City"],
    "Basilan (excluding the City of Isabela)": ["Basilan"],
    "City of Isabela": ["City of Isabela"],
}
CIT_ROW_ALIAS = {"City of Palawan": "City of Puerto Princesa"}   # citizenship sheet's label, same row and total
MERGE_ROW = {"Interim Province": "Cotabato (North Cotabato)"}   # SGA: no polygon (barangays of Cotabato municipalities)
# census row -> (ADM3 shapeName, ADM2 province of that polygon); Manila = every ADM3 of its ADM2
CITY_ADM3 = {
    "City of Manila": ("*", "NCR, City of Manila, First District"),
    "City of Mandaluyong": ("City of Mandaluyong", "NCR, Second District"),
    "City of Marikina": ("City of Marikina", "NCR, Second District"),
    "City of Pasig": ("City of Pasig", "NCR, Second District"),
    "Quezon City": ("Quezon City", "NCR, Second District"),
    "City of San Juan": ("City of San Juan", "NCR, Second District"),
    "City of Caloocan": ("Caloocan City", "NCR, Third District"),
    "City of Malabon": ("City of Malabon", "NCR, Third District"),
    "City of Navotas": ("City of Navotas", "NCR, Third District"),
    "City of Valenzuela": ("City of Valenzuela", "NCR, Third District"),
    "City of Las Piñas": ("City of Las Piñas", "NCR, Fourth District"),
    "City of Makati": ("City of Makati", "NCR, Fourth District"),
    "City of Muntinlupa": ("City of Muntinlupa", "NCR, Fourth District"),
    "City of Parañaque": ("City of Parañaque", "NCR, Fourth District"),
    "Pasay City": ("Pasay City", "NCR, Fourth District"),
    "City of Taguig": ("Taguig City", "NCR, Fourth District"),
    "Municipality of Pateros": ("Pateros", "NCR, Fourth District"),
    "City of Baguio": ("Baguio City", "Benguet"),
    "City of Angeles": ("Angeles City", "Pampanga"),
    "City of Olongapo": ("Olongapo City", "Zambales"),
    "City of Lucena": ("Lucena City", "Quezon"),
    "City of Puerto Princesa": ("Puerto Princesa City", "Palawan"),
    "City of Iloilo": ("Iloilo City", "Iloilo"),
    "City of Bacolod": ("Bacolod City", "Negros Occidental"),
    "City of Cebu": ("Cebu City", "Cebu"),
    "City of Lapu-Lapu": ("Lapu-Lapu City", "Cebu"),
    "City of Mandaue": ("Mandaue City", "Cebu"),
    "City of Tacloban": ("Tacloban City", "Leyte"),
    "City of Zamboanga": ("Zamboanga City", "Zamboanga del Sur"),
    "City of Iligan": ("Iligan City", "Lanao del Norte"),
    "City of Cagayan de Oro": ("Cagayan de Oro City", "Misamis Oriental"),
    "City of Davao": ("Davao City", "Davao del Sur"),
    "City of General Santos (Dadiangas)": ("General Santos City", "South Cotabato"),
    "City of Butuan": ("Butuan City", "Agusan del Norte"),
}


def clean(s) -> str:
    s = re.sub(r"\s+", " ", str(s).replace(" ", " ")).strip()
    return re.sub(r"\s+\d$", "", s)          # footnote markers ("Cotabato (North Cotabato) 1")


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def read_sheet(sheet: str) -> pd.DataFrame:
    """Rows = units and subtotals, columns = labels (duplicates summed); adds name, region, kind."""
    x = pd.read_excel(XLSX, sheet_name=sheet, header=None)
    labels = [clean(v) for v in x.iloc[3]]
    body = x.iloc[5:][x.iloc[5:, 1].notna()]
    body = body[pd.to_numeric(body[1], errors="coerce").notna()]
    vals = body.iloc[:, 2:].apply(pd.to_numeric, errors="coerce").fillna(0)
    vals.columns = labels[2:]
    vals = vals.T.groupby(level=0, sort=False).sum().T       # 'Buhid Mangyan' appears twice
    d = pd.DataFrame({"name": body[0].map(clean).to_numpy(), "total": body[1].astype(int).to_numpy()})
    d = pd.concat([d, vals.reset_index(drop=True).astype(float)], axis=1)
    region, regs, kinds = None, [], []
    for n in d.name:
        if n.startswith(REGION_PREFIX):
            region = n
            kinds.append("national" if n == "Philippines" else "region")
        else:
            kinds.append("unit")
        regs.append(region)
    d["region"], d["kind"] = regs, kinds
    return d


def check_sheet(d: pd.DataFrame, cols: list[str]) -> None:
    if (d[cols].sum(axis=1) - d.total).abs().max() > 0:
        raise ValueError("PHL: categories do not sum to the household population")
    u = d[d.kind == "unit"]
    nat = d[d.kind == "national"].iloc[0]
    if int(u.total.sum()) != int(nat.total):
        raise ValueError(f"PHL: units sum to {u.total.sum()}, national {nat.total}")
    for r in d[d.kind == "region"].itertuples():
        s = int(u[u.region == r.name].total.sum())
        if s != r.total:
            raise ValueError(f"PHL: units of {r.name} sum to {s}, region row {r.total}")


def read_units(names: list[str]) -> tuple[gpd.GeoDataFrame, dict]:
    a3 = gpd.read_parquet(RAW / "bound" / "geoBoundaries-PHL-ADM3.parquet").to_crs(4326).reset_index(drop=True)
    a2 = gpd.read_parquet(RAW / "bound" / "geoBoundaries-PHL-ADM2.parquet").to_crs(4326)
    rp = a3.copy()
    rp["geometry"] = a3.representative_point()
    j = gpd.sjoin(rp, a2[["shapeName", "geometry"]].rename(columns={"shapeName": "prov"}), how="left", predicate="within")
    a3["prov"] = j.groupby(level=0).prov.first()
    if a3.prov.isna().any():   # representative point on a simplified coast: nearest province
        miss = a3.prov.isna()
        near = gpd.sjoin_nearest(rp[miss], a2[["shapeName", "geometry"]].rename(columns={"shapeName": "prov"}))
        a3.loc[miss, "prov"] = near.groupby(level=0).prov.first()
    a3["unit"] = None
    for name in names:
        if name in CITY_ADM3:
            adm3, prov = CITY_ADM3[name]
            m = (a3.prov == prov) & ((a3.shapeName == adm3) if adm3 != "*" else True)
            if m.sum() == 0 or (adm3 != "*" and m.sum() != 1):
                raise ValueError(f"PHL: city {name}: {int(m.sum())} ADM3 polygons")
            a3.loc[m, "unit"] = name
    for name in names:
        if name in CITY_ADM3:
            continue
        provs = PROVINCE_ADM2.get(name, [name])
        m = a3.prov.isin(provs) & a3.unit.isna()
        if not m.any():
            raise ValueError(f"PHL: no ADM3 polygons for province {name} ({provs})")
        a3.loc[m, "unit"] = name
    info = {}
    if a3.unit.isna().any():
        left = a3[a3.unit.isna()]
        raise ValueError(f"PHL: ADM3 polygons without a unit: {list(zip(left.shapeName, left.prov))[:20]}")
    g = a3.dissolve(by="unit", as_index=False)[["unit", "geometry"]]
    info["adm3_polygons"] = int(len(a3))
    return g, info


# ---------------------------------------------------------------- crosswalk

def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def leaf_or_fallback(g: str, leaves: set[str], used: dict) -> str:
    if g in leaves:
        return g
    if g in FALLBACK:
        used[g] = FALLBACK[g]
        return FALLBACK[g]
    raise ValueError(f"PHL: {g} is not a leaf and has no fallback")


def citizenship_mix(cit_row: pd.Series, exclude: set[str], cmap: dict[str, str | None]) -> dict[str, float]:
    """Origin-country weights of a unit's foreign citizens (countries in `exclude` left out)."""
    w = {}
    for label, iso in cmap.items():
        if iso in exclude or iso is None:
            continue
        v = float(cit_row.get(label, 0) or 0)
        if v > 0:
            w[iso] = w.get(iso, 0) + v
    return w


def run():
    from pipeline.build import AdapterResult, leaf_table
    lt = leaf_table()
    leaves = set(lt.index[lt.leaf])
    eth = read_sheet("Table")
    cols_e = [c for c in eth.columns if c not in ("name", "total", "region", "kind")]
    check_sheet(eth, cols_e)
    cit = read_sheet("Country of Citizenship_w PH")
    cols_c = [c for c in cit.columns if c not in ("name", "total", "region", "kind")]
    check_sheet(cit, cols_c)
    cit["name"] = cit.name.replace(CIT_ROW_ALIAS)
    if [n.lower() for n in cit.name] != [n.lower() for n in eth.name] or list(cit.total) != list(eth.total):
        raise ValueError("PHL: the two sheets list different rows")
    cit["name"] = list(eth.name)
    cw = crosswalk()
    cmap = {c: country_iso(c) for c in cols_c if c not in ("Philippines", "Not Reported")}
    named_iso = set(FOREIGN_ETH.values()) | EXCLUDE_FROM_OTHER_FOREIGN   # countries with their own ethnicity column
    by_code = {code: list(zip(r.group_id, r.share, r.basis, r.confidence)) for code, r in cw.groupby("source_code", sort=False)}
    cit_mix = {code.split("|", 1)[1]: v for code, v in by_code.items() if code.startswith("CIT|")}
    eth_codes = set(by_code)
    unmapped = [c for c in cols_e if f"ETH|{c}" not in eth_codes]
    if unmapped:
        raise ValueError(f"PHL: ethnicities missing from crosswalk.csv: {unmapped}")

    u_e = eth[eth.kind == "unit"].copy()
    u_c = cit[cit.kind == "unit"].set_index("name")
    u_e["unit"] = u_e.name.map(lambda n: MERGE_ROW.get(n, n))
    used_fb: dict = {}
    rows = []
    info = {"other_foreign_by_citizenship": 0.0, "chinese_by_prc_citizenship": 0.0}

    def add(unit, gid, n, basis, conf):
        if n > 0:
            rows.append((unit, leaf_or_fallback(gid, leaves, used_fb), n, basis, conf))

    for r in u_e.itertuples(index=False):
        rec = dict(zip(u_e.columns, r))
        unit, name = rec["unit"], rec["name"]
        crow = u_c.loc[name]
        for c in cols_e:
            n = rec[c]
            if n <= 0:
                continue
            code = f"ETH|{c}@{name}" if f"ETH|{c}@{name}" in eth_codes else f"ETH|{c}"
            if c == "Other Foreign Ethnicity":
                w = citizenship_mix(crow, named_iso, cmap)
                w = {iso: v for iso, v in w.items() if iso in cit_mix}
                tot = sum(w.values())
                if tot > 0:
                    info["other_foreign_by_citizenship"] += n
                    for iso, v in w.items():
                        for g, s, b, cf in cit_mix[iso]:
                            add(unit, g, n * v / tot * s, "citizenship", cf)
                    continue
            if c == "Chinese":
                prc = {iso: float(crow.get(lbl, 0) or 0) for lbl, iso in cmap.items() if iso in ("CHN", "HKG", "MAC")}
                tot = sum(prc.values())
                k = min(n, tot)
                if k > 0:
                    info["chinese_by_prc_citizenship"] += k
                    for iso, v in prc.items():
                        for g, s, b, cf in cit_mix.get(iso, []):
                            add(unit, g, k * v / tot * s, "citizenship", cf)
                    n -= k
            for g, s, b, cf in by_code[code]:
                add(unit, g, n * s, b, cf)
    long = pd.DataFrame(rows, columns=["unit_id", "group_id", "count", "basis", "confidence"])
    long = long.groupby(["unit_id", "group_id"], as_index=False).agg(
        count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
    long["source_id"] = SOURCE_ID
    long["year"] = YEAR
    if abs(long["count"].sum() - eth[eth.kind == "national"].total.iloc[0]) > 1:
        raise ValueError(f"PHL: counts sum to {long['count'].sum()}")

    units, uinfo = read_units(sorted(set(u_e.unit)))
    pop = u_e.groupby("unit").total.sum()
    reg = u_e.groupby("unit").region.first()
    units["unit_id"] = units.unit
    units["name"] = units.unit.map(lambda n: n + (" incl. Special Geographic Area" if n in MERGE_ROW.values() else ""))
    units["admin_level"] = np.where(units.unit.isin(list(CITY_ADM3)), 3, 2)
    units["source_pop"] = units.unit.map(pop).astype(float)
    units["region"] = units.unit.map(reg)
    long["unit_id"] = long.unit_id.astype(str)
    info.update(uinfo, units=int(len(units)), census_rows=int(len(u_e)), fallback_leaves=used_fb,
                household_population=int(eth[eth.kind == "national"].total.iloc[0]))
    info = {k: (round(v) if isinstance(v, float) else v) for k, v in info.items()}
    meta = {"sources": ["PSA, 2020 Census of Population and Housing: household population by ethnicity and by "
                        "country of citizenship, by region, province and highly urbanized city",
                        "geoBoundaries PHL ADM3 / ADM2 (NAMRIA, PSA, OCHA Philippines 2020), CC BY 3.0 IGO"], **info}
    return AdapterResult(counts=long[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units[["unit_id", "name", "admin_level", "source_pop", "geometry"]], meta=meta)


# ---------------------------------------------------------------- mapping (source of crosswalk.csv)

# Citizenship labels pycountry does not resolve, and uninhabited or implausible territories (None):
# Aland 7,345, American Samoa 2,726, British Indian Ocean Territory 1,110 ... are almost certainly
# coding slips in the census processing (no such communities exist in the Philippines).
CITIZEN_ISO = {
    "Akrotiri and Dhekelia": None, "Antarctica": None, "Åland Islands": None, "American Samoa": None,
    "British Indian Ocean Territory": None, "Coral Sea Islands": None, "French Southern Territories": None,
    "Heard Island and McDonald Islands": None, "South Georgia and the South Sandwich Islands": None,
    "Svalbard and Jan Mayen": None, "United States Minor Outlying Islands": None, "Christmas Island": None,
    "Cocos (Keeling) Islands": None, "Pitcairn": None, "Turks and Caicos Islands": None,
    "Saint Vincent and the Grenadines": None, "Norfolk Island": None, "Tokelau": None,
    "Cape Verde/Cabo Verde": "CPV", "Caribbean Netherlands (Bonaire, Sint Eustatius, and Saba)": "BES",
    "China, People's Republic of": "CHN", "Congo, Democratic Republic of (Zaire)": "COD", "Congo, Republic of": "COG",
    "Czechia (Czech Republic)": "CZE", "England": "GBR", "Scotland": "GBR", "Wales": "GBR", "Northern Ireland": "GBR",
    "Eswatini (Swaziland)": "SWZ", "Hawaiian Islands": "USA", "Vatican City/Holy See": "VAT",
    "Hong Kong, SAR of China": "HKG", "Macao, SAR of China": "MAC",
    "Korea, Democratic People's Republic of (North Korea)": "PRK", "Korea, Republic of (South Korea)": "KOR",
    "Kosovo, Republic of": "XKX", "Sahrawi Arab Democratic Republic": "ESH", "Western Sahara": "ESH",
    "Saint Helena, Ascension, and Tristan da Cunha": "SHN", "South Sudan, Republic of": "SSD",
    "Taiwan (Province of China)": "TWN", "Timor-Leste (East Timor)": "TLS", "Turkey": "TUR",
    "Virgin Islands (British)": "VGB", "Virgin Islands (United States)": "VIR",
}

# foreign ethnicities -> origin country (their mix; Chinese, Spanish and Swiss are handled below)
FOREIGN_ETH = {"Afghan": "AFG", "American": "USA", "Australian": "AUS", "British": "GBR", "Canadian": "CAN",
               "French": "FRA", "German": "DEU", "Indian": "IND", "Indonesian": "IDN", "Italian": "ITA",
               "Japanese": "JPN", "North Korean": "PRK", "South Korean": "KOR", "Singaporean": "SGP",
               "South African": "ZAF", "Taiwanese": "TWN", "Turkish": "TUR",
               "Chinese": "CHN", "Spanish": "ESP", "Swiss": "CHE"}
EXCLUDE_FROM_OTHER_FOREIGN = {"HKG", "MAC"}   # counted with Chinese

H, M, L = "high", "medium", "low"
# label -> (leaf, confidence, note); prefix rules in ETH_PREFIX
ETH = {
    "Tagalog": ("aun.tagalog", H, ""), "Caviteño": ("aun.tagalog", M, "Cavite Tagalogs (provincial identity)"),
    "Batangan": ("aun.tagalog", L, "outside Mindoro: Batangueño Tagalogs (72k spread over Cavite, NCR, Rizal; only 540 in Mindoro, where Batangan = Taubuid Mangyan)"),
    "Bisaya/ Binisaya": ("aun.bisaya", H, "census category"), "Cebuano": ("aun.cebuano", H, ""),
    "Boholano": ("aun.boholano", H, ""), "Ilocano": ("aun.ilocano", H, ""), "Ilonggo": ("aun.hiligaynon", H, ""),
    "Bikol/Bicol": ("aun.bikol", H, ""), "Waray": ("aun.waray", H, ""), "Kapampangan": ("aun.kapampangan", H, ""),
    "Pangasinan": ("aun.pangasinan", H, ""), "Maguindanao": ("aun.maguindanao", H, ""), "Maranao": ("aun.maranao", H, ""),
    "Tausog/ Tausug": ("aun.tausug", H, ""), "Capizeño": ("aun.capiznon", H, ""), "Masbateño/ Masbatenon": ("aun.masbateno", H, ""),
    "Karay-a": ("aun.karay_a", H, ""), "Surigaonon": ("aun.surigaonon", H, ""), "Zamboangeño": ("aun.zamboangueno", H, ""),
    "Caviteño-Chavacano": ("aun.zamboangueno", M, "Chavacano"), "Cotabateño-Chavacano": ("aun.zamboangueno", M, "Chavacano"),
    "Davao-Chavacano": ("aun.zamboangueno", M, "Chavacano"),
    "Cotabateño": ("unk.no_response", L, "regional identity (Cotabato), scattered; spread to the unit's mix"),
    "Romblomanon": ("aun.romblomanon", H, ""), "Bantoanon": ("aun.bantoanon", H, ""),
    "Cuyonen/ Cuyunon": ("aun.cuyonon", H, ""), "Agutaynen": ("aun.cuyonon", M, "Agutaya (Cuyo islands), under 20,000: folded into the neighbouring Cuyonon"),
    "Cagayanen": ("aun.cagayanen", H, ""), "Davaweño": ("aun.davaweno", H, ""), "Ibanag": ("aun.ibanag", H, ""),
    "Itawes": ("aun.itawes", H, ""), "Malaueg": ("aun.itawes", M, "alt name of aun.itawes"),
    "Yogad": ("aun.yogad", H, "proposed leaf (35,777); fallback aun.gaddang"),
    "Kamiguin": ("aun.kamigin", H, "proposed leaf (23,649); fallback aun.other_philippine_highland"),
    "Ivatan": ("aun.ivatan", H, ""), "Ibatan": ("aun.ivatan", M, "Babuyan Islands, Ivatan-speaking"),
    "Gaddang": ("aun.gaddang", H, ""), "Baliwon": ("aun.gaddang", M, "Gaddang of Paracelis"), "Baliwon-Gaddang": ("aun.gaddang", M, ""),
    "Baliwon-Fiallig/Fialika": ("aun.bontoc", M, "Paracelis/Sadanga, Bontoc-related"), "Baliwon-I-Sadanga": ("aun.bontoc", M, "Sadanga (Bontoc)"),
    "Baliwon-Miligan": ("aun.bontoc", M, ""), "Balangao": ("aun.bontoc", M, "Natonin (Mountain Province), Bontoc-related"),
    "Balangao-Lias": ("aun.bontoc", M, ""), "Bontok": ("aun.bontoc", H, ""), "Bontok-Majukayong": ("aun.bontoc", H, ""),
    "Applai": ("aun.kankanaey", M, "Applai = northern Kankanaey"), "Applai-Kachakran/ Kadaclan": ("aun.kankanaey", M, ""),
    "Kankanaey": ("aun.kankanaey", H, ""), "Kankanaey- Hak'ki": ("aun.kankanaey", H, ""),
    "Ibaloy": ("aun.ibaloi", H, ""), "Karao": ("aun.ibaloi", M, "Karao of Bokod, Ibaloi-related"),
    "Iwak": ("aun.kalanguya", M, "Kayapa (Nueva Vizcaya), Kalanguya-related"), "Kabayukan": ("aun.kalanguya", L, "Nueva Vizcaya/Benguet"),
    "Ifugao": ("aun.ifugao", H, ""), "Ayangan": ("aun.ifugao", H, "Ifugao subgroup"), "Ayangan-Henanga": ("aun.ifugao", H, ""),
    "Tuwali": ("aun.ifugao", H, "Ifugao subgroup"), "Tuwali-Kele-i": ("aun.ifugao", H, ""),
    "Calinga": ("aun.kalinga", H, ""), "Isnag": ("aun.isnag", H, ""), "Isneg": ("aun.isnag", H, ""), "Isneg/ Isnag": ("aun.isnag", H, ""),
    "Yapayao": ("aun.isnag", M, "Isnag subgroup"), "Tingguian": ("aun.tingguian", H, ""),
    "Bugkalot/ Ilongot/ Egongot": ("aun.bugkalot", H, ""),
    "Isinai": ("aun.other_philippine_highland", M, "Nueva Vizcaya, 12,644"),
    "Parananum": ("aun.other_philippine_highland", M, "Paranan of Palanan (Isabela), 18,398"),
    "Abelling/Aberling": ("aun.aeta", M, "Abellen Aeta of Tarlac"), "Alta": ("aun.aeta", M, "Negrito, Aurora"), "Ayta": ("aun.aeta", H, ""),
    "Batak": ("aun.aeta", M, "Batak of Palawan (Negrito)"), "Kabihug": ("aun.aeta", M, "Manide/Kabihug Negritos, Camarines Norte"),
    "Kabihug/ Manide": ("aun.aeta", M, ""), "Ata/Negrito": ("aun.aeta", M, ""),
    "Ata": ("aun.manobo", M, "Ata Manobo (Davao); in Negros the Ata Negritos (aun.aeta)"),
    "Ati": ("aun.ati", H, ""), "Mamanwa": ("aun.mamanwa", H, ""),
    "Sibuyan Mangyan-Tagabukid": ("aun.mangyan", M, "Sibuyan Island (Romblon)"),
    "Tagbanua": ("aun.tagbanwa", H, ""), "Palawani": ("aun.palawan", M, "Muslim Palaw'an of southern Palawan"),
    "Molbog": ("aun.other_philippine_highland", M, "Muslim Molbog of Balabac (Palawan), 19,331; no Moro 'other' leaf"),
    "Bago": ("aun.bago", H, ""), "Eskaya": ("aun.other_philippine_highland", M, "Bohol, 7,632"),
    "Panay Bukidnon": ("aun.panay_bukidnon", H, ""), "Pan-Ayanon": ("aun.panay_bukidnon", M, "Panayanon (Panay Bukidnon)"),
    "Bukidnon- Pan-Anayon": ("aun.panay_bukidnon", M, ""), "Bukidnon-Akeanon": ("aun.panay_bukidnon", M, "Bukidnon of Aklan"),
    "Bukidnon- Iraynon": ("aun.panay_bukidnon", M, "Iraynon Bukidnon of Antique"), "Bukidnon-Halowodnon": ("aun.panay_bukidnon", M, "Halawodnon of Panay"),
    "Bukidnon-Magahat": ("aun.negros_bukidnon", M, "Negros highlanders"), "Bukidnon- Ituman": ("aun.negros_bukidnon", M, "Negros highlanders"),
    "Magahats": ("aun.negros_bukidnon", M, "Negros highlanders"), "Karulano": ("aun.negros_bukidnon", M, "Karolanos of Negros"),
    "Bukidnon": ("aun.bukidnon", H, "Mindanao Bukidnon; in Negros/Panay the local Bukidnon (scoped rows)"),
    "Bukidnon-Tagoloanon": ("aun.bukidnon", H, ""), "Talaandig": ("aun.talaandig", H, ""),
    "Higaonon/ Higa-onon": ("aun.higaonon", H, ""), "Higaonon-Tagoloanon": ("aun.higaonon", H, ""),
    "Subanen/ Subanon": ("aun.subanen", H, ""), "Kolibugan": ("aun.subanen", M, "Muslim Subanen"),
    "Iranun/ Iraynun": ("aun.iranun", H, ""), "Yakan": ("aun.yakan", H, ""), "Jama Mapun": ("aun.sama_bajau", M, "Sama language"),
    "Badjao": ("aun.sama_bajau", H, ""), "Bajau": ("aun.sama_bajau", H, ""), "Sangir/Sangil": ("aun.sangir", H, ""),
    "Mandaya": ("aun.mandaya", H, ""), "Mansaka": ("aun.mansaka", H, ""), "Kagan/ Kalagan": ("aun.kalagan", H, ""),
    "Tagakaulo": ("aun.blaan", M, "alt name of aun.blaan in groups.yaml (linguistically Kalagan/Mansakan; see NOTES)"),
    "Mangguangan": ("aun.mandaya", M, "Mansakan"), "Diangan": ("aun.manobo", L, "Davao City, 7,684"),
    "Langilan": ("aun.other_philippine_highland", L, ""), "Dibabawon": ("aun.manobo", M, "Manobo language (Davao de Oro), 43,351"),
    "Matigsalog": ("aun.manobo", M, "Matigsalug Manobo"), "Tigwahanon": ("aun.manobo", M, "Manobo"), "Umayamnon": ("aun.manobo", M, "Manobo"),
    "Talaingod": ("aun.manobo", M, "Manobo"), "Tinananen": ("aun.manobo", M, "Manobo"), "Banwaon": ("aun.manobo", M, "Manobo (Agusan)"),
    "Obu-Manuvu": ("aun.manobo", M, "Obo Manobo"), "Ubo Monuvu/ Manobo-Ubo/ Ubo Manobo/ Ubo Manuvu/ Ubo/Menuvu": ("aun.manobo", M, ""),
    "Bagobo": ("aun.bagobo", H, ""), "Bagobo Klata": ("aun.bagobo", H, ""), "Bagobo Tagabawa": ("aun.bagobo", H, ""),
    "Tagabawa": ("aun.bagobo", H, ""), "Guiangan": ("aun.bagobo", M, "Bagobo-Guiangan (scattered: 2k in Iloilo)"),
    "Blaan": ("aun.blaan", H, ""), "T'boli/Tboli": ("aun.tboli", H, ""), "T'duray/ Teduray": ("aun.teduray", H, ""),
    "Lambanguian": ("aun.teduray", M, "Lambangian (Teduray-related)"),
    "Imalawa": ("aun.other_philippine_highland", L, "4,184, scattered"), "Ibukid": ("aun.other_philippine_highland", L, "2,872, scattered"),
    "Kailawan/ Kaylawan": ("aun.other_philippine_highland", L, ""), "Kaunana": ("aun.other_philippine_highland", L, ""),
    "Magkunana": ("aun.other_philippine_highland", L, ""),
    "Spanish": ("seu.spanish", M, "4,952 (Spanish citizens 1,391): mostly Filipinos of Spanish descent"),
    "Swiss": ("unk.no_response", L, "13,777 'Swiss' (1,304 Swiss citizens) scattered over rural provinces (Bulacan 1,854): a coding slip; spread to the unit's mix"),
    "Chinese": ("eas.han.unspecified", M, "Chinese beyond the unit's PRC/HK/Macao citizens (Chinese Filipinos); up to that number the adapter uses the CIT|CHN/HKG/MAC mixes"),
    "Other Foreign Ethnicity": ("unk.foreign_unspecified", L, "adapter splits by the unit's foreign citizens of countries without an ethnicity column (CIT| rows); this row only where a unit has none"),
    "Other Local Ethnicity": ("unk.no_response", L, "spread to the unit's mix; Aklanon/Sambal/Butuanon in their home units (scoped rows)"),
    "Not Reported": ("unk.no_response", L, ""),
}
ETH_PREFIX = [  # (prefix, leaf, confidence, note)
    ("Aeta", "aun.aeta", H, "Aeta/Ayta subgroups"), ("Agta-Tabangnon", "aun.aeta", M, "Agta of Camarines Sur/Sorsogon/Albay (92,571)"),
    ("Agta", "aun.aeta", M, "Agta Negritos"), ("Dumagat", "aun.aeta", M, "Dumagat/Remontado Negritos"),
    ("Aromanen-Manobo", "aun.manobo", H, "Manobo subgroup"), ("Manobo", "aun.manobo", H, "Manobo subgroup"),
    ("Itneg", "aun.tingguian", H, "Itneg/Tinguian subgroup"), ("Kalinga", "aun.kalinga", H, "Kalinga subgroup"),
    ("Kalanguya", "aun.kalanguya", H, ""), ("Sama", "aun.sama_bajau", H, "Sama subgroup"),
    ("Tagbanua", "aun.tagbanwa", H, ""), ("Palawan-", "aun.palawan", H, "Pala'wan subgroup"),
]
ETH_SUFFIX = [(" Mangyan", "aun.mangyan", H, "Mangyan subgroup"), ("Mangyan", "aun.mangyan", H, "")]
NEGROS = ["Negros Occidental", "Negros Oriental", "City of Bacolod", "Siquijor"]
PANAY = ["Aklan", "Antique", "Capiz", "Iloilo", "City of Iloilo", "Guimaras"]
SCOPED = [  # (label, units, leaf, confidence, note)
    ("Other Local Ethnicity", ["Aklan"], "aun.aklanon", M, "87.6% of Aklan; the census has no Aklanon column"),
    ("Other Local Ethnicity", ["Zambales", "City of Olongapo"], "aun.sambal", M, "22.9% of Zambales: Sambal, not listed separately"),
    ("Other Local Ethnicity", ["City of Butuan"], "aun.butuanon", L, "3.5% of Butuan: Butuanon, not listed separately"),
    ("Bukidnon", NEGROS, "aun.negros_bukidnon", M, "Bukidnon of Negros (Magahat/Karolano), not the Mindanao Bukidnon"),
    ("Bukidnon", PANAY, "aun.panay_bukidnon", M, "Panay Bukidnon"),
    ("Ata", NEGROS, "aun.aeta", M, "Ata Negritos of Negros"),
    ("Batangan", ["Occidental Mindoro", "Oriental Mindoro"], "aun.mangyan", M, "Batangan = Taubuid Mangyan"),
]


def country_iso(label: str) -> str | None:
    if label in CITIZEN_ISO:
        return CITIZEN_ISO[label]
    import pycountry
    try:
        return pycountry.countries.lookup(label).alpha_3
    except LookupError:
        raise ValueError(f"PHL: citizenship label {label!r} has no ISO3 (add it to CITIZEN_ISO)")


def eth_leaf(label: str) -> tuple[str, str, str] | None:
    if label in ETH:
        return ETH[label]
    for p, g, c, n in ETH_PREFIX:
        if label.startswith(p):
            return g, c, n
    for s, g, c, n in ETH_SUFFIX:
        if label.endswith(s):
            return g, c, n
    return None


def write_crosswalk() -> None:
    from pipeline.origin import origin_mix
    rows = []

    def add(code, label, mix, basis, conf, note):
        items = sorted(mix.items(), key=lambda x: -x[1])
        shares = [round(s, 8) for _, s in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        rows.extend([code, label, g, s, basis, conf, note] for (g, _), s in zip(items, shares))

    def omix(iso):
        m = origin_mix(iso, destination=ISO3)
        return (m, f"origin_mix({iso})", M) if m else ({"unk.foreign_unspecified": 1.0}, f"no build for {iso}", L)

    eth = read_sheet("Table")
    labels = [c for c in eth.columns if c not in ("name", "total", "region", "kind")]
    for lab in labels:
        if lab in FOREIGN_ETH and lab not in ("Chinese", "Spanish", "Swiss"):
            m, note, conf = omix(FOREIGN_ETH[lab])
            add(f"ETH|{lab}", lab, m, "self_id", conf, note)
            continue
        e = eth_leaf(lab)
        if e is None:
            raise ValueError(f"PHL: no mapping for ethnicity {lab!r}")
        add(f"ETH|{lab}", lab, {e[0]: 1.0}, "self_id", e[1], e[2])
    for lab, units, g, conf, note in SCOPED:
        for u in units:
            add(f"ETH|{lab}@{u}", f"{lab} ({u})", {g: 1.0}, "self_id", conf, note)
    cit = read_sheet("Country of Citizenship_w PH")
    isos = sorted({country_iso(c) for c in cit.columns if c not in ("name", "total", "region", "kind", "Philippines", "Not Reported")} - {None})
    import pycountry
    for iso in isos:
        m, note, conf = omix(iso)
        c = pycountry.countries.get(alpha_3=iso)
        add(f"CIT|{iso}", f"Citizen of {c.name if c else iso}", m, "citizenship", conf, note)
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)
    print(f"wrote {len(rows)} rows")


if __name__ == "__main__" and "--crosswalk" in sys.argv:
    sys.path.insert(0, str(ROOT))
    write_crosswalk()
