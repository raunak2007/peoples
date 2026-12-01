"""Israel: CBS localities file 2025 (קובץ יישובים, bycode2025.xlsx): population by population group
(Jews and others / Arabs / foreigners) for every locality, with ITM point coordinates.

Units are Voronoi cells around locality points (the file has no polygons), clipped to the grid's
bounding box; counts are matched to the grid per natural region (rescale_group = אזור טבעי), so
the Voronoi cells only decide placement between localities inside a natural region.
Localities in the Judea and Samaria district (מחוז 7) are left out: the WorldPop ISR grid does not
cover the West Bank (those cells belong to PSE).
"Jews and others" is split nationally into Jews and "others" (CBS Statistical Abstract 2025, table
2.3, average 2024). Arabs stay one category (Druze not separable by locality here).
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import MultiPoint, box
from shapely.ops import voronoi_diagram

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "isr"
SOURCE_ID = "ISR"
COLS = {"יהודים ואחרים": "JEWS_OTHERS", "ערבים": "ARABS", "זרים": "FOREIGNERS"}


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def localities() -> pd.DataFrame:
    d = pd.read_excel(RAW / "bycode2025.xlsx")
    d = d[d["סך הכל אוכלוסייה 2025"].fillna(0) > 0].copy()
    d = d[d["סמל מחוז"] != 7]
    xy = d["קואורדינטות"].dropna().astype(np.int64).astype(str).str.zfill(12)
    d = d.loc[xy.index].copy()
    d["x"] = xy.str[:6].astype(float)
    d["y"] = xy.str[6:].astype(float)
    d["unit_id"] = d["סמל יישוב"].astype(int).astype(str)
    return d


# Druze-majority and mixed localities: approximate Druze share of the locality's Arab population
# (CBS locality-by-religion figures as summarised in the localities' public profiles; rounded).
# Elsewhere CBS "Arabs" are labelled Palestinian. Sum is about 140k of 153k Druze (table 2.2).
DRUZE = {"Daliyat Al-Karmel": 0.98, "Isifya": 0.70, "Yirka": 0.98, "Julis": 0.98, "Beit Jann": 1.0, "Hurfeish": 0.92,
         "Kisra-Sumei": 0.90, "Peqi'in (Buqei'a)": 0.75, "Abu Sinan": 0.45, "Mughar": 0.57, "Yanuh-Jat": 0.98,
         "Ein Al-Asad": 0.98, "Sajur": 0.98, "Rame": 0.30, "Majdal Shams": 0.98, "Mas'ade": 0.98, "Buq'ata": 0.98,
         "Ein Qiniyye": 0.98, "Shefar'am": 0.14}


def run():
    from pipeline.build import AdapterResult
    from pipeline import isr_pse
    if isr_pse.available():           # D-043: CBS 2022 statistical areas (neighbourhood level)
        units, counts = isr_pse.units("ISR")
        units = units.assign(admin_level=5, source_pop=units["pop"]).drop(columns="pop")
        counts = counts.assign(basis="official_category", confidence="medium", source_id=SOURCE_ID, year=2025)
        meta = {"sources": ["CBS Census 2022 by statistical area (religion fitted to locality totals), 2025 locality populations",
                            "CBS statistical-area polygons 2022"], "unit_level": f"statistical area ({len(units)})"}
        return AdapterResult(counts=counts, units=units, meta=meta)
    from pipeline import cells as C
    d = localities()
    pts = gpd.GeoSeries(gpd.points_from_xy(d.x, d.y), crs=2039).to_crs(4326)
    d["lon"], d["lat"] = pts.x.values, pts.y.values
    cl = C.load_cells("ISR")
    x, y = cl.xy()
    env = box(x.min() - 0.1, y.min() - 0.1, x.max() + 0.1, y.max() + 0.1)
    vor = voronoi_diagram(MultiPoint(list(zip(d.lon, d.lat))), envelope=env)
    cells = gpd.GeoDataFrame(geometry=list(vor.geoms), crs=4326)
    pg = gpd.GeoDataFrame(d[["unit_id"]], geometry=gpd.points_from_xy(d.lon, d.lat), crs=4326)
    j = gpd.sjoin(cells, pg, predicate="contains")
    j["geometry"] = j.geometry.intersection(env)
    units = j[["unit_id", "geometry"]].merge(d[["unit_id", "שם יישוב באנגלית", "אזור טבעי", "סמל נפה", "סך הכל אוכלוסייה 2025"]], on="unit_id")
    units = units.rename(columns={"שם יישוב באנגלית": "name", "סך הכל אוכלוסייה 2025": "source_pop"})
    units["rescale_group"] = units["אזור טבעי"].fillna(units["סמל נפה"] * 10).astype(int).astype(str)
    units["admin_level"] = 4
    units = gpd.GeoDataFrame(units[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], crs=4326)
    long = d.melt(id_vars=["unit_id"], value_vars=list(COLS), var_name="col", value_name="n")
    long["source_code"] = long.col.map(COLS)
    long["n"] = pd.to_numeric(long.n, errors="coerce").fillna(0)
    long = long[long.n > 0]
    c = long.merge(crosswalk(), on="source_code")
    c["count"] = c.n * c.share
    name = d.set_index("unit_id")["שם יישוב באנגלית"]
    dz = c.unit_id.map(name).map(DRUZE).fillna(0.0)
    arab = (c.source_code == "ARABS") & (dz > 0)
    druze = c[arab].assign(group_id="mena.druze", count=lambda x: x["count"] * dz[arab], note="Druze locality share (adapter DRUZE)")
    c.loc[arab, "count"] = c.loc[arab, "count"] * (1 - dz[arab])
    c = pd.concat([c, druze], ignore_index=True)
    c["source_id"] = SOURCE_ID
    c["year"] = 2025
    counts = c[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]]
    meta = {"sources": ["CBS Israel localities file 2025 (bycode2025.xlsx)", "CBS Statistical Abstract 2025 tables 2.2 and 2.3"],
            "unit_level": f"locality ({len(units)}; Voronoi cells around locality points)", "mix_level": "national (Jews vs others)",
            "excluded": "Judea and Samaria district localities (outside the ISR grid)"}
    return AdapterResult(counts=counts, units=units, meta=meta)
