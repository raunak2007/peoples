"""Kuwait: Census 2021 (Central Statistical Bureau / PACI), population by governorate and
nationality (Kuwaiti / non-Kuwaiti) and by nationality group (GCC, Arab, Asian, African, European,
American, Oceanian).

CSB/PACI hosts are not reachable from here; the tables were taken from the GLMM database, which
reproduces them with "Source: CSB/PACI" (mirror). Non-Kuwaiti GCC = GCC countries minus Kuwaitis
per governorate. Groups are continental aggregates, mapped to aggregate leaves (no country split,
so origin_mix is not applied). "Not stated" governorate (4,578 people) is dropped.
Six governorates: placed inside each with the regional model (model_regions, D-020).
Boundaries: geoBoundaries gbOpen KWT ADM1.
"""
from __future__ import annotations

import io
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "kwt"
ISO3 = "KWT"
GOV = {"The Capital": "Al Asimah", "Hawalli": "Hawalli", "Al-Ahmadi": "Ahmadi", "Al-Jahra": "Jahra",
       "Al-Farwaniya": "Farwaniya", "Mubarak Al-Kabeer": "Mubarak Al-Kabeer"}
GROUPS = ["Arab countries", "Asia", "SS Africa", "Europe", "North America", "South America", "Oceania"]


def _t(name: str) -> pd.DataFrame:
    s = (RAW / name).read_text(encoding="utf-8", errors="ignore")
    return [x for x in pd.read_html(io.StringIO(s)) if "Cookie" not in x.columns][0]


def run():
    from pipeline.model_tier4 import model_regions
    k = _t("glmm_9764.html").iloc[2:, [0, 3, 6, 9]]
    k.columns = ["gov", "kuwaiti", "nonkuwaiti", "total"]
    k = k[k.gov.isin(GOV)].copy()
    g = _t("glmm_9766.html")
    hdr = g.iloc[0].tolist()
    g = g.iloc[1:]
    g.columns = ["gov", "sex"] + hdr[2:]
    g = g[g.sex == "Total"].copy()
    g["gov"] = g.gov.str.replace(" Governorate", "", regex=False).replace({"Capital": "The Capital"})
    g = g[g.gov.isin(GOV)].merge(k, on="gov")
    for c in GROUPS + ["GCC countries", "kuwaiti"]:
        g[c] = pd.to_numeric(g[c])
    g["GCC (non-Kuwaiti)"] = g["GCC countries"] - g["kuwaiti"]
    g = g.rename(columns={"kuwaiti": "Kuwaiti"})
    long = g.melt(id_vars=["gov"], value_vars=["Kuwaiti", "GCC (non-Kuwaiti)"] + GROUPS, var_name="source_code", value_name="n")
    xw = pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda x: x.share.astype(float))
    c = long.merge(xw, on="source_code", how="left")
    if c.group_id.isna().any() or (c.n < 0).any():
        raise ValueError("crosswalk incomplete or negative counts")
    c["count"] = c.n * c.share
    c["unit_id"] = c.gov
    c["source_id"] = ISO3
    c["year"] = 2021
    counts = c[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]]
    b = gpd.read_file(RAW / "geoBoundaries-KWT-ADM1.geojson").to_crs(4326)
    inv = {v: k_ for k_, v in GOV.items()}
    b["unit_id"] = b.shapeName.map(inv)
    if b.unit_id.isna().any():
        raise ValueError("governorates unmatched")
    b["name"] = b.shapeName
    b["admin_level"] = 1
    b["source_pop"] = b.unit_id.map(pd.to_numeric(k.set_index("gov").total))
    res = model_regions(ISO3, b[["unit_id", "name", "admin_level", "source_pop", "geometry"]], counts)
    res.meta.update({"sources": ["Kuwait Census 2021 (CSB/PACI) via GLMM database", "geoBoundaries KWT ADM1"],
                     "unit_level": "governorate (6), placed by regional model"})
    return res
