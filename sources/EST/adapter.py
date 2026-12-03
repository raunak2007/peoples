"""Estonia: Population and Housing Census 2021 (register-based, Statistics Estonia), table RL21429
"Population by ethnic nationality, sex, age group and place of residence (administrative unit),
31 December 2021", all ages, both sexes, fetched from the PxWeb API (andmed.stat.ee) as JSON.

Units: the 79 municipalities (15 cities, 64 rural municipalities), mean ~17,000 people and ~24 km
across, except Tallinn and Kohtla-Järve, which the same table also gives by city district
(linnaosa: Tallinn 8, Kohtla-Järve 5). Those 13 district rows replace the two city rows (city
detail audit, "A-lite"); they sum exactly to the city rows and are rescaled to the grid per city
(rescale_group, D-014). Boundaries: Maa-amet (Estonian Land Board) EHAK municipality shapefile
(omavalitsus_shp.zip, 2024-12-01 export), matched on the 4-digit EHAK code inside the census place
code; four codes changed after 2021 (CODE_CHANGES). District polygons: the linnaosa rows of the
EHAK settlement-unit shapefile (city/asustusyksus_shp.zip, same export), matched on the 4-digit
district code.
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
DISTRICT = re.compile(r"00\d{10}[LMV]6")          # city district (linnaosa) rows
SPLIT_CITIES = {"0784": "Tallinn", "0321": "Kohtla-Järve"}


def read_table() -> tuple[pd.DataFrame, pd.Series]:
    meta = json.load(open(RAW / "RL21429_meta.json"))
    eth = [v for v in meta["variables"] if v["code"] == "Rahvus"][0]
    labels = dict(zip(eth["values"], eth["valueTexts"]))
    d = json.load(open(RAW / "RL21429_total.json"))["data"]
    t = pd.DataFrame([(r["key"][1], r["key"][3], float(r["values"][0])) for r in d], columns=["place", "eth", "n"])
    nat = t[t.place == "1"].set_index("eth").n
    dist = t[t.place.str.fullmatch(DISTRICT.pattern) & t.place.str[4:8].isin(set(SPLIT_CITIES))].copy()
    t = t[t.place.str.fullmatch(MUNI.pattern)].copy()
    t["unit_id"] = t.place.str[4:8].replace(CODE_CHANGES)
    # city rows -> their district rows (EHAK district code = characters 9-12)
    dist["unit_id"] = dist.place.str[4:8] + "-" + dist.place.str[8:12]
    for city in SPLIT_CITIES:
        a = t[t.unit_id == city].groupby("eth").n.sum()
        b = dist[dist.unit_id.str[:4] == city].groupby("eth").n.sum()
        # Tallinn's districts sum exactly; Kohtla-Järve's differ by up to 24 people (disclosure control)
        if (a - b.reindex(a.index, fill_value=0)).abs().max() > 30:
            raise ValueError(f"districts of {city} do not sum to the city")
    t = pd.concat([t[~t.unit_id.isin(set(SPLIT_CITIES))], dist], ignore_index=True)
    pop = t[t.eth == "1"].set_index("unit_id").n
    t = t[t.eth != "1"]
    t["source_code"] = t.eth.map(labels)
    # Groups differ from the published municipal totals by at most a few people (statistical
    # disclosure control); the sum of groups is used as the unit population.
    if (t.groupby("unit_id").n.sum() - pop).abs().max() > 15 or abs(pop.sum() - nat["1"]) > 30:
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
    g["name"] = g.ONIMI
    g["admin_level"] = 2
    d = gpd.read_file(f"zip://{RAW / 'city' / 'asustusyksus_shp.zip'}!asustusyksus.shp")
    d = d[(d.TYYP == "6") & d.OKOOD.isin(set(SPLIT_CITIES))].copy()
    d["unit_id"] = d.OKOOD + "-" + d.AKOOD
    d["name"] = d.ANIMI
    d["admin_level"] = 3
    d["rescale_group"] = d.OKOOD
    g = g[~g.unit_id.isin(set(SPLIT_CITIES))].copy()
    g["rescale_group"] = g.unit_id
    g = pd.concat([g, d], ignore_index=True)
    miss = sorted(set(pop.index) ^ set(g.unit_id))
    if miss:
        raise ValueError(f"units without a match: {miss}")
    g["source_pop"] = g.unit_id.map(pop)
    units = gpd.GeoDataFrame(g[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]],
                             geometry="geometry", crs=g.crs).to_crs(4326)
    units["geometry"] = units.geometry.make_valid()
    return AdapterResult(counts=counts, units=units, meta={
        "sources": ["Statistics Estonia RL21429 (census 2021, ethnic nationality by municipality)"],
        "unit_level": "municipality (77) + city district (Tallinn 8, Kohtla-Järve 5)",
        "boundaries": "Maa-amet EHAK municipalities and settlement units (2024-12-01 export)",
        "source_total": int(pop.sum())})
