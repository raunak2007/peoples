"""Stage 5: the Tier 4 model (brief section 7, with MILESTONE_0 R7–R9).

For a country with no usable sub-national counts:
1. Every populated grid cell is assigned to the GREG homeland polygon it falls in (nearest
   within 50 km otherwise). A polygon's group mix comes from its 1–3 GREG groups through the
   GREG crosswalk.
2. Cells are classed by (polygon, urban). Urban cells (>= URBAN_PER_CELL people per 100 m cell)
   blend URBAN_MIX of the national composition into the polygon mix.
3. Start weights: class population x mix for groups whose homeland covers the class, and a small
   fraction EPSILON of it for every other target group.
4. Where national shares exist (EPR 2021 via the EPR crosswalk), iterative proportional fitting
   makes each class sum to its grid population and each group to its national total. EPR covers
   politically relevant groups only; the remainder keeps the GREG-only composition.
5. Output: labels per cell (= class) and counts per class, `basis: modelled`, `confidence: low`.
"""
from __future__ import annotations

import logging
from collections import defaultdict
from functools import lru_cache

import geopandas as gpd
import numpy as np
import pandas as pd

from . import cells as C
from .build import AdapterResult
from .paths import RAW, ROOT

log = logging.getLogger("dots")
URBAN_PER_CELL = 25.0      # people per 100 m cell = 2,500 per km²
URBAN_MIX = 0.30
EPSILON = 0.03
IPF_ITER = 200
FALLBACK_GROUP = "unk.unclassifiable"


@lru_cache(maxsize=1)
def greg() -> gpd.GeoDataFrame:
    g = gpd.read_file(RAW / "greg" / "GREG.shp").set_crs(4326, allow_override=True)
    g = g[["G1SHORTNAM", "G2SHORTNAM", "G3SHORTNAM", "geometry"]].reset_index(drop=True)
    g["geometry"] = g.geometry.make_valid()
    return g


@lru_cache(maxsize=1)
def greg_xwalk() -> dict[tuple[str, str], list[tuple[str, float]]]:
    out: dict[tuple[str, str], list[tuple[str, float]]] = defaultdict(list)
    for f in sorted((ROOT / "taxonomy" / "seed").glob("xwalk_greg_*.csv")):
        d = pd.read_csv(f, dtype=str, keep_default_na=False)
        for r in d.itertuples(index=False):
            out[(r.greg_name.strip(), (r.iso3 or "*").strip().upper())].append((r.group_id.strip(), float(r.share)))
    return out


@lru_cache(maxsize=1)
def epr_targets() -> dict[str, dict[str, float]]:
    """iso3 -> {leaf: share of national population} from EPR 2021 sizes."""
    epr = pd.read_csv(RAW / "epr" / "EPR-2021.csv")
    epr = epr[epr["to"] >= 2021].set_index("gwgroupid")["size"]
    out: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    for f in sorted((ROOT / "taxonomy" / "seed").glob("xwalk_epr_*.csv")):
        d = pd.read_csv(f, dtype=str, keep_default_na=False)
        for r in d.itertuples(index=False):
            try:
                size = float(epr.loc[int(r.gwgroupid)])
            except (KeyError, ValueError):
                continue
            out[r.iso3.strip().upper()][r.group_id.strip()] += size * float(r.share)
    return {k: dict(v) for k, v in out.items()}


def polygon_mix(row, iso3: str, xw, unmapped: set) -> dict[str, float]:
    names = [n for n in (row.G1SHORTNAM, row.G2SHORTNAM, row.G3SHORTNAM) if isinstance(n, str) and n.strip()]
    mix: dict[str, float] = defaultdict(float)
    for n in names:
        m = xw.get((n.strip(), iso3)) or xw.get((n.strip(), "*"))
        if not m:
            unmapped.add(n)
            m = [(FALLBACK_GROUP, 1.0)]
        for g, s in m:
            mix[g] += s / len(names)
    return dict(mix)


def ipf(W: np.ndarray, rows: np.ndarray, cols: np.ndarray, iters: int = IPF_ITER) -> np.ndarray:
    X = W.copy()
    for _ in range(iters):
        rs = X.sum(1); X *= np.divide(rows, rs, out=np.zeros_like(rs), where=rs > 0)[:, None]
        cs = X.sum(0); X *= np.divide(cols, cs, out=np.zeros_like(cs), where=cs > 0)[None, :]
    rs = X.sum(1); X *= np.divide(rows, rs, out=np.zeros_like(rs), where=rs > 0)[:, None]
    return X


