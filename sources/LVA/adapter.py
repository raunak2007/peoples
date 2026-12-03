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

Inside each municipality (city detail audit, approach B, pipeline.finesplit): CSB IRE071
"Population by ethnicity in ... towns, neighbourhoods ..." (experimental statistics, 1 January
2021) gives Latvians / Russians / other for Riga's 58 neighbourhoods (apkaimes) and for every
town and rural territory (pagasts) of the 36 municipalities. Each municipality's counts are split
over these fine units: Latvians by the fine Latvian counts, Russians by Russian, every other
ethnicity by "other". Unit totals are kept; the municipality is the rescale_group (D-014).
Riga's "unknown neighbourhood" (2,029 people) is left out of the shares. The six other State
cities have neighbourhood rows but no published polygons and stay whole. Polygons: Riga
apkaimes (data.gov.lv "Rīgas apkaimes") and the CSB/VZD generalised territorial units of
1 January 2026 (towns and pagasti, 1:1.2M), clipped to the municipality.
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


CITY = RAW / "city"
FCAT = {"Latvians": "E_LAT", "Russians": "E_RUS"}       # every other ethnicity -> OTH_NSP_UNK


def read_fine() -> tuple[pd.DataFrame, "gpd.GeoDataFrame"]:
    """IRE071 (2021) for Riga's apkaimes and the towns / rural territories, long format, and their polygons."""
    import numpy as np
    d = json.load(open(CITY / "IRE071_2021_2026.json"))
    dims = d["id"]

    def cats(k):
        ix = d["dimension"][k]["category"]["index"]
        return sorted(ix, key=ix.get) if isinstance(ix, dict) else ix
    idx = pd.MultiIndex.from_product([cats(k) for k in dims], names=dims)
    s = pd.Series([np.nan if x is None else x for x in d["value"]], index=idx, dtype=float)
    t = s.xs(str(YEAR), level="TIME").droplevel("ContentsCode").unstack("ETHNICITY")
    lab = dict(zip(*[[v for v in json.load(open(CITY / "IRE071_meta.json"))["variables"] if v["code"] == "AREA"][0][k]
                     for k in ("values", "valueTexts")]))
    tu = gpd.read_file(f"zip://{CITY / 'territorial_units_lv_1.2m_2026.zip'}!Territorial_units_LV_1.2m_(2026.01.01.)/"
                       "Territorial_units_LV_1.2m_(2026.01.01.).shp")
    tu = tu[tu.L1_type != 1].rename(columns={"L1_code": "fine_id", "L1_name": "name"})       # towns and pagasti
    ap = gpd.read_file(CITY / "riga_apkaimes.gpkg")
    rig = {lab[k].strip(".").replace(" (Riga)", ""): k for k in lab if k.startswith("LVRIG")}
    ap["fine_id"] = ap.apkaime.map(rig)
    ap["name"] = ap.apkaime
    if ap.fine_id.isna().any():
        raise ValueError(f"apkaimes without a table row: {ap[ap.fine_id.isna()].apkaime.tolist()}")
    geo = pd.concat([tu[["fine_id", "name", "geometry"]].to_crs(4326), ap[["fine_id", "name", "geometry"]].to_crs(4326)],
                    ignore_index=True)
    geo = gpd.GeoDataFrame(geo, geometry="geometry", crs=4326)
    geo["geometry"] = geo.geometry.make_valid()
    f = t.reindex(geo.fine_id)
    if f.isna().any().any():
        raise ValueError("fine units with missing IRE071 values")
    f = f.rename(columns={"TOTAL": "_T"}).stack().rename("count").reset_index().rename(columns={"ETHNICITY": "fcat", "AREA": "fine_id"})
    geo["source_pop"] = geo.fine_id.map(t.TOTAL)
    return f, geo


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def run():
    from pipeline.build import AdapterResult
    t, pop = read_table()
    m = t.merge(crosswalk(), on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk lacks {sorted(m[m.group_id.isna()].source_code.unique())}")
    m["count"] = m.n * m.share
    m["fcat"] = m.source_code.map(FCAT).fillna("OTH_NSP_UNK")
    counts = m[["unit_id", "group_id", "count", "basis", "confidence", "fcat"]].copy()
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
    # fine split inside municipalities (pipeline.finesplit)
    from pipeline import finesplit as FS
    fine, geo = read_fine()
    geo["parent_id"] = FS.assign_parent(geo, units)
    if geo.parent_id.isna().any():
        raise ValueError(f"fine units outside every municipality: {geo[geo.parent_id.isna()].name.tolist()[:10]}")
    fine["parent_id"] = fine.fine_id.map(geo.set_index("fine_id").parent_id)
    out = FS.disaggregate(counts, fine)
    FS.check_invariant(counts, out, ["group_id"])
    units = FS.replace_units(units, geo[["fine_id", "parent_id", "name", "source_pop", "geometry"]])
    counts = out[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]]
    split = sorted(set(geo.parent_id))
    return AdapterResult(counts=counts, units=units, meta={
        "sources": ["CSB Latvia IRE031, 1 January 2021 (census reference date)",
                    "CSB Latvia IRE071, 1 January 2021 (fine split: Latvian / Russian / other)"],
        "unit_level": "State city / municipality (43); Riga and the 36 municipalities split into neighbourhoods, towns and pagasti",
        "fine_units": int(geo.fine_id.nunique()), "split_units": len(split),
        "boundaries": "geoBoundaries LVA ADM1 (Geoportal of Latvia 2021); Riga apkaimes; CSB territorial units 2026",
        "source_total": int(pop.sum())})
