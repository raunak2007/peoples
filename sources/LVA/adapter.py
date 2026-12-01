"""Latvia: Official Statistics Portal table IRE031 "Population by ethnicity in regions, State cities
and municipalities at the beginning of year", year 2021 (1 January 2021 = reference date of the
register-based Population and Housing Census 2021), fetched from the PxWeb API as JSON.

Units: 7 State cities + 36 municipalities (post-July-2021 division, retro-calculated by CSB;
Madona "before 01.07.2025" and Varakļāni separately). Towns shown separately in the table (Jēkabpils, Ogre,
Valmiera; codes ending 010) are inside their municipalities and are not used. Municipalities
average ~1,500 km² (~40 km across) and are used directly. Boundaries: geoBoundaries LVA ADM1
(Geoportal of Latvia 2021, CC BY 4.0), matched by name.

Ethnicity is from the population register (ethnicity recorded in personal records). "Other
ethnicities, including not selected and not indicated" is one category -> unk.other_unspecified.
"""
from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "lva"
ISO3 = "LVA"
SOURCE_ID = "LVA"
YEAR = 2021
# boundary name -> table code
NAME2CODE = {
    "Rīga": "LV0001000", "Daugavpils": "LV0002000", "Jelgavas": "LV0003000", "Jūrmalas": "LV0004000",
    "Liepājas": "LV0005000", "Rēzeknes": "LV0006000", "Ventspils": "LV0007000",
    "Aizkraukles novads": "LV0020000", "Alūksnes novads": "LV0021000", "Augšdaugavas novads": "LV0022000",
    "Ādažu novads": "LV0023000", "Balvu novads": "LV0024000", "Bauskas novads": "LV0025000", "Cēsu novads": "LV0026000",
    "Dienvidkurzemes novads": "LV0027000", "Dobeles novads": "LV0028000", "Gulbenes novads": "LV0029000",
    "Jelgavas novads": "LV0030000", "Jēkabpils novads": "LV0031000", "Krāslavas novads": "LV0032000",
    "Kuldīgas novads": "LV0033000", "Ķekavas novads": "LV0034000", "Limbažu novads": "LV0035000",
    "Līvānu novads": "LV0036000", "Ludzas novads": "LV0037000", "Madonas novads": "LV0038000",
    "Varakļānu novads": "LV0055000", "Mārupes novads": "LV0039000", "Ogres novads": "LV0040000",
    "Olaines novads": "LV0041000", "Preiļu novads": "LV0042000", "Rēzeknes novads": "LV0043000",
    "Ropažu novads": "LV0044000", "Salaspils novads": "LV0045000", "Saldus novads": "LV0046000",
    "Saulkrastu novads": "LV0047000", "Siguldas novads": "LV0048000", "Smiltenes novads": "LV0049000",
    "Talsu novads": "LV0051000", "Tukuma novads": "LV0052000", "Valkas novads": "LV0053000",
    "Valmieras novads": "LV0054000", "Ventspils novads": "LV0056000"}


def read_table() -> tuple[pd.DataFrame, pd.Series]:
    meta = json.load(open(RAW / "IRE031_meta.json"))
    eth = [v for v in meta["variables"] if v["code"] == "ETHNICITY"][0]
    labels = dict(zip(eth["values"], eth["valueTexts"]))
    d = json.load(open(RAW / "IRE031_2021.json"))["data"]
    t = pd.DataFrame([(r["key"][1], r["key"][0], r["values"][0]) for r in d], columns=["unit_id", "eth", "n"])
    t["n"] = pd.to_numeric(t.n, errors="coerce")
    nat = t[t.unit_id == "LV"].set_index("eth").n
    t = t[t.unit_id.isin(set(NAME2CODE.values()))]
    pop = t[t.eth == "TOTAL"].set_index("unit_id").n
    t = t[t.eth != "TOTAL"].fillna({"n": 0})
    if (t.groupby("unit_id").n.sum() - pop).abs().max() > 0 or pop.sum() != nat["TOTAL"]:
        raise ValueError("ethnic groups or units do not add up")
    t["source_code"] = t.eth.map(labels)
    return t[t.n > 0][["unit_id", "source_code", "n"]], pop


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def run():
    from pipeline.build import AdapterResult
    t, pop = read_table()
    m = t.merge(crosswalk(), on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk lacks {sorted(m[m.group_id.isna()].source_code.unique())}")
    m["count"] = m.n * m.share
    counts = m[["unit_id", "group_id", "count", "basis", "confidence"]].copy()
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    g = gpd.read_file(RAW / "geoBoundaries-LVA-ADM1.geojson")
    g["unit_id"] = g.shapeName.map(NAME2CODE)
    if g.unit_id.isna().any():
        raise ValueError(f"unmatched boundaries {g[g.unit_id.isna()].shapeName.tolist()}")
    g["geometry"] = g.geometry.make_valid()
    g = g.dissolve(by="unit_id", as_index=False)
    miss = sorted(set(pop.index) ^ set(g.unit_id))
    if miss:
        raise ValueError(f"units without a match: {miss}")
    g["name"] = g.shapeName
    g["admin_level"] = 1
    g["source_pop"] = g.unit_id.map(pop)
    units = g[["unit_id", "name", "admin_level", "source_pop", "geometry"]].to_crs(4326)
    return AdapterResult(counts=counts, units=units, meta={
        "sources": ["CSB Latvia IRE031, 1 January 2021 (census reference date)"],
        "unit_level": "State city / municipality (43)",
        "boundaries": "geoBoundaries LVA ADM1 (Geoportal of Latvia 2021)", "source_total": int(pop.sum())})
