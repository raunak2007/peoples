"""New Zealand: Stats NZ 2023 Census, ethnicity (grouped total responses, level 1) by statistical area 2.

Data and boundaries: Stats NZ's ArcGIS Online service "2023 Census totals by topic for individuals
by SA2" (layer 0, clipped to coastline; owner StatsNZGeospatial). Variables (2023, census usually
resident population count): European, Māori, Pacific Peoples, Asian, MELAA, New Zealander, Other
ethnicity nec, Not elsewhere included, Ethnicity total (persons).

- Total responses are scaled to the SA2's persons (brief section 5).
- Level-1 groups are split into level-3 groups by the 2023 national counts (crosswalk.csv, rule 8:
  a second source with counts). The detailed level-3 table by SA2 (Aotearoa Data Explorer
  CEN23_ECI_016) needs a Stats NZ API key, which this machine does not have; see NOTES.md.
- Confidential cells (-999) count as 0; SA2s with people but no usable ethnicity cells go to
  "SUPPRESSED" (unk.no_response).
- rescale_group = territorial authority 2023 (SA2s average about 2,200 people; D-014).
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "nzl"
SOURCE_ID = "NZL"
YEAR = 2023
CODES = ["VAR_1_158", "VAR_1_159", "VAR_1_160", "VAR_1_161", "VAR_1_162", "VAR_1_164", "VAR_1_165", "VAR_1_166"]


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def run():
    from pipeline.build import AdapterResult
    g = gpd.read_file(RAW / "sa2_2023_census_ethnicity.geojson")
    g = g[g.SA22023_V1_00.notna()].copy()
    g["geometry"] = g.geometry.make_valid()
    resp = g.set_index("SA22023_V1_00")[CODES].clip(lower=0).astype(float)
    persons = g.set_index("SA22023_V1_00")["VAR_1_167"].clip(lower=0).astype(float)
    tot = resp.sum(axis=1)
    scaled = resp.div(tot.replace(0, np.nan), axis=0).mul(persons, axis=0).fillna(0)
    scaled["SUPPRESSED"] = np.where((tot == 0) & (persons > 0), persons, 0)
    long = scaled.reset_index().melt(id_vars="SA22023_V1_00", var_name="source_code", value_name="n")
    long = long[long.n > 0]
    m = long.merge(crosswalk().drop(columns=["source_label", "note"]), on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk.csv lacks {m[m.group_id.isna()].source_code.unique()}")
    m["count"] = m.n * m.share
    counts = m.groupby(["SA22023_V1_00", "group_id"], as_index=False).agg(
        count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
    counts = counts.rename(columns={"SA22023_V1_00": "unit_id"})
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR

    ta = gpd.read_file(RAW / "ta_2023.geojson")[["TA2023_V1_00", "geometry"]]
    ta["geometry"] = ta.geometry.make_valid()
    pts = g[["SA22023_V1_00", "geometry"]].copy()
    pts["geometry"] = g.representative_point()
    j = gpd.sjoin_nearest(pts.to_crs(2193), ta.to_crs(2193), how="left").drop_duplicates("SA22023_V1_00")
    units = g.rename(columns={"SA22023_V1_00": "unit_id", "SA22023_V1_00_NAME_ASCII": "name"})
    units["rescale_group"] = units.unit_id.map(j.set_index("SA22023_V1_00").TA2023_V1_00)
    units["admin_level"] = 5
    units["source_pop"] = units.unit_id.map(persons).fillna(0)
    units = units[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]]
    meta = {"sources": ["Stats NZ 2023 Census totals by topic for individuals by SA2 (ArcGIS Online, StatsNZGeospatial)"],
            "source_persons": float(persons.sum()), "sa2": int(len(units)),
            "suppressed_persons": float(scaled["SUPPRESSED"].sum())}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units, meta=meta)
