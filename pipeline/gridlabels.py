"""Fine census grids (100 m) as counting units without polygons (city detail, Dec 2026).

Census grids such as the German Zensus 2022 100 m grid or the Swiss STATPOP hectares have millions
of cells; turning them into polygons and rasterising them is slow and memory hungry. Instead each
WorldPop cell is labelled with the census cell its centre falls in. Adapters use the result as
`fine_labels` / `fine_counts` of `pipeline.build.AdapterResult`: the country is counted, rescaled and
overlaid on 1 km units as before, and only the dots are placed inside each km by the fine table
(`pipeline.build.refine_fine`). Fine cells are not used as units of their own because overlays add
whole dots of 100 people per unit, which units of 20-100 people cannot absorb.

Model ("B" in docs/reports/city_detail/audit.md): an adapter supplies counts per 1 km cell and
category (`n_km`, its trusted counts) and the fine table's values per 100 m cell and category
(`F`, used only for placement). Census cells with at least `small` people are units of their own;
the other cells of a km form one "rest of km" unit. Each km's count of a category is split over the
km's units in proportion to that category in the fine table, or to the units' total population
where the fine table has none of it in that km. So the km counts, and with them the national totals,
are kept exactly; the fine table's noise (cell-key perturbation, rounding of small values) only moves
people inside a km.

Every counted unit must own at least one WorldPop cell (pipeline.build.sample draws dots on a unit's
cells): a fine cell without WorldPop cells is folded into the rest of its km; a km rest without cells
is folded into the km's largest fine cell; a km without any cell gives its counts to the unit of the
nearest labelled WorldPop cell. WorldPop cells outside every census km take the label of the nearest
labelled cell within 5 km (as polygon units do, pipeline.cells.fill_unlabelled).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import cells as C


def _key(x, y, res: int) -> np.ndarray:
    return (np.asarray(x, dtype=np.int64) // res) * 100_000_000 + np.asarray(y, dtype=np.int64) // res


def grid_units(cells: C.Cells, crs, fine_x, fine_y, F: np.ndarray, T: np.ndarray,
               km_x, km_y, n_km: np.ndarray, small: float, fine_res: int = 100, km_res: int = 1000):
    """Label WorldPop cells with fine census cells and split km counts over them.

    fine_x, fine_y: south-west corners of the fine cells (projected metres, CRS `crs`); F: fine values
    (cells x categories); T: fine cells' total population. km_x, km_y: south-west corners of the km
    cells; n_km: their counts (km x categories). Returns (lab, units, U_n, moved, info): lab is the label of
    every WorldPop cell; units has one row per counted unit (label, ki = km row, fine = fine-cell row
    or -1 for a km rest); U_n is the units' counts by category; moved maps the rows of km cells that
    own no WorldPop cell to the km row whose unit took their counts."""
    from pyproj import Transformer
    nc = F.shape[1]
    K = len(km_x)
    kkey = pd.Index(_key(km_x, km_y, km_res))
    ki_f = kkey.get_indexer(_key(fine_x, fine_y, km_res))
    info = {"fine_pop_outside_km_table": float(T[ki_f < 0].sum())}
    big = (T >= small) & (ki_f >= 0)
    bi = np.flatnonzero(big)                     # fine-cell rows that are units of their own
    nb = len(bi)
    hkey = _key(np.asarray(fine_x)[bi], np.asarray(fine_y)[bi], fine_res)
    order = np.argsort(hkey)
    hkey_s = hkey[order]
    lon, lat = cells.xy()
    X, Y = Transformer.from_crs(4326, crs, always_xy=True).transform(lon, lat)
    del lon, lat
    hk = _key(X, Y, fine_res)
    pos = np.clip(np.searchsorted(hkey_s, hk), 0, max(nb - 1, 0))
    hit = hkey_s[pos] == hk if nb else np.zeros(len(hk), bool)
    ki = kkey.get_indexer(_key(X, Y, km_res))
    del X, Y, hk
    lab = np.where(hit, 1 + order[pos], np.where(ki >= 0, 1 + nb + ki, 0)).astype(np.uint32)
    del pos, hit, ki
    lab, finfo = C.fill_unlabelled(cells, lab)
    info.update(finfo)
    owned = np.bincount(lab, minlength=1 + nb + K)[1:] > 0
    own_b, own_k = owned[:nb], owned[nb:]
    F_b = F[bi].astype(np.float64)
    T_b = T[bi].astype(np.float64)
    ki_b = ki_f[bi]
    rest = (~big) & (ki_f >= 0)
    F_k = np.zeros((K, nc))
    for j in range(nc):
        F_k[:, j] = np.bincount(ki_f[rest], weights=F[rest, j], minlength=K)
    T_k = np.bincount(ki_f[rest], weights=T[rest], minlength=K).astype(np.float64)
    # fine cells without WorldPop cells fold into the rest of their km
    lost = ~own_b
    for j in range(nc):
        F_k[:, j] += np.bincount(ki_b[lost], weights=F_b[lost, j], minlength=K)
    T_k += np.bincount(ki_b[lost], weights=T_b[lost], minlength=K)
    info["fine_cells_without_worldpop"] = int(lost.sum())
    # a km rest without WorldPop cells folds into the km's largest owned fine cell
    has_big = np.bincount(ki_b[own_b], minlength=K) > 0
    fold_k = (~own_k) & has_big
    if fold_k.any():
        ob = np.flatnonzero(own_b)
        biggest = pd.Series(T_b[ob], index=ob).groupby(ki_b[ob]).idxmax()
        tgt = biggest.reindex(np.flatnonzero(fold_k)).to_numpy().astype(np.int64)
        np.add.at(F_b, tgt, F_k[fold_k])
        np.add.at(T_b, tgt, T_k[fold_k])
        F_k[fold_k] = 0
        T_k[fold_k] = 0
    info["km_rest_folded_into_fine_cell"] = int(fold_k.sum())
    orphan = np.flatnonzero((~own_k) & ~has_big & (n_km.sum(axis=1) > 0))
    # split each km's counts over its units
    U_ki = np.concatenate([ki_b[own_b], np.flatnonzero(own_k)])
    U_lab = np.concatenate([1 + np.flatnonzero(own_b), 1 + nb + np.flatnonzero(own_k)]).astype(np.uint32)
    U_fine = np.concatenate([bi[own_b], np.full(int(own_k.sum()), -1)])
    U_F = np.vstack([F_b[own_b], F_k[own_k]])
    U_T = np.concatenate([T_b[own_b], T_k[own_k]])
    del F_b, F_k
    U_n = np.zeros_like(U_F)
    Tsum = np.bincount(U_ki, weights=U_T, minlength=K)
    Usz = np.bincount(U_ki, minlength=K)
    fb_pop = 0.0
    for j in range(nc):
        S = np.bincount(U_ki, weights=U_F[:, j], minlength=K)[U_ki]
        by_f = S > 0
        ts = Tsum[U_ki]
        w = np.where(by_f, U_F[:, j] / np.where(by_f, S, 1),
                     np.where(ts > 0, U_T / np.where(ts > 0, ts, 1), 1.0 / np.maximum(Usz[U_ki], 1)))
        U_n[:, j] = n_km[U_ki, j] * w
        fb_pop += float(U_n[~by_f, j].sum())
    info["pop_placed_by_total_fallback"] = fb_pop
    if len(orphan):
        x = np.asarray(km_x, dtype=np.float64)[orphan] + km_res / 2
        y = np.asarray(km_y, dtype=np.float64)[orphan] + km_res / 2
        olon, olat = Transformer.from_crs(crs, 4326, always_xy=True).transform(x, y)
        tl = C.nearest_label(cells, lab, np.asarray(olon), np.asarray(olat))
        row_of = pd.Series(np.arange(len(U_lab)), index=U_lab)
        rows = row_of.reindex(tl).to_numpy()
        np.add.at(U_n, rows, n_km[orphan])
        moved = dict(zip(orphan.tolist(), U_ki[rows].tolist()))
    else:
        moved = {}
    info["km_without_worldpop_moved"] = int(len(orphan))
    units = pd.DataFrame({"label": U_lab, "ki": U_ki, "fine": U_fine})
    return lab, units, U_n, moved, info


def coarse_labels(lab: np.ndarray, units: pd.DataFrame) -> np.ndarray:
    """The km label (1 + km row) of every cell labelled by grid_units (0 stays 0)."""
    m = np.zeros(int(units.label.max()) + 1, dtype=np.uint32)
    m[units.label.to_numpy()] = units.ki.to_numpy() + 1
    return m[lab]


def round_small(m: pd.DataFrame, key: str, below: float = 1.0) -> pd.DataFrame:
    """Rows of `m` (unit, `key`, group_id, count) under `below` people become 0 or 1 by systematic
    rounding inside each (key, group) in a fixed pseudo-random order: group totals are kept to within
    one person and every unit keeps its expected count, while the table shrinks several times."""
    small = m["count"].to_numpy() < below
    s = m[small].copy()
    s["_o"] = pd.util.hash_pandas_object(s[["unit", "group_id"]], index=False).to_numpy()
    s = s.sort_values([key, "group_id", "_o"])
    cum = s.groupby([key, "group_id"], sort=False, observed=True)["count"].cumsum().to_numpy()
    u = (pd.util.hash_pandas_object(s[[key, "group_id"]], index=False).to_numpy() % 1_000_003) / 1_000_003.0
    s["count"] = np.floor(cum + u) - np.floor(cum - s["count"].to_numpy() + u)
    return pd.concat([m[~small], s[s["count"] > 0].drop(columns="_o")], ignore_index=True)


def expand(U_n: np.ndarray, cats: list[str], xw: pd.DataFrame, block: np.ndarray, key: np.ndarray,
           below: float = 1.0, mix_of=None, as_str: bool = True) -> pd.DataFrame:
    """Unit x category counts -> (unit row, group_id, count) through a crosswalk (source_code,
    group_id, share), block by block (memory); rows under `below` rounded per (key, group).
    `mix_of`, if given, maps a unit row to a crosswalk prefix: source_code is then
    f"{prefix}{category}" (a local mix per area, e.g. a canton). as_str=False keeps group_id
    categorical."""
    xw = xw[["source_code", "group_id", "share"]].copy()
    xw["group_id"] = xw.group_id.astype("category")
    codes = pd.unique(xw.source_code)
    known = set(codes)
    xw["source_code"] = pd.Categorical(xw.source_code, categories=codes)
    out = []
    for b in pd.unique(block):
        r = np.flatnonzero(block == b)
        sub = U_n[r]
        ii, jj = np.nonzero(sub > 0)
        sc = np.asarray(cats, dtype=object)[jj]
        if mix_of is not None:
            sc = np.asarray(mix_of, dtype=object)[r[ii]] + sc
        missing = set(pd.unique(sc)) - known
        if missing:
            raise ValueError(f"crosswalk lacks {sorted(missing)[:10]}")
        long = pd.DataFrame({"unit": r[ii], "key": key[r[ii]], "n": sub[ii, jj],
                             "source_code": pd.Categorical(sc, categories=codes)})
        m = long.merge(xw, on="source_code")
        if len(m) == 0:
            continue
        m["count"] = m.n * m.share
        m = m.groupby(["unit", "key", "group_id"], as_index=False, observed=True)["count"].sum()
        out.append(round_small(m, "key", below).drop(columns="key"))
    c = pd.concat(out, ignore_index=True)
    if as_str:                     # counts for harmonise; placement weights stay categorical (memory)
        c["group_id"] = c.group_id.astype(str)
    else:
        c["group_id"] = pd.Categorical(c.group_id, categories=xw.group_id.cat.categories)
    return c
