"""Singapore: Census of Population 2020 (Department of Statistics), resident population by
planning area/subzone and ethnic group (CMIO: Chinese, Malays, Indians, Others), with each
group's detailed ethnic/dialect groups from the national detailed tables (two-level method:
the subzone gives the group total, the national table gives the split; DECISIONS D-011).

Residents only (citizens and permanent residents, 4.04 M). Non-residents (about 1.6 M in 2020:
work-permit holders, foreign domestic workers, students, pass holders) have no published
ethnic or nationality breakdown by area; rescaling to the grid gives each subzone's grid
population its resident mix (documented in NOTES.md).
Boundaries: URA Master Plan 2019 subzones (no sea), data.gov.sg, matched by name.
"""
from __future__ import annotations

import re
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "sgp"
SOURCE_ID = "SGP"
GROUPS = {"Chinese": "cop2020_chinese_detailed.csv", "Malays": "cop2020_malay_detailed.csv",
          "Indians": "cop2020_indian_detailed.csv", "Others": "cop2020_others_detailed.csv"}


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def subzones() -> pd.DataFrame:
    d = pd.read_csv(RAW / "cop2020_planning_area_subzone_ethnic_sex.csv")
    d = d[d.Number != "Total"].copy()
    pa = None
    rows = []
    for r in d.itertuples(index=False):
        m = re.match(r"^(.*?)\s*-\s*Total$", r.Number.strip())
        if m:
            pa = m.group(1)
            continue
        rows.append((pa, r.Number, r.Total_Total, r.Chinese_Total, r.Malays_Total, r.Indians_Total, r.Others_Total))
    s = pd.DataFrame(rows, columns=["pa", "sz", "total", "Chinese", "Malays", "Indians", "Others"])
    for c in ("total", "Chinese", "Malays", "Indians", "Others"):
        s[c] = pd.to_numeric(s[c].replace("-", 0), errors="coerce").fillna(0)
    s["unit_id"] = (s.pa.str.upper() + "|" + s.sz.str.upper()).str.replace(r"\s+", " ", regex=True)
    return s


def national_split(group: str) -> pd.Series:
    d = pd.read_csv(RAW / GROUPS[group])
    tot = d[d.Number == "Total"].iloc[0]
    cols = [c for c in d.columns if c.endswith("_Total") and c != "Total_Total"]
    sh = pd.Series({c[: -len("_Total")]: float(tot[c]) for c in cols})
    return sh / sh.sum()


def run():
    from pipeline.build import AdapterResult
    xw = crosswalk()
    s = subzones()
    parts = []
    for g in GROUPS:
        sp = national_split(g)
        for sub, share in sp.items():
            parts.append(pd.DataFrame({"unit_id": s.unit_id, "source_code": f"{g}|{sub}", "n": s[g] * share}))
    long = pd.concat(parts, ignore_index=True)
    long = long[long.n > 0]
    c = long.merge(xw, on="source_code", how="left")
    if c.group_id.isna().any():
        raise ValueError(f"crosswalk lacks {sorted(c[c.group_id.isna()].source_code.unique())}")
    c["count"] = c.n * c.share
    c["source_id"] = SOURCE_ID
    c["year"] = 2020
    counts = c[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]]
    g = gpd.read_file(RAW / "mp2019_subzone_no_sea.geojson").to_crs(4326)
    g["unit_id"] = (g.PLN_AREA_N.str.upper() + "|" + g.SUBZONE_N.str.upper()).str.replace(r"\s+", " ", regex=True)
    um = sorted(set(s.unit_id) - set(g.unit_id))
    if um:
        raise ValueError(f"census subzones without boundary: {um}")
    g["name"] = g.SUBZONE_N.str.title()
    g["admin_level"] = 3
    g["source_pop"] = g.unit_id.map(s.set_index("unit_id").total).fillna(0)
    g["rescale_group"] = g.PLN_AREA_N
    units = gpd.GeoDataFrame(g[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], crs=4326)
    meta = {"sources": ["SingStat Census of Population 2020: resident population by planning area/subzone and ethnic group; detailed ethnic group tables (data.gov.sg)",
                        "URA Master Plan 2019 subzone boundary (no sea)"],
            "unit_level": "subzone (332; populated subzones carry counts)", "mix_level": "national (detailed groups within CMIO)",
            "residents_only": True}
    return AdapterResult(counts=counts, units=units, meta=meta)
