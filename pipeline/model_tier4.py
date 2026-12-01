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
from .paths import RAW, ROOT, SOURCES

log = logging.getLogger("dots")
URBAN_PER_CELL = 25.0      # people per 100 m cell = 2,500 per km²
URBAN_MIX = 0.30
EPSILON = 0.03
IPF_ITER = 200
FALLBACK_GROUP = "unk.unspecified"   # leaf; GREG names with no crosswalk row anywhere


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


FOREIGN_UNSPECIFIED = "unk.foreign_unspecified"
MAX_MIGRANT_SHARE = 0.95


def add_migrants(iso3: str, targets: dict[str, float], grid_pop: float, greg_comp: dict[str, float]) -> tuple[dict[str, float], set[str]]:
    """Add immigrants (UN DESA 2024 stock by origin, each origin's own ethnic mix) to the targets.

    A census share for "foreign, origin not stated" is replaced by the migrants' composition;
    otherwise migrants are added and the native targets scaled down by the migrant share.
    """
    from .migrants import migrant_groups
    total, comp = migrant_groups(iso3)
    if total <= 0 or grid_pop <= 0:
        return targets, set()
    csum = sum(comp.values())
    comp = {g: v / csum for g, v in comp.items()}
    out = dict(targets)
    if FOREIGN_UNSPECIFIED not in out and (SOURCES / iso3.upper() / "national_targets.csv").exists():
        # Census shares already count everyone living there, immigrants included (New Caledonia's
        # Europeans, Réunion's metropolitan French …): adding UN migrant stock would count them twice.
        return out, set()
    if FOREIGN_UNSPECIFIED in out:
        f = out.pop(FOREIGN_UNSPECIFIED)
        for g, s in comp.items():
            out[g] = out.get(g, 0.0) + f * s
    else:
        m = min(MAX_MIGRANT_SHARE, total / grid_pop)
        if not out:
            # No national shares: natives keep the homeland-map composition.
            out = {g: (1 - m) * s for g, s in greg_comp.items()}
        else:
            out = {g: (1 - m) * s for g, s in out.items()}
        for g, s in comp.items():
            out[g] = out.get(g, 0.0) + m * s
    migrant_only = {g for g in comp if g not in greg_comp}
    return out, migrant_only


def national_targets(iso3: str) -> dict[str, float]:
    """National shares: sources/<ISO3>/national_targets.csv (census totals) if present, else EPR 2021.

    CSV columns: group_id, share (fractions of the national population; may sum to < 1, the rest
    keeps the homeland-map composition), source, year.
    """
    f = ROOT / "sources" / iso3.upper() / "national_targets.csv"
    if f.exists():
        d = pd.read_csv(f, dtype={"group_id": str})
        return d.groupby("group_id")["share"].sum().to_dict()
    return epr_targets().get(iso3.upper(), {})


@lru_cache(maxsize=None)
def _by_name() -> dict[str, list]:
    out: dict[str, list] = defaultdict(list)
    for (name, iso), m in greg_xwalk().items():
        out[name].append(m)
    return out


def _any_country(xw, name: str):
    """A GREG name mapped only for other countries: use its most common mapping."""
    ms = _by_name().get(name)
    if not ms:
        return None
    from collections import Counter
    key = Counter(tuple(sorted(m)) for m in ms).most_common(1)[0][0]
    return list(key)


def polygon_mix(row, iso3: str, xw, unmapped: set) -> dict[str, float]:
    names = [n for n in (row.G1SHORTNAM, row.G2SHORTNAM, row.G3SHORTNAM) if isinstance(n, str) and n.strip()]
    mix: dict[str, float] = defaultdict(float)
    for n in names:
        m = xw.get((n.strip(), iso3)) or xw.get((n.strip(), "*")) or _any_country(xw, n.strip())
        if not m:
            unmapped.add(n)
            m = [(FALLBACK_GROUP, 1.0)]
        for g, s in m:
            mix[g] += s / len(names)
    return dict(mix)


@lru_cache(maxsize=1)
def _parents() -> dict[str, str | None]:
    from .taxonomy import load_groups
    raw, _ = load_groups()
    return {n["id"]: n["parent"] for n in raw}


