"""Malaysia: Population and Housing Census 2020 (DOSM), population by district and ethnic
category, from OpenDOSM's population_district table (the 2020 rows equal the census count,
32.45 M; later rows are estimates and are not used).

Categories: Bumiputera Malay, other Bumiputera, Chinese, Indian, other citizens, non-citizens.
Detailed ethnic groups (Iban, Kadazan-Dusun, Bajau, Chinese dialect groups, Indian groups) are
published by DOSM only in PDF reports, which were not reachable from here; they are not split
(rule 8) and map to unspecified leaves.
Boundaries: DOSM open-data district GeoJSON (dosm-malaysia/data-open), 160 districts, matched on
(state, district) names.
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "mys"
SOURCE_ID = "MYS"
CATS = ["bumi_malay", "bumi_other", "chinese", "indian", "other_citizen", "other_noncitizen"]


# "Other Bumiputera" by state, split with the Census 2010 state counts (DOSM, Population
# Distribution and Basic Demographic Characteristics 2010, tables for Sarawak and Sabah):
# Sarawak Iban 713,421, Bidayuh 198,473, Melanau 123,410, other Bumiputera (Orang Ulu) 159,451;
# Sabah Kadazan-Dusun 568,575, Bajau 450,279, Murut 102,393, other Bumiputera 627,149 (Bruneian
# Malay, Kedayan, Suluk, Bisaya, Rungus …, spread over the three named groups and Kedayan).
# Peninsular states: Orang Asli. Approximate: 2010 shares applied to 2020 counts.
BUMI_SPLIT = {
    "Sarawak": {"aun.iban": 713421, "aun.bidayuh": 198473, "aun.melanau": 123410, "aun.dayak_unspecified": 159451},
    "Sabah": {"aun.kadazan_dusun": 568575 + 0.35 * 627149, "aun.sama_bajau": 450279 + 0.25 * 627149,
              "aun.murut": 102393 + 0.05 * 627149, "aun.kedayan": 0.35 * 627149},
    "W.P. Labuan": {"aun.kedayan": 0.5, "aun.kadazan_dusun": 0.3, "aun.sama_bajau": 0.2},
}


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def run():
    from pipeline.build import AdapterResult
    d = pd.read_parquet(RAW / "population_district.parquet")
    d = d[(d.date.astype(str) == "2020-01-01") & (d.sex == "both") & (d.age == "overall")].copy()
    d["unit_id"] = d.state + "|" + d.district
    d["n"] = d.population * 1000.0   # published in thousands
    tot = d[d.ethnicity == "overall"].set_index("unit_id").n
    long = d[d.ethnicity.isin(CATS)].rename(columns={"ethnicity": "source_code"})
    long = long[long.n > 0]
    c = long.merge(crosswalk(), on="source_code", how="left")
    if c.group_id.isna().any():
        raise ValueError("crosswalk incomplete")
    c["count"] = c.n * c.share
    parts = []
    for st, mix in BUMI_SPLIT.items():
        m = (c.group_id == "aun.unspecified") & (c.state == st)
        mtot = sum(mix.values())
        for g, w in mix.items():
            parts.append(c[m].assign(group_id=g, count=lambda x, w=w: x["count"] * w / mtot))
        c = c[~m]
    c.loc[c.group_id == "aun.unspecified", "group_id"] = "aun.orang_asli"   # Peninsular other Bumiputera
    c = pd.concat([c, *parts], ignore_index=True)
    c["source_id"] = SOURCE_ID
    c["year"] = 2020
    counts = c[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]]
    g = gpd.read_file(RAW / "dosm_administrative_2_district.geojson").to_crs(4326)
    g["unit_id"] = g.state + "|" + g.district
    um = sorted(set(d.unit_id) - set(g.unit_id))
    if um:
        raise ValueError(f"districts without boundary: {um}")
    g["name"] = g.district
    g["admin_level"] = 2
    g["source_pop"] = g.unit_id.map(tot).fillna(0)
    units = gpd.GeoDataFrame(g[["unit_id", "name", "admin_level", "source_pop", "geometry"]], crs=4326)
    meta = {"sources": ["DOSM Census 2020 via OpenDOSM population_district (2020 rows)", "DOSM district boundaries (data-open)"],
            "unit_level": "district (160)"}
    return AdapterResult(counts=counts, units=units, meta=meta)
