"""Placement inside counting units by many small census polygons (city detail, Dec 2026).

For `pipeline.build.refine_fine` (`AdapterResult.fine_labels` / `fine_counts`): an adapter keeps its
counts by municipality or comuna and places each group inside the unit by a block-level table
(Colombian secciones, Mexican AGEBs, Chilean manzanas). Many of these polygons are smaller than a
WorldPop 100 m cell, so:

- `cell_labels` labels every populated cell with the sub-unit whose polygon contains its centre
  (several polygons may share one sub-unit id, e.g. the manzanas of a sección). Cells on streets
  or between blocks take the nearest labelled cell's sub-unit within `max_km`. Sub-units that own
  no cell are folded into the sub-unit of the labelled cell nearest to their representative point,
  so no block's people are lost; `own[s]` gives the sub-unit that holds sub-unit s.
- `weights` turns the adapter's unit counts into placement weights (sub, group_id, count) with
  `pipeline.finesplit.disaggregate` (fine category chains per row, `quantum` chunks for small rows
  so the table stays small) and folds them with `own`.

refine_fine uses the weights after resolve and overlays; unit and national totals are unchanged.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def cell_labels(cells, geoms, sub: np.ndarray, max_km: float = 2.0):
    """geoms: GeoSeries (EPSG:4326); sub: positive int per polygon (shared ids allowed; later polygons
    win overlaps). Returns (lab per cell, own: array indexed by sub id, info)."""
    from . import cells as C
    g = geoms.reset_index(drop=True)
    sub = np.asarray(sub, dtype=np.uint32)
    lab = C.rasterize_labels(cells, g, sub)
    lab, info = C.fill_unlabelled(cells, lab, max_km=max_km)
    n = int(sub.max()) + 1
    owned = np.bincount(lab, minlength=n) > 0
    own = np.arange(n, dtype=np.int64)
    present = np.zeros(n, bool)
    present[sub] = True
    miss = np.flatnonzero(present & ~owned)
    if len(miss):
        # one representative point per missing sub-unit: that of its largest polygon
        import shapely
        geo = g.values
        rows = pd.DataFrame({"sub": sub, "area": shapely.area(geo)})       # degrees²: only to rank
        rows = rows[np.isin(rows["sub"].to_numpy(), miss) & ~(shapely.is_missing(geo) | shapely.is_empty(geo))]
        first = rows.sort_values("area", ascending=False).drop_duplicates("sub")
        rp = shapely.point_on_surface(geo[first.index.to_numpy()])
        x, y = shapely.get_x(rp), shapely.get_y(rp)
        ok = np.isfinite(x) & np.isfinite(y)
        tgt = C.nearest_label(cells, lab, x[ok], y[ok])
        own[first["sub"].to_numpy()[ok]] = tgt
        info["sub_units_without_point"] = int(len(miss) - ok.sum())
    info["sub_units"] = int(present.sum())
    info["sub_units_without_cells_folded"] = int(len(miss))
    info["pop_without_sub_unit"] = float(cells.pop[lab == 0].sum())
    return lab, own, info


def weights(counts: pd.DataFrame, fine: pd.DataFrame, own: np.ndarray, sub_of: pd.Series,
            quantum: float | None = 25.0, seed: int = 0) -> tuple[pd.DataFrame, dict]:
    """counts: unit_id, group_id, count, fcat (chain); fine: fine_id, parent_id, fcat, count.
    sub_of maps fine_id -> sub id. Returns (fine_counts sub, group_id, count) and info."""
    from .finesplit import disaggregate
    c = counts[["unit_id", "group_id", "count", "fcat"]].copy()
    c = c[c["count"] > 0]
    out = disaggregate(c, fine, quantum=quantum, seed=seed)
    info = {"weight_rows_before_fold": int(len(out)),
            "pop_by_fine_category": out.groupby("fcat_used")["count"].sum().round(0).to_dict()}
    out = out[out["fcat_used"] != ""]          # units without fine data: refine_fine fills them
    s = out["unit_id"].map(sub_of)
    if s.isna().any():
        raise ValueError(f"fine units without sub id: {out.loc[s.isna(), 'unit_id'].unique()[:5]}")
    out["sub"] = own[s.to_numpy().astype(np.int64)]
    fc = out.groupby(["sub", "group_id"], as_index=False, observed=True)["count"].sum()
    info["weight_rows"] = int(len(fc))
    return fc, info


def copy_pattern(fc: pd.DataFrame, src: str, dst: list[str], drop_src: bool = False, scale: float = 1e-6) -> pd.DataFrame:
    """Add weights for groups that overlays create (dst) with the pattern of another weight group (src).

    refine_fine normalises each group's weights inside a unit, so the copies are scaled down
    (`scale`): they set where the overlay's people go without changing the sub-units' share of the
    unit's people, which places the groups the fine table does not know."""
    base = fc[fc["group_id"] == src]
    extra = [base.assign(group_id=g, count=base["count"] * scale) for g in dst if g != src]
    out = pd.concat([fc, *extra], ignore_index=True) if extra else fc
    return out[out["group_id"] != src] if drop_src else out