def model_country(iso3: str, targets: dict[str, float] | None = None) -> AdapterResult:
    iso3 = iso3.upper()
    cells = C.load_cells(iso3)
    G = greg()
    x, y = cells.xy()
    bbox = (x.min() - 0.5, y.min() - 0.5, x.max() + 0.5, y.max() + 0.5)
    poly = G.cx[bbox[0]:bbox[2], bbox[1]:bbox[3]].copy()
    xw = greg_xwalk()
    unmapped: set[str] = set()
    if len(poly):
        poly["label"] = np.arange(1, len(poly) + 1, dtype=np.uint32)
        lab = C.rasterize_labels(cells, poly.geometry.reset_index(drop=True), poly["label"].to_numpy())
        lab, info = C.fill_unlabelled(cells, lab, max_km=50.0)
        mixes = [polygon_mix(r, iso3, xw, unmapped) for r in poly.itertuples(index=False)]
    else:
        lab = np.zeros(len(cells.pop), dtype=np.uint32); info = {}; mixes = []
    # Cells with no polygon at all get the country's polygon-weighted mix (label 0 -> its own class).
    urban = cells.pop >= URBAN_PER_CELL
    cls = lab.astype(np.int64) * 2 + urban.astype(np.int64)
    uniq, inv = np.unique(cls, return_inverse=True)
    P = np.bincount(inv, weights=cells.pop.astype(np.float64))
    poly_of = uniq // 2
    is_urban = (uniq % 2).astype(bool)

    # Group axis: every leaf named by any polygon mix in this country plus every target group.
    pop_by_poly = np.bincount(lab, weights=cells.pop.astype(np.float64), minlength=len(mixes) + 1)
    greg_comp: dict[str, float] = defaultdict(float)
    for i, m in enumerate(mixes, start=1):
        for g, s in m.items():
            greg_comp[g] += pop_by_poly[i] * s
    if not greg_comp:
        greg_comp[FALLBACK_GROUP] = 1.0
    tot = sum(greg_comp.values())
    greg_comp = {g: v / tot for g, v in greg_comp.items()}
    targets = dict(targets if targets is not None else epr_targets().get(iso3, {}))
    groups = sorted(set(greg_comp) | set(targets))
    gi = {g: i for i, g in enumerate(groups)}
    nat = np.array([greg_comp.get(g, 0.0) for g in groups])

    M = np.zeros((len(uniq), len(groups)))
    for k, p in enumerate(poly_of):
        m = mixes[p - 1] if p > 0 else greg_comp
        for g, s in m.items():
            M[k, gi[g]] += s
    # National reference composition for urban blending: targets where known, else GREG.
    if targets:
        tsum = sum(targets.values())
        ref = np.array([targets.get(g, 0.0) for g in groups])
        if tsum < 1:
            other = np.array([0.0 if g in targets else greg_comp.get(g, 0.0) for g in groups])
            if other.sum() > 0:
                ref = ref + (1 - tsum) * other / other.sum()
        ref = ref / ref.sum()
    else:
        ref = nat
    M[is_urban] = (1 - URBAN_MIX) * M[is_urban] + URBAN_MIX * ref
    W = P[:, None] * (M + EPSILON * (M == 0) * (ref > 0)[None, :])
    N = P.sum()
    if targets:
        cols = ref * N
        X = ipf(W, P, cols)
        fit = float(np.abs(X.sum(0) - cols).sum() / N)
    else:
        X = W * (P / W.sum(1).clip(min=1e-12))[:, None]
        fit = None
    rows = []
    for k in range(len(uniq)):
        for j in np.flatnonzero(X[k] > 1e-6):
            rows.append((f"c{uniq[k]}", groups[j], float(X[k, j])))
    counts = pd.DataFrame(rows, columns=["unit_id", "group_id", "count"])
    counts["basis"] = "modelled"; counts["confidence"] = "low"; counts["source_id"] = "tier4_model"; counts["year"] = 2025
    label_units = pd.DataFrame({"label": np.arange(1, len(uniq) + 1, dtype=np.uint32), "unit_id": [f"c{u}" for u in uniq],
                                "name": [f"class {u}" for u in uniq], "admin_level": -1, "source_pop": P})
    labels = (inv + 1).astype(np.uint32)
    meta = {"model": "tier4", "greg_polygons": int(len(poly)), "classes": int(len(uniq)), "targets": len(targets),
            "target_coverage": round(float(sum(targets.values())), 3) if targets else 0.0, "ipf_error": fit,
            "unmapped_greg": sorted(unmapped), **{k: v for k, v in info.items() if "pop" in k}}
    if unmapped:
        log.warning("%s: unmapped GREG names %s", iso3, sorted(unmapped)[:10])
    return AdapterResult(counts=counts, labels=labels, label_units=label_units, meta=meta)
