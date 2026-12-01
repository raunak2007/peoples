"""Kazakhstan: National Population Census 2021, statistical collection "Численность населения
Республики Казахстан по этносам, населенным пунктам и по возрастам" (Bureau of National
Statistics, published 2025-11-28), table 2.1 "population of ethnic groups by settlement".

Table 2.1 has 45 named ethnic groups plus "not stated" and "other nationalities" for every
settlement, rural district, district and region (KATO codes, census-date division: 14 oblasts and
the cities of Nur-Sultan, Almaty and Shymkent). Districts average more than 100 km across and the
only open district boundaries (geoBoundaries KAZ ADM2, OSM 2017) predate the 2018-2021 district
reforms and lack several cities, so the adapter uses the 17 regions (level 1 rows) with
geoBoundaries KAZ ADM1 (OSM 2017, 16 regions: Shymkent is merged into South Kazakhstan, the
census-date Turkestan oblast) and places counts inside each region by GREG homelands
(pipeline.model_tier4.model_regions, DECISIONS D-020).
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "kaz"
XLSX = RAW / "kaz_ethnos_settlements_2021.xlsx"
ISO3 = "KAZ"
SOURCE_ID = "KAZ"
YEAR = 2021
# KATO region code (first two digits) -> geoBoundaries ADM1 shapeISO
REGION = {"11": "KZ-AKM", "15": "KZ-AKT", "19": "KZ-ALM", "23": "KZ-ATY", "27": "KZ-ZAP",
          "31": "KZ-ZHA", "35": "KZ-KAR", "39": "KZ-KUS", "43": "KZ-KZY", "47": "KZ-MAN",
          "55": "KZ-PAV", "59": "KZ-SEV", "61": "KZ-YUZ", "63": "KZ-VOS", "71": "KZ-AST",
          "75": "KZ-ALA", "79": "KZ-YUZ"}  # 79 = Shymkent city, inside South Kazakhstan in 2017 boundaries


def read_table() -> pd.DataFrame:
    ws = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)["2.1"]
    rows = list(ws.iter_rows(values_only=True))
    hdr = [str(c).strip() for c in rows[3][4:47]]
    if hdr[-2:] != ["Не указавшие", "Другие национальности"]:
        raise ValueError(f"unexpected header {hdr[-3:]}")
    out = []
    national = None
    for r in rows[5:]:
        if r[0] not in (0, 1):
            continue
        vals = [0 if v in (None, "-", "x") else int(v) for v in r[4:47]]
        if sum(vals) != int(r[3]):
            raise ValueError(f"{r[2]}: groups {sum(vals)} vs total {r[3]}")
        if r[0] == 0:
            national = dict(zip(hdr, vals))
            continue
        uid = REGION[str(r[1]).zfill(9)[:2]]
        out += [(uid, h, v) for h, v in zip(hdr, vals) if v > 0]
    t = pd.DataFrame(out, columns=["unit_id", "source_code", "n"]).groupby(["unit_id", "source_code"], as_index=False).n.sum()
    s = t.groupby("source_code").n.sum()
    bad = {k: v for k, v in national.items() if v != s.get(k, 0)}
    if bad:
        raise ValueError(f"regions do not add up to the national row: {bad}")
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
    u = gpd.read_file(RAW / "geoBoundaries-KAZ-ADM1.geojson").rename(columns={"shapeISO": "unit_id", "shapeName": "name"})
    u["geometry"] = u.geometry.make_valid()
    miss = sorted(set(pop.index) ^ set(u.unit_id))
    if miss:
        raise ValueError(f"regions without a match: {miss}")
    u["admin_level"] = 1
    u["source_pop"] = u.unit_id.map(pop)
    res = model_regions(ISO3, u[["unit_id", "name", "admin_level", "source_pop", "geometry"]].to_crs(4326), counts)
    res.meta.update({
        "sources": ["BNS Kazakhstan, Census 2021 collection 'population by ethnic group, settlement and age', table 2.1"],
        "unit_level": "region (14 oblasts + Nur-Sultan + Almaty; Shymkent merged into South Kazakhstan)",
        "placement": "within-region by GREG homelands (D-020)",
        "boundaries": "geoBoundaries KAZ ADM1 (OSM 2017)", "source_total": int(pop.sum()),
    })
    return res
