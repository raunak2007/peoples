"""Puerto Rico: 2020 Census Detailed DHC-A at census tract, with the same method as the United States
adapter (sources/USA/adapter.py), plus one Puerto Rico rule.

WorldPop grids Puerto Rico separately (pri_pop_2025.tif), so it has its own adapter. The Detailed
DHC-A and P.L. 94-171 files cover Puerto Rico (PR-TRACT, pr2020.pl.zip).

Puerto Rico rule: nearly everyone is Hispanic of Puerto Rican origin, so origin alone would colour
the island one leaf. Census race is the only differentiator, and the taxonomy has Puerto Rico
race leaves (as for Cuba and the Dominican Republic): people of Puerto Rican origin are split by
the tract's Hispanic race shares (P1 minus P2): White alone -> edn.white_pri, Black alone ->
afd.afro_puerto_rican, every other race answer (Some Other Race, two or more races, Asian, NHPI)
-> mix.puerto_rican. American Indian alone people are already in the AIAN pool (Taino etc.).
No ACS ancestry split (no White write-in split is needed here).
"""
from __future__ import annotations

import importlib.util
import logging
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
USA = HERE.parent / "USA" / "adapter.py"
log = logging.getLogger("dots")


def _usa():
    spec = importlib.util.spec_from_file_location("adapter_usa_for_pri", USA)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def race_split(out: pd.DataFrame, pl: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    p = pl.set_index("geo")
    h = p["P2_2"].where(p["P2_2"] > 0)
    w = ((p["P1_3"] - p["P2_5"]).clip(lower=0) / h).fillna(0.0)
    b = ((p["P1_4"] - p["P2_6"]).clip(lower=0) / h).fillna(0.0)
    pr = out[out.code == "HISP|Puerto Rican"]
    white = pr.assign(code="PR|White, Puerto Rican origin", count=pr["count"] * pr.geo.map(w).fillna(0))
    black = pr.assign(code="PR|Black, Puerto Rican origin", count=pr["count"] * pr.geo.map(b).fillna(0))
    out = out.copy()
    sel = out.code == "HISP|Puerto Rican"
    out.loc[sel, "count"] = out.loc[sel, "count"] - out.loc[sel, "geo"].map(white.set_index("geo")["count"]).fillna(0) \
        - out.loc[sel, "geo"].map(black.set_index("geo")["count"]).fillna(0)
    out = pd.concat([out, white, black], ignore_index=True)
    return out[out["count"] > 0], {"white_pri": float(white["count"].sum()), "afro_puerto_rican": float(black["count"].sum())}


def run():
    from pipeline.build import AdapterResult
    usa = _usa()
    usa.SOURCE_ID = "PRI"
    out, info, _, pl = usa.build({"72"}, pr=True)
    out, rinfo = race_split(out, pl)
    info["race_split"] = rinfo
    counts = usa.to_counts(out, crosswalk())
    counts["source_id"] = "PRI"
    units = usa.tract_units({"72"}, pl)
    log.info("PRI allocation: %s", info)
    return AdapterResult(counts=counts, units=units, meta={
        "sources": ["2020 Census Detailed DHC-A T01001 (Puerto Rico tracts)", "2020 Census P.L. 94-171 P1/P2 (Puerto Rico tracts)"],
        "allocation": info})
