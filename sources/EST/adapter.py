"""Estonia: Population and Housing Census 2021 (register-based, Statistics Estonia), table RL21429
"Population by ethnic nationality, sex, age group and place of residence (administrative unit),
31 December 2021", all ages, both sexes, fetched from the PxWeb API (andmed.stat.ee) as JSON.

Units: the 79 municipalities (15 cities, 64 rural municipalities; Tallinn as one unit), mean
~17,000 people and ~24 km across, used directly. Boundaries: Maa-amet (Estonian Land Board) EHAK
municipality shapefile (omavalitsus_shp.zip, 2024-12-01 export), matched on the 4-digit EHAK
code inside the census place code; four codes changed after 2021 (CODE_CHANGES).
Ethnic nationality: 13 named groups, "other" and "unknown".
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "est"
ISO3 = "EST"
SOURCE_ID = "EST"
YEAR = 2021
CODE_CHANGES = {"0514": "0515", "0735": "0736", "0855": "0857", "0142": "0145"}  # 2021 EHAK -> 2024 EHAK
MUNI = re.compile(r"00\d{6}(000001|0000[LMV]4)")


def read_table() -> tuple[pd.DataFrame, pd.Series]:
    meta = json.load(open(RAW / "RL21429_meta.json"))
    eth = [v for v in meta["variables"] if v["code"] == "Rahvus"][0]
    labels = dict(zip(eth["values"], eth["valueTexts"]))
    d = json.load(open(RAW / "RL21429_total.json"))["data"]
    t = pd.DataFrame([(r["key"][1], r["key"][3], float(r["values"][0])) for r in d], columns=["place", "eth", "n"])
    nat = t[t.place == "1"].set_index("eth").n
    t = t[t.place.str.fullmatch(MUNI.pattern)].copy()
    t["unit_id"] = t.place.str[4:8].replace(CODE_CHANGES)
    pop = t[t.eth == "1"].set_index("unit_id").n
    t = t[t.eth != "1"]
    t["source_code"] = t.eth.map(labels)
    # Groups differ from the published municipal totals by at most a few people (statistical
    # disclosure control); the sum of groups is used as the unit population.
    if (t.groupby("unit_id").n.sum() - pop).abs().max() > 10 or pop.sum() != nat["1"]:
        raise ValueError("ethnic groups do not sum to municipal totals / national total")
    pop = t.groupby("unit_id").n.sum()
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
    g = gpd.read_file(RAW / "omavalitsus" / "omavalitsus.shp")
    g["unit_id"] = g.OKOOD.astype(str)
    miss = sorted(set(pop.index) ^ set(g.unit_id))
    if miss:
        raise ValueError(f"municipalities without a match: {miss}")
    g["name"] = g.ONIMI
    g["admin_level"] = 2
    g["source_pop"] = g.unit_id.map(pop)
    units = g[["unit_id", "name", "admin_level", "source_pop", "geometry"]].to_crs(4326)
    units["geometry"] = units.geometry.make_valid()
    return AdapterResult(counts=counts, units=units, meta={
        "sources": ["Statistics Estonia RL21429 (census 2021, ethnic nationality by municipality)"],
        "unit_level": "municipality (79)", "boundaries": "Maa-amet EHAK municipalities (2024-12-01 export)",
        "source_total": int(pop.sum())})
