"""Populated grid cells and their unit labels.

The 100 m constrained grid is mostly empty, so a country is held as a sparse list of populated
cells: flat raster index (row-major), population, and a unit label. This keeps India-sized
countries within a few GB of memory.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import rasterio
from rasterio import features
from rasterio.windows import Window
from scipy.spatial import cKDTree

from .paths import grid_path, interim

BLOCK_ROWS = 2048


@dataclass
class Cells:
    idx: np.ndarray        # int64 flat index into the raster, ascending
    pop: np.ndarray        # float32 people per cell
    shape: tuple[int, int]
    transform: rasterio.Affine

    @property
    def rows(self) -> np.ndarray:
        return self.idx // self.shape[1]

    @property
    def cols(self) -> np.ndarray:
        return self.idx % self.shape[1]

    def xy(self) -> tuple[np.ndarray, np.ndarray]:
        """Cell-centre lon/lat."""
        t = self.transform
        return (t.c + (self.cols + 0.5) * t.a, t.f + (self.rows + 0.5) * t.e)


def load_cells(iso3: str, refresh: bool = False) -> Cells:
    cache = interim(iso3) / "cells.npz"
    src = grid_path(iso3)
    with rasterio.open(src) as ds:
        shape, transform, nodata = (ds.height, ds.width), ds.transform, ds.nodata
        if cache.exists() and not refresh and cache.stat().st_mtime >= src.stat().st_mtime:
            z = np.load(cache)
            return Cells(z["idx"], z["pop"], shape, transform)
        idx_parts, pop_parts = [], []
        rows = max(32, min(BLOCK_ROWS, 40_000_000 // max(ds.width, 1)))  # wide grids (USA, RUS) read in thin strips
        for r0 in range(0, ds.height, rows):
            h = min(rows, ds.height - r0)
            a = ds.read(1, window=Window(0, r0, ds.width, h))
            m = (a > 0) & np.isfinite(a)
            if nodata is not None:
                m &= a != nodata
            flat = np.flatnonzero(m)
            idx_parts.append(flat.astype(np.int64) + r0 * ds.width)
            pop_parts.append(a.ravel()[flat].astype(np.float32))
    c = Cells(np.concatenate(idx_parts), np.concatenate(pop_parts), shape, transform)
    np.savez(cache, idx=c.idx, pop=c.pop)
    return c


def rasterize_labels(cells: Cells, geoms, labels: np.ndarray) -> np.ndarray:
    """Label each populated cell with the unit polygon containing its centre (0 = none).

    `geoms` is a GeoSeries in EPSG:4326, `labels` positive integers aligned with it.
    Done in row blocks so the full-size label raster never exists in memory.
    """
    out = np.zeros(cells.idx.shape, dtype=np.uint32)
    width = cells.shape[1]
    # Keep each rasterised block under ~60 M cells (Russia's grid is 432,000 columns wide).
    block_rows = max(64, min(BLOCK_ROWS, 60_000_000 // max(width, 1)))
    t = cells.transform
    sidx = geoms.sindex
    starts = np.searchsorted(cells.idx, np.arange(0, cells.shape[0] + block_rows, block_rows, dtype=np.int64) * width)
    for b, r0 in enumerate(range(0, cells.shape[0], block_rows)):
        lo, hi = starts[b], starts[b + 1]
        if lo == hi:
            continue
        h = min(block_rows, cells.shape[0] - r0)
        # Narrow the block to the populated columns to keep rasterize cheap.
        local = cells.idx[lo:hi] - r0 * width
        rr, cc = local // width, local % width
        c0, c1 = int(cc.min()), int(cc.max()) + 1
        win_t = rasterio.Affine(t.a, t.b, t.c + c0 * t.a, t.d, t.e, t.f + r0 * t.e)
        bbox = (win_t.c, win_t.f + h * t.e, win_t.c + (c1 - c0) * t.a, win_t.f)
        hits = sidx.query(_box(*bbox))
        if len(hits) == 0:
            continue
        shapes = ((geoms.iloc[i], int(labels[i])) for i in hits)
        block = features.rasterize(shapes, out_shape=(h, c1 - c0), transform=win_t, fill=0, dtype="uint32")
        out[lo:hi] = block[rr, cc - c0]
    return out


def _box(x0, y0, x1, y1):
    from shapely.geometry import box
    return box(x0, y0, x1, y1)


def fill_unlabelled(cells: Cells, lab: np.ndarray, max_km: float = 5.0) -> tuple[np.ndarray, dict]:
    """Give unlabelled populated cells the label of the nearest labelled cell within max_km.

    Coastal and border cells often fall just outside generalised boundaries. Cells further
    than max_km from any labelled cell keep label 0 and are reported.
    """
    miss = lab == 0
    info = {"unlabelled_cells": int(miss.sum()), "unlabelled_pop": float(cells.pop[miss].sum())}
    if not miss.any() or miss.all():
        info["filled_pop"] = 0.0
        return lab, info
    x, y = cells.xy()
    k = np.cos(np.radians(np.nanmean(y)))
    pts = np.column_stack([x * k, y])
    have = np.flatnonzero(~miss)
    if len(have) > 20_000_000:  # a subsample is plenty to find the nearest unit
        have = np.random.default_rng(0).choice(have, 20_000_000, replace=False)
    tree = cKDTree(pts[have])
    d, j = tree.query(pts[miss], distance_upper_bound=max_km / 111.0)
    ok = np.isfinite(d)
    lab = lab.copy()
    mi = np.flatnonzero(miss)
    lab[mi[ok]] = lab[have[j[ok]]]
    info["filled_pop"] = float(cells.pop[mi[ok]].sum())
    info["still_unlabelled_pop"] = float(cells.pop[mi[~ok]].sum())
    return lab, info


def nearest_label(cells: Cells, lab: np.ndarray, lon: np.ndarray, lat: np.ndarray) -> np.ndarray:
    """Label of the labelled cell nearest to each point (for units too small to own a cell)."""
    x, y = cells.xy()
    k = np.cos(np.radians(np.nanmean(y)))
    have = np.flatnonzero(lab > 0)
    tree = cKDTree(np.column_stack([x[have] * k, y[have]]))
    _, j = tree.query(np.column_stack([lon * k, lat]))
    return lab[have[j]]
