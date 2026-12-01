"""Bahrain: Census 2020 (Information & eGovernment Authority, via data.gov.bh), population by
governorate, nationality group and sex.

Four governorates, so the counts are placed inside each governorate with the regional model
(pipeline.model_tier4.model_regions, DECISIONS D-020). Non-Bahrainis are published only as
continental/regional nationality groups; they map to aggregate leaves (no country split, so
origin_mix is not applied).
Boundaries: geoBoundaries gbOpen BHR ADM1 (OSM, 2017), matched by name.
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "bhr"
ISO3 = "BHR"


def run():
    from pipeline.model_tier4 import model_regions
    d = pd.read_csv(RAW / "population-by-governorate-nationality-groups-and-sex-census-2020.csv")
    d = d.groupby(["governorate", "nationality_groups"], as_index=False).population.sum()
    xw = pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda x: x.share.astype(float))
    c = d.merge(xw, left_on="nationality_groups", right_on="source_code", how="left")
    if c.group_id.isna().any():
        raise ValueError("crosswalk incomplete")
    c["count"] = c.population * c.share
    c["unit_id"] = c.governorate
    c["source_id"] = ISO3
    c["year"] = 2020
    counts = c[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]]
    g = gpd.read_file(RAW / "geoBoundaries-BHR-ADM1.geojson").to_crs(4326)
    g["unit_id"] = g.shapeName.str.replace(" Governorate", "", regex=False)
    if set(g.unit_id) != set(d.governorate):
        raise ValueError(f"governorates unmatched: {set(g.unit_id) ^ set(d.governorate)}")
    g["name"] = g.shapeName
    g["admin_level"] = 1
    g["source_pop"] = g.unit_id.map(d.groupby("governorate").population.sum())
    res = model_regions(ISO3, g[["unit_id", "name", "admin_level", "source_pop", "geometry"]], counts)
    res.meta.update({"sources": ["Bahrain Census 2020, population by governorate, nationality groups and sex (data.gov.bh)",
                                 "geoBoundaries BHR ADM1"], "unit_level": "governorate (4), placed by regional model"})
    return res
