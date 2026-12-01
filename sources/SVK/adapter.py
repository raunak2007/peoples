"""Slovakia: Population and Housing Census 2021 (SODB 2021, Statistical Office of the SR).

Nationality (first nationality: one per person) by municipality, with municipal polygons, from
the census GIS portal: feature service Obyvatelia_Population, layer 34 "Obyvateľstvo podľa
národnosti / Population by ethnicity (LAU2)", 2,927 municipalities and city districts, saved
as GeoJSON (two pages). Columns: Slovak, Hungarian, Roma, Rusyn, Czech, Ukrainian, German,
Moravian, Polish, Russian, Other, Total (categories sum exactly to the total).

"Other" (318,854) is 92.7% "not identified" (nezistená, 295,558) and 7.3% small nationalities
(23,296), per the census's national table (narodnost_materinsky_jazyk_SK.xlsx); the crosswalk
splits it in that proportion into unk.no_response and unk.other_unspecified (both residual
leaves). Municipalities are used directly with the district (okres) as rescale_group (D-014).
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "svk"
ISO3 = "SVK"
SOURCE_ID = "SVK"
YEAR = 2021
COLS = {"cv_1": "Slovenská", "cv_2": "Maďarská", "cv_3": "Rómska", "cv_4": "Rusínska", "cv_5": "Ukrajinská",
        "cv_6": "Česká", "cv_7": "Nemecká", "cv_13": "Moravská", "cv_8": "Poľská", "cv_11": "Ruská", "cv_50": "Ostatné"}


def read() -> gpd.GeoDataFrame:
    g = pd.concat([gpd.read_file(RAW / f) for f in ("eth_lau2_0.geojson", "eth_lau2_2000.geojson")], ignore_index=True)
    g = gpd.GeoDataFrame(g, crs=4326)
    if g.uzemie.duplicated().any() or len(g) != 2927:
        raise ValueError("unexpected municipality set")
    if (g[list(COLS)].sum(axis=1) != g.spolu).any():
        raise ValueError("categories do not sum to total")
    if int(g.spolu.sum()) != 5449270:
        raise ValueError(f"total {g.spolu.sum()}")
    g["geometry"] = g.geometry.make_valid()
    return g


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def run():
    from pipeline.build import AdapterResult
    g = read()
    g["unit_id"] = g.uzemie.astype(str)
    t = g.melt(id_vars=["unit_id"], value_vars=list(COLS), var_name="col", value_name="n")
    t = t[t.n > 0]
    t["source_code"] = t.col.map(COLS)
    m = t.merge(crosswalk(), on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk lacks {sorted(m[m.group_id.isna()].source_code.unique())}")
    m["count"] = m.n * m.share
    counts = m[["unit_id", "group_id", "count", "basis", "confidence"]].copy()
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    g["name"] = g.nazov
    g["admin_level"] = 3
    g["source_pop"] = g.spolu
    g["rescale_group"] = g.okres.astype(str)
    units = g[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]]
    return AdapterResult(counts=counts, units=units, meta={
        "sources": ["SODB 2021 GIS portal, Obyvatelia_Population layer 34 (nationality by municipality)"],
        "unit_level": "municipality / city district (2,927)", "boundaries": "same layer (census 2021 geometry)",
        "source_total": int(g.spolu.sum())})
