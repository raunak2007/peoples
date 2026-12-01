"""Ukraine: All-Ukrainian Population Census 2001, table 5.1W "Distribution of the population by
nationality and native language" (State Statistics Committee of Ukraine), one page set per region.

The census is from 2001. Ukraine has had no census since, and mass displacement since 2014 and
especially since 2022 makes these shares stale (source.yaml `stale: true`). The 2001 census is used
for all of Ukraine's grid, including Crimea and Sevastopol: WorldPop places them in Ukraine's grid
and the RUS adapter leaves them out, so Russia's 2021 census (which did enumerate Crimea) is not
used there. This is stated in the source panel.

Raw files: 27 regions + Ukraine, 6 HTML pages each (25 nationalities per page), saved from
http://2001.ukrcensus.gov.ua/results/nationality_population/nationality_popul1/select_5/. Each
region's nationalities (134 rows including "not stated" and "other") sum exactly to its
permanent population, which the adapter checks. Raion-level tables exist only in the
census database (database.ukrcensus.gov.ua), which returns 503 from here.

Units: 27 regions (24 oblasts, Crimea, Kyiv city, Sevastopol city council; geoBoundaries UKR
ADM1, matched on KOATUU -> ISO 3166-2). Counts are placed inside each region by GREG homelands
(pipeline.model_tier4.model_regions, DECISIONS D-020).
"""
from __future__ import annotations

import re
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "ukr"
ISO3 = "UKR"
SOURCE_ID = "UKR"
YEAR = 2001
TOTAL = "Все населення"
# Census region code (KOATUU) -> ISO 3166-2:UA. Equal except where KOATUU differs.
KOATUU = ["01", "05", "07", "12", "14", "18", "21", "23", "26", "32", "35", "44", "46", "48", "51",
          "53", "56", "59", "61", "63", "65", "68", "71", "73", "74", "80", "85"]
ISO = {"01": "UA-43", "44": "UA-09", "73": "UA-77", "80": "UA-30", "85": "UA-40"}
ROW = re.compile(r'<tr ><td class="trdot"[^>]*>([^<]*)</td><td[^>]*><font[^>]*>([^<]*)</font>')


def read_region(k: str) -> dict[str, int]:
    rows: dict[str, int] = {}
    for n in range(1, 7):
        h = (RAW / "oblast" / f"k{k}_n{n}.html").read_bytes().decode("cp1251")
        for name, v in ROW.findall(h):
            v = v.strip()
            rows[name.strip().lstrip("-")] = 0 if v in ("-", "x") else int(v)  # the national table writes "-комі"
    total = rows.pop(TOTAL)
    if len(rows) != 134 or sum(rows.values()) != total:
        raise ValueError(f"region {k}: {len(rows)} rows, sum {sum(rows.values())} vs total {total}")
    return rows


def read_table() -> pd.DataFrame:
    out = []
    for k in KOATUU:
        out += [(ISO.get(k, f"UA-{k}"), c, v) for c, v in read_region(k).items() if v > 0]
    t = pd.DataFrame(out, columns=["unit_id", "source_code", "n"])
    nat = read_region("00")
    s = t.groupby("source_code").n.sum()
    bad = {c: (v, int(s.get(c, 0))) for c, v in nat.items() if v != s.get(c, 0)}
    if bad:
        raise ValueError(f"regions do not add up to Ukraine: {bad}")
    return t


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def run():
    from pipeline.model_tier4 import model_regions
    t = read_table()
    m = t.merge(crosswalk(), on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk lacks {sorted(m[m.group_id.isna()].source_code.unique())}")
    m["count"] = m.n * m.share
    counts = m[["unit_id", "group_id", "count", "basis", "confidence"]].copy()
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    pop = t.groupby("unit_id").n.sum()
    u = gpd.read_file(RAW / "geoBoundaries-UKR-ADM1.geojson").rename(columns={"shapeISO": "unit_id", "shapeName": "name"})
    u["geometry"] = u.geometry.make_valid()
    miss = sorted(set(pop.index) ^ set(u.unit_id))
    if miss:
        raise ValueError(f"regions without a match: {miss}")
    u["admin_level"] = 1
    u["source_pop"] = u.unit_id.map(pop)
    res = model_regions(ISO3, u[["unit_id", "name", "admin_level", "source_pop", "geometry"]].to_crs(4326), counts)
    res.meta.update({
        "sources": ["All-Ukrainian Population Census 2001, table 5.1W (nationality by region)"],
        "unit_level": "region (24 oblasts, Crimea, Kyiv, Sevastopol)",
        "placement": "within-region by GREG homelands (D-020)",
        "boundaries": "geoBoundaries UKR ADM1 (OSM 2017)", "source_total": int(pop.sum()),
        "stale": "2001 census; displacement since 2014 and 2022 not reflected",
        "crimea": "Crimea and Sevastopol from Ukraine's 2001 census (Russia's 2021 census is not used for Ukraine's grid)",
    })
    return res