def _ancestor(par: dict, g: str, depth: int) -> str | None:
    x = g
    for _ in range(depth):
        x = par.get(x)
        if x is None:
            return None
    return x if x and "." in x else None   # never climb to an L1


def ipf(W: np.ndarray, rows: np.ndarray, cols: np.ndarray, iters: int = IPF_ITER) -> np.ndarray:
    X = W.copy()
    for _ in range(iters):
        rs = X.sum(1); X *= np.divide(rows, rs, out=np.zeros_like(rs), where=rs > 0)[:, None]
        cs = X.sum(0); X *= np.divide(cols, cs, out=np.zeros_like(cs), where=cs > 0)[None, :]
    rs = X.sum(1); X *= np.divide(rows, rs, out=np.zeros_like(rs), where=rs > 0)[:, None]
    return X


def model_regions(iso3: str, units: gpd.GeoDataFrame, counts: pd.DataFrame, max_km: float = 50.0, block_rows: int | None = None) -> AdapterResult:
    """Census region totals placed inside each region by homelands (D-020). See regions_lean.

    `block_rows` was a memory setting of the old implementation; the lean one works in strips of its own."""
    from .regions_lean import model_regions as lean
    return lean(iso3, units, counts, max_km=max_km)


def model_regions_reference(iso3: str, units: gpd.GeoDataFrame, counts: pd.DataFrame, max_km: float = 50.0) -> AdapterResult:
    """Census counts for large regions, placed within each region by GREG homelands.

    For Tier 2 sources whose units are provinces or regions. Each region's group totals are kept
    exactly (after scaling to the grid); inside a region, cells are classed by (GREG polygon,
    urban) and IPF distributes the region's totals over those classes, using homeland membership
    as start weights. Counts keep the source's basis and confidence; the placement inside each
    region is modelled (recorded in meta).
    """
    iso3 = iso3.upper()
    cells = C.load_cells(iso3)
    u = units.reset_index(drop=True).copy()
    u["unit_id"] = u["unit_id"].astype(str)
    u["label"] = np.arange(1, len(u) + 1, dtype=np.uint32)
    ulab = C.rasterize_labels(cells, u.geometry, u["label"].to_numpy())
    ulab, uinfo = C.fill_unlabelled(cells, ulab, max_km=max_km)
    G = greg()
    x, y = cells.xy()
    poly = G.cx[x.min() - 0.5:x.max() + 0.5, y.min() - 0.5:y.max() + 0.5].copy()
    xw = greg_xwalk()
    unmapped: set[str] = set()
    poly["label"] = np.arange(1, len(poly) + 1, dtype=np.uint32)
    plab = C.rasterize_labels(cells, poly.geometry.reset_index(drop=True), poly["label"].to_numpy()) if len(poly) else np.zeros(len(cells.pop), np.uint32)
    plab, _ = C.fill_unlabelled(cells, plab, max_km=50.0)
    used = np.bincount(plab, minlength=len(poly) + 1)[1:] > 0
    mixes = [polygon_mix(r, iso3, xw, unmapped) if u else {} for r, u in zip(poly.itertuples(index=False), used)]
    urban = cells.pop >= URBAN_PER_CELL
    key = (ulab.astype(np.int64) * (len(poly) + 1) + plab.astype(np.int64)) * 2 + urban
    uniq, inv = np.unique(key, return_inverse=True)
    P = np.bincount(inv, weights=cells.pop.astype(np.float64))
    k_unit = uniq // 2 // (len(poly) + 1)
    k_poly = (uniq // 2) % (len(poly) + 1)
    k_urban = (uniq % 2).astype(bool)
    lab2uid = dict(zip(u["label"], u["unit_id"]))
    c = counts.copy(); c["unit_id"] = c["unit_id"].astype(str)
    meta_cols = c.groupby(["unit_id", "group_id"]).agg(basis=("basis", "first"), confidence=("confidence", "first"),
                                                      source_id=("source_id", "first"), year=("year", "first"))
    tgt = c.groupby(["unit_id", "group_id"])["count"].sum()
    rows = []
    fit_err = 0.0
    for ul in np.unique(k_unit):
        ks = np.flatnonzero(k_unit == ul)
        uid = lab2uid.get(int(ul))
        if uid is None or uid not in tgt.index.get_level_values(0):
            continue  # cells outside every region, or a region with no counts: dropped and reported
        t = tgt.loc[uid]
        groups = list(t.index); gi = {g: i for i, g in enumerate(groups)}
        Pu = P[ks]
        cols = t.to_numpy() / t.sum() * Pu.sum()
        ref = cols / cols.sum()
        M = np.zeros((len(ks), len(groups)))
        for r, k in enumerate(ks):
            p = k_poly[k]
            if p > 0:
                for g, s in mixes[p - 1].items():
                    if g in gi:
                        M[r, gi[g]] += s
        M[k_urban[ks]] = (1 - URBAN_MIX) * M[k_urban[ks]] + URBAN_MIX * ref
        W = Pu[:, None] * (M + EPSILON * ref[None, :])
        X = ipf(W, Pu, cols)
        fit_err += float(np.abs(X.sum(0) - cols).sum())
        for r, k in enumerate(ks):
            for j in np.flatnonzero(X[r] > 1e-6):
                rows.append((f"k{uniq[k]}", groups[j], float(X[r, j]), uid))
    out = pd.DataFrame(rows, columns=["unit_id", "group_id", "count", "region"])
    m = meta_cols.reset_index().rename(columns={"unit_id": "region"})
    out = out.merge(m, on=["region", "group_id"], how="left").drop(columns="region")
    present = sorted(set(out.unit_id))
    idx = {s: i + 1 for i, s in enumerate(present)}
    kid = np.array([f"k{v}" for v in uniq])
    labels = np.array([idx.get(s, 0) for s in kid], dtype=np.uint32)[inv]
    label_units = pd.DataFrame({"label": np.arange(1, len(present) + 1, dtype=np.uint32), "unit_id": present,
                                "name": present, "admin_level": -1,
                                "source_pop": pd.Series(P, index=kid).reindex(present).to_numpy()})
    meta = {"model": "regions+greg", "regions": int(len(u)), "classes": int(len(present)),
            "ipf_error_share": round(fit_err / max(P.sum(), 1), 5), "unmapped_greg": sorted(unmapped),
            "pop_without_region_counts": float(P[np.array([idx.get(s, 0) == 0 for s in kid], dtype=bool)].sum()),
            **{k: v for k, v in uinfo.items() if "pop" in k}}
    return AdapterResult(counts=out, labels=labels, label_units=label_units, meta=meta)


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
        used = np.bincount(lab, minlength=len(poly) + 1)[1:] > 0
        mixes = [polygon_mix(r, iso3, xw, unmapped) if u else {} for r, u in zip(poly.itertuples(index=False), used)]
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
    if targets is None:
        targets = national_targets(iso3)
    targets = dict(targets)
    targets, migrant_only = add_migrants(iso3, targets, float(cells.pop.sum()), greg_comp)
    groups = sorted(set(greg_comp) | set(targets))
    gi = {g: i for i, g in enumerate(groups)}
    nat = np.array([greg_comp.get(g, 0.0) for g in groups])

    M = np.zeros((len(uniq), len(groups)))
    for k, p in enumerate(poly_of):
        m = mixes[p - 1] if p > 0 else greg_comp
        for g, s in m.items():
            M[k, gi[g]] += s
    # Immigrant groups with no homeland here live mostly in towns (D-034).
    for g in migrant_only:
        if g in gi:
            M[:, gi[g]] = np.where(is_urban, 1.0, 0.2)
    # Target groups the homeland map never names (e.g. a census group GREG folds into a
    # neighbour) borrow the homeland of their closest relatives: siblings under the same parent,
    # else groups in the same L2 cluster. Only if none is present do they spread evenly.
    if targets:
        par = _parents()
        for g in targets:
            j = gi[g]
            if M[:, j].sum() > 0:
                continue
            for depth in (1, 2):
                anc = _ancestor(par, g, depth)
                rel = [gi[h] for h in groups if h != g and M[:, gi[h]].sum() > 0 and _ancestor(par, h, depth) == anc]
                if anc and rel:
                    pres = (M[:, rel] > 0).any(axis=1).astype(float)
                    M[:, j] = pres / max(1, len(groups))  # small positive weight where relatives live
                    break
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
