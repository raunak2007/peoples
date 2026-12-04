"""Malta: national targets (census 2021 citizenship, NOTES.md) placed by the Eurostat 1 km census
grid's place of birth (city detail, Dec 2026). Before: Tier 4 homeland model with the same targets.

The Eurostat Census 2021 grid V3 (Maltese cells from NSO) gives for each of Malta's 408 populated
1 km cells: born in Malta, in another EU state, elsewhere. The national totals stay those of
`national_targets.csv`. Each cell's population is split over the target groups by IPF (rows: cell
population; columns: national target counts), seeded by where each kind of resident lives:
- Maltese and 'more than one racial origin' (taken from Maltese citizens): born in Malta, plus 15%
  of the foreign-born (returnees born in the UK, Australia, Canada ...: 25.7% are foreign-born
  against 22.2% foreign citizens);
- EU citizens (Italians, Bulgarians and the 'Other EU' block): born in another EU state;
- all others (British, Indians, Filipinos, Serbs, Latin Americans, Africans ...): born outside the EU.
So St Julian's, Sliema, Msida, Gżira and St Paul's Bay get the foreigners and Gozo and the south the
Maltese. Cells under 50 people take their 10 km cell's composition.
"""
from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ISO3 = "MLT"
CC = "MT"
RAW = ROOT / "data" / "raw" / ISO3.lower()
SOURCE_ID = ISO3
YEAR = 2021
SMALL = 50
NATIVE = {"seu.maltese", "mix.unspecified"}
EU_NAMED = {"seu.italian_people", "eeu.bulgarian"}
RETURNEE = 0.15


# End-2025 update (coordinator review, 4 Dec 2026): the census-2021 targets left Malta's post-2021
# growth (519,562 -> 588,254 at end 2025, almost all foreign workers) to the build's uniform rescale,
# which inflated the Maltese and kept Indians, Nepalis and Filipinos at their 2021 counts.
POP_2025 = 588254             # NSO, resident population at end 2025 (the build's grid total)
NONMALTESE_2025 = 0.311       # NSO end-2025 release: 31.1% non-Maltese citizens (Maltese 405,312 on 1 Jan 2025)
EU_OF_FOREIGN_2025 = 45771 / (45771 + 123167)   # Eurostat migr_pop1ctz MT, 1 Jan 2025: EU27 / non-EU27 citizens


def _fit(base: pd.Series, floor: pd.Series, total: float) -> pd.Series:
    """x = max(floor, s * base) with s chosen so that x sums to total (floors scaled down if they exceed it)."""
    floor = floor.reindex(base.index, fill_value=0.0)
    if floor.sum() >= total:
        return floor / floor.sum() * total
    lo, hi = 0.0, total / max(base.sum(), 1e-12) * 2 + 1
    for _ in range(200):
        s = (lo + hi) / 2
        lo, hi = (s, hi) if np.maximum(floor, s * base).sum() < total else (lo, s)
    x = np.maximum(floor, s * base)
    return x / x.sum() * total


def groups(update_2025: bool = True) -> pd.DataFrame:
    t = pd.read_csv(HERE / "national_targets.csv")
    t["cls"] = np.where(t.group_id.isin(NATIVE), "NAT",
                        np.where(t.group_id.isin(EU_NAMED) | t.source.str.contains("'Other EU'"), "EU_OTH", "OTH"))
    t = t.groupby(["group_id", "cls"], as_index=False)["share"].sum()
    if not update_2025:
        return t
    # class totals at end 2025, then each foreign class: max(Jobsplus Dec 2025 employed-worker
    # count, 2021 share scaled) per group (workers only: a floor, dependants are not in it)
    fl = pd.read_csv(HERE / "floors_2025.csv").groupby("group_id")["people"].sum() / POP_2025
    tot = {"NAT": 1 - NONMALTESE_2025, "EU_OTH": NONMALTESE_2025 * EU_OF_FOREIGN_2025,
           "OTH": NONMALTESE_2025 * (1 - EU_OF_FOREIGN_2025)}
    parts = []
    for cls, part in t.groupby("cls"):
        b = part.set_index("group_id")["share"]
        x = b / b.sum() * tot[cls] if cls == "NAT" else _fit(b, fl, tot[cls])
        parts.append(pd.DataFrame({"group_id": x.index, "cls": cls, "share": x.to_numpy()}))
    return pd.concat(parts, ignore_index=True)


