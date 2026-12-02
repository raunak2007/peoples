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


def load_cells(iso3: str, refresh: bool = False, adjust: bool = True) -> Cells:
    """The country's populated cells; with `adjust`, scaled to 2026 region populations where war or
    displacement has moved people since the grid was made (taxonomy/overlays/displacement)."""
    c = _load_cells(iso3, refresh)
    if adjust:
        c = adjust_camps(iso3, adjust_population(iso3, c)) if iso3.upper() not in ("ISR", "PSE") else c
    if adjust and iso3.upper() in ("ISR", "PSE"):
        from . import isr_pse
        if isr_pse.available():
            return isr_pse.surface(iso3.upper(), c, rasterize_labels, fill_unlabelled, Cells)
    return c


def adjust_population(iso3: str, c: Cells) -> Cells:
    """Scale cells region by region to taxonomy/overlays/displacement/region_population_2026.csv.

    Rows name a geoBoundaries ADM1 region (shapeName) and its 2026 population; an optional row
    with admin1_name '*' gives the 2026 national total, which regions without a row are scaled to
    make up. Countries without rows are returned unchanged (D-043)."""
    import csv
    from .paths import ROOT
    d = ROOT / "taxonomy" / "overlays" / "displacement"
    files = [d / "region_population_2026.csv"] + sorted(d.glob("region_population_2026_*.csv"))
    rows = [r for f in files if f.exists() for r in csv.DictReader(f.open(encoding="utf-8-sig"))
            if r.get("iso3", "").upper() == iso3.upper()]
    rows = [r for r in rows if (r.get("population_2026") or "").replace(".", "", 1).isdigit()]
    if not rows:
        return c
    if all((r.get("admin1_name") or "").strip() == "*" for r in rows):      # national total only
        tot = float(c.pop.astype(np.float64).sum())
        want = float(rows[0]["population_2026"])
        return Cells(c.idx, (c.pop.astype(np.float64) * (want / tot if tot > 0 else 1.0)).astype(np.float32), c.shape, c.transform)
    import geopandas as gpd
    from .paths import RAW
    gf = RAW / "displacement" / f"geoBoundaries-{iso3.upper()}-ADM1.geojson"
    if not gf.exists():
        return c
    g = gpd.read_file(gf).to_crs(4326).reset_index(drop=True)
    lab = rasterize_labels(c, g.geometry, np.arange(1, len(g) + 1, dtype=np.uint32))
    lab, _ = fill_unlabelled(c, lab, max_km=50.0)
    pop = c.pop.astype(np.float64)
    have = np.bincount(lab, weights=pop, minlength=len(g) + 1)
    want = have.copy()
    name_to_i = {n: i + 1 for i, n in enumerate(g["shapeName"])}
    total = None
    named = set()
    for r in rows:
        n = (r.get("admin1_name") or "").strip()
        v = float(r["population_2026"])
        if n == "*":
            total = v
        elif n in name_to_i:
            want[name_to_i[n]] = v
            named.add(name_to_i[n])
    if total is not None:
        rest = [i for i in range(1, len(g) + 1) if i not in named]
        rest_have = have[rest].sum()
        rest_want = max(0.0, total - want[sorted(named)].sum()) if named else total
        if rest_have > 0:
            want[rest] = have[rest] * rest_want / rest_have
    factor = np.where(have > 0, want / np.where(have > 0, have, 1), 1.0)
    return Cells(c.idx, (pop * factor[lab]).astype(np.float32), c.shape, c.transform)


