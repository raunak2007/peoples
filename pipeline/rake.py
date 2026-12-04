"""Census shares by small unit, national totals from a newer source (city detail, Dec 2026).

Several Tier 4 countries have an older census with ethnic counts by district (Peru 2017, Ecuador
2010) and a newer one with national shares only (`sources/<ISO3>/national_targets.csv`). Their
adapters keep the old census's pattern between and inside units and fit it to the new national
shares:

    X[u, c] = rake(seed = old census shares of unit u, rows = grid population of u, cols = target)

The rows are the 2025 grid population inside each unit (what `pipeline.build.rescale` will scale
each unit to), so the national totals after rescaling equal the targets. Zero cells stay zero.

`migrant_counts` gives a destination's UN DESA 2024 migrant stock as taxonomy leaves (each origin's
own ethnic mix), for adapter countries: the second-generation overlay only tops up the post-census
origins (Venezuela, Ukraine, Hong Kong) for countries with an adapter.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import cells as C


def grid_pop(iso3: str, units, id_col: str = "unit_id", urban: bool = False):
    """2025 grid population whose cell centre falls in each unit (cells just outside every unit
    take the nearest unit within 5 km, as the build does). Indexed by unit id. With `urban`, a
    DataFrame (pop, urban): urban = people in cells the overlays count as urban."""
    cells = C.load_cells(iso3)
    u = units.reset_index(drop=True)
    labels = np.arange(1, len(u) + 1, dtype=np.uint32)
    lab = C.rasterize_labels(cells, u.geometry, labels)
    lab, _ = C.fill_unlabelled(cells, lab)
    w = cells.pop.astype(np.float64)
    pop = np.bincount(lab, weights=w, minlength=len(u) + 1)[1:]
    idx = u[id_col].astype(str).to_numpy()
    if not urban:
        return pd.Series(pop, index=idx)
    from .overlay import URBAN_CELL
    urb = np.bincount(lab, weights=np.where(cells.pop >= URBAN_CELL, w, 0.0), minlength=len(u) + 1)[1:]
    return pd.DataFrame({"pop": pop, "urban": urb}, index=idx)


def post_census_stock(iso3: str) -> float:
    """People the second-generation overlay will add to an adapter country for the post-census
    origins (Venezuela, Ukraine, Hong Kong: UN DESA 2024 stock), before its 60% cap."""
    from .migrants import stock
    from .overlay import PEOPLE_PER_DOT_MIN, POST_CENSUS_ORIGINS, POST_CENSUS_SKIP
    if iso3.upper() in POST_CENSUS_SKIP:
        return 0.0
    st = stock().get(iso3.upper()) or {}
    return float(sum(n for o, n in st.items() if o in POST_CENSUS_ORIGINS and n >= PEOPLE_PER_DOT_MIN))


def rake_to_final(seed: pd.DataFrame, rows: pd.Series, target: pd.Series, urban: pd.Series, post: float) -> pd.DataFrame:
    """Rake so that the national totals come out at `target` (shares of the whole population) after
    the second-generation overlay has taken `post` people (spread like urban population) from the
    units' groups in proportion. Two passes: rake to target, estimate what the overlay takes from
    each category, rake again to target plus that."""
    N = float(rows.sum())
    t = target / target.sum()
    X = rake(seed, rows, t * N)
    if post <= 0 or urban.sum() <= 0:
        return X
    take_u = (urban.reindex(X.index, fill_value=0.0) / urban.sum() * post).to_numpy()
    for _ in range(3):
        rs = X.sum(1).to_numpy()
        frac = np.divide(take_u, rs, out=np.zeros_like(rs), where=rs > 0).clip(max=0.6)
        R = (X.to_numpy() * frac[:, None]).sum(0)
        want = t.reindex(X.columns).to_numpy() * (N - post) + R
        X = rake(seed, rows, pd.Series(want, index=X.columns))
    return X


def rake(seed: pd.DataFrame, rows: pd.Series, cols: pd.Series, iters: int = 500, tol: float = 1e-9) -> pd.DataFrame:
    """Iterative proportional fitting of a unit x category table.

    seed: units x categories (non-negative). rows: target total per unit (index = seed.index).
    cols: target total per category (scaled to rows.sum()). Units whose seed row is all zero keep
    zeros; categories absent from cols are dropped."""
    S = seed.reindex(columns=cols.index, fill_value=0.0).astype(float)
    r = rows.reindex(S.index).fillna(0.0).to_numpy(dtype=float)
    X = S.to_numpy().copy()
    ok = X.sum(1) > 0
    r = np.where(ok, r, 0.0)
    cv = cols.to_numpy(dtype=float)
    cv = cv / cv.sum() * r.sum()
    for _ in range(iters):
        cs = X.sum(0)
        X *= np.divide(cv, cs, out=np.zeros_like(cs), where=cs > 0)[None, :]
        rs = X.sum(1)
        X *= np.divide(r, rs, out=np.zeros_like(rs), where=rs > 0)[:, None]
        if np.abs(X.sum(0) - cv).sum() < tol * r.sum():
            break
    return pd.DataFrame(X, index=S.index, columns=S.columns)


def migrant_counts(iso3: str, exclude: set[str] = frozenset(), min_people: float = 100.0) -> dict[str, float]:
    """UN DESA 2024 migrant stock of a destination as {leaf: people}, origins in `exclude` left out.

    Leaves that the second-generation overlay will top up for the post-census origins (Venezuelan,
    Ukrainian, Hong Kong groups) are left out and their people given to the other leaves: the
    overlay places its additions where those leaves already live, so a few thousand people placed
    here would pull 1.6 M Venezuelans in Peru into the same districts."""
    from .migrants import stock
    from .origin import origin_mix
    from .overlay import PEOPLE_PER_DOT_MIN, POST_CENSUS_ORIGINS
    st = stock().get(iso3.upper()) or {}
    out: dict[str, float] = {}
    for o, n in st.items():
        if o in exclude or n < min_people:
            continue
        for g, s in (origin_mix(o, destination=iso3) or {}).items():
            out[g] = out.get(g, 0.0) + n * s
    post: dict[str, float] = {}
    for o, n in st.items():
        if o in POST_CENSUS_ORIGINS and n >= PEOPLE_PER_DOT_MIN:
            for g, s in (origin_mix(o, destination=iso3) or {}).items():
                post[g] = post.get(g, 0.0) + n * s
    total = sum(out.values())
    out = {g: v for g, v in out.items() if not (g in post and v < 3 * post[g])}
    k = total / sum(out.values()) if out else 0.0
    return {g: v * k for g, v in out.items()}


def rake_margins(X: pd.DataFrame, rows: pd.Series, cols: pd.Series, margins: list, iters: int = 300) -> pd.DataFrame:
    """Refit X to its unit totals (rows), category totals (cols) and extra regional margins.

    margins: [(units, categories, total)]: the sum of X over those units and categories must equal
    total (e.g. 'the Lima department holds 13.7% of the indigenous'). IPF over all constraints."""
    A = X.reindex(columns=cols.index, fill_value=0.0).to_numpy(dtype=float).copy()
    r = rows.reindex(X.index).fillna(0.0).to_numpy(dtype=float)
    cv = cols.to_numpy(dtype=float)
    cv = cv / cv.sum() * r.sum()
    ci = {c: i for i, c in enumerate(cols.index)}
    ms = [(X.index.isin(list(u)), np.array([ci[c] for c in cs]), float(t)) for u, cs, t in margins]
    for _ in range(iters):
        for um, cj, t in ms:
            sub = A[np.ix_(um, cj)]
            s = sub.sum()
            if s > 0:
                A[np.ix_(um, cj)] = sub * (t / s)
        cs = A.sum(0)
        A *= np.divide(cv, cs, out=np.zeros_like(cs), where=cs > 0)[None, :]
        rs = A.sum(1)
        A *= np.divide(r, rs, out=np.zeros_like(rs), where=rs > 0)[:, None]
    return pd.DataFrame(A, index=X.index, columns=cols.index)


def place_chunks(weights: pd.Series, amounts: dict[str, float], quantum: float = 50.0, seed: int = 0) -> pd.DataFrame:
    """Spread {leaf: people} over units in proportion to `weights` without a row per (unit, leaf):
    each leaf is cut into chunks of about `quantum` people placed on units drawn with probability
    weight / sum (deterministic). Returns unit_id, group_id, count."""
    w = weights[weights > 0]
    p = (w / w.sum()).to_numpy()
    rng = np.random.default_rng(seed)
    out = []
    for g in sorted(amounts):
        n = float(amounts[g])
        if n <= 0:
            continue
        k = max(1, int(np.ceil(n / quantum)))
        idx = rng.choice(len(w), size=k, p=p)
        u, cnt = np.unique(idx, return_counts=True)
        out.append(pd.DataFrame({"unit_id": w.index.to_numpy()[u], "group_id": g, "count": cnt * (n / k)}))
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame(columns=["unit_id", "group_id", "count"])