def run():
    from pipeline.build import AdapterResult
    g = pd.read_csv(RAW / f"census_grid_2021_{CC}_birthplace.csv")
    g = g[g.SPATIAL.str.contains("CRS3035RES1000m") & (g["T"] > 0)].copy().reset_index(drop=True)
    g["cell"] = g.SPATIAL.str.split("_").str[-1]
    g["y"] = g.cell.str.extract(r"N(\d+)E")[0].astype(int)
    g["x"] = g.cell.str.extract(r"E(\d+)$")[0].astype(int)
    g["k10"] = "N" + (g.y // 10000).astype(str) + "E" + (g.x // 10000).astype(str)
    cats = ["NAT", "EU_OTH", "OTH"]
    s = g[cats].clip(lower=0).to_numpy(float)
    rs = s.sum(axis=1, keepdims=True)
    t10 = g.groupby("k10")[cats].sum().clip(lower=0)
    t10 = t10.div(t10.sum(axis=1).replace(0, np.nan), axis=0).reindex(g.k10).to_numpy()
    use10 = ((g["T"].to_numpy() < SMALL) | (rs[:, 0] <= 0)) & ~np.isnan(t10).any(axis=1)
    sh = np.where(use10[:, None], t10, np.divide(s, rs, out=np.zeros_like(s), where=rs > 0))
    sh = np.nan_to_num(sh)
    sh[sh.sum(axis=1) == 0, 0] = 1.0
    n = sh / sh.sum(axis=1, keepdims=True) * g["T"].to_numpy()[:, None]
    t = groups()
    base = {"NAT": n[:, 0] + RETURNEE * (n[:, 1] + n[:, 2]), "EU_OTH": n[:, 1], "OTH": n[:, 2]}
    S = np.column_stack([base[c] for c in t.cls]) + 1e-4 * n.sum(axis=1)[:, None]
    rows = n.sum(axis=1)
    cols = t.share.to_numpy() / t.share.sum() * rows.sum()
    A = S.copy()
    for _ in range(500):
        A *= (cols / A.sum(axis=0))[None, :]
        A *= (rows / A.sum(axis=1))[:, None]
    counts = pd.DataFrame(A, columns=t.group_id).assign(unit_id=g.cell.to_numpy()).melt(
        id_vars="unit_id", var_name="group_id", value_name="count")
    counts = counts[counts["count"] > 0.01]
    counts["basis"] = "citizenship"
    counts["confidence"] = "medium"
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    geom = shapely.box(g.x.to_numpy(), g.y.to_numpy(), g.x.to_numpy() + 1000, g.y.to_numpy() + 1000)
    units = gpd.GeoDataFrame({"unit_id": g.cell.to_numpy(), "name": g.cell.to_numpy(), "admin_level": 9,
                              "source_pop": g["T"].to_numpy(), "rescale_group": g.k10.to_numpy()}, geometry=geom, crs=3035).to_crs(4326)
    meta = {"sources": ["national_targets.csv (NSO census 2021 citizenship and racial origin)",
                        "Eurostat Census 2021 1 km grid V3 (Maltese cells from NSO): place of birth"],
            "unit_level": "1 km census grid cell", "mix_level": "IPF of national targets over cells, seeded by place of birth",
            "units": int(len(g)), "population": float(g["T"].sum()), "born_abroad_share": float(n[:, 1:].sum() / n.sum()),
            "ipf_col_err": float(np.abs(A.sum(axis=0) - cols).max()), "cells_using_10km_mix": int(use10.sum())}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units, meta=meta)