def camp_rows(iso3: str) -> list[dict]:
    import csv
    from .paths import ROOT
    d = ROOT / "taxonomy" / "overlays" / "displacement"
    # camps.csv, plus settlements_added.csv: towns the grid misses (Longyearbyen); rows without
    # groups only add or raise cells, the area's mix is kept
    rows = [r for f in [d / "camps.csv", *sorted(d.glob("camps_*.csv")), d / "settlements_added.csv"] if f.exists()
            for r in csv.DictReader(f.open(encoding="utf-8-sig"))]
    out = []
    for r in rows:
        if r.get("iso3", "").upper() != iso3.upper():
            continue
        try:
            r["_lon"], r["_lat"], r["_pop"] = float(r["lon"]), float(r["lat"]), float(r["population"])
            r["_r"] = float(r.get("radius_km") or 2.0)
        except ValueError:
            continue
        if r["_pop"] > 0:
            out.append(r)
    return out


def camp_cells(c: Cells, lon: float, lat: float, rkm: float) -> np.ndarray:
    W, t = c.shape[1], c.transform
    rc, cc = (lat - t.f) / t.e, (lon - t.c) / t.a
    dr = rkm / (110.57 * abs(t.e)); dc = rkm / (111.32 * max(0.05, np.cos(np.radians(lat))) * abs(t.a))
    lo, hi = np.searchsorted(c.idx, [max(0, int(rc - dr)) * W, (int(rc + dr) + 1) * W])
    sub = c.idx[lo:hi]
    m = ((sub // W - rc) / dr) ** 2 + ((sub % W - cc) / dc) ** 2 <= 1.0
    return np.arange(lo, hi)[m]


def adjust_camps(iso3: str, c: Cells) -> Cells:
    """Refugee and displacement camps (taxonomy/overlays/displacement/camps.csv; D-043): where
    the grid holds fewer people within a camp's radius than its count, raise those cells (adding
    cells where the grid has none, e.g. Tindouf) and take the same number from the rest of the
    country, so the national total is kept."""
    rows = camp_rows(iso3)
    if not rows:
        return c
    idx, pop = c.idx, c.pop.astype(np.float64)
    W, t = c.shape[1], c.transform
    new_idx, new_pop = [], []
    in_camp = np.zeros(len(pop), dtype=bool)
    added = 0.0
    for r in rows:
        sel = camp_cells(Cells(idx, pop, c.shape, c.transform), r["_lon"], r["_lat"], r["_r"])
        have = pop[sel].sum()
        d = r["_pop"] - have
        if d <= 0:
            in_camp[sel] = True
            continue
        if len(sel) and have > 0:
            pop[sel] *= r["_pop"] / have
            in_camp[sel] = True
        else:
            # no populated cells: a square of raster cells around the camp point
            rc, cc = int((r["_lat"] - t.f) / t.e), int((r["_lon"] - t.c) / t.a)
            k = max(1, int(np.ceil(np.sqrt(r["_pop"] / 400.0))))     # ~400 people per 100 m cell
            rr, cl = np.meshgrid(np.arange(rc - k // 2, rc - k // 2 + k), np.arange(cc - k // 2, cc - k // 2 + k))
            ok = (rr >= 0) & (rr < c.shape[0]) & (cl >= 0) & (cl < W)
            ii = (rr[ok].astype(np.int64) * W + cl[ok]).ravel()
            ii = ii[~np.isin(ii, idx)]
            if not len(ii):
                continue
            new_idx.append(ii); new_pop.append(np.full(len(ii), r["_pop"] / len(ii)))
        added += d
    if new_idx:
        ni, npp = np.concatenate(new_idx), np.concatenate(new_pop)
        idx = np.concatenate([idx, ni]); pop = np.concatenate([pop, npp]); in_camp = np.concatenate([in_camp, np.ones(len(ni), dtype=bool)])
        o = np.argsort(idx, kind="stable"); idx, pop, in_camp = idx[o], pop[o], in_camp[o]
    rest = ~in_camp
    if added > 0 and pop[rest].sum() > added:
        pop[rest] *= 1 - added / pop[rest].sum()
    return Cells(idx, pop.astype(np.float32), c.shape, c.transform)


def _load_cells(iso3: str, refresh: bool = False) -> Cells:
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
        hits = np.sort(sidx.query(_box(*bbox)))     # burn in input order: later polygons win overlaps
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
