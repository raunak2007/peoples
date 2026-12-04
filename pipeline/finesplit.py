"""Keep a country's counts, distribute them inside each coarse unit by a finer table
(docs/reports/city_detail/audit.md, section 2.1 "B").

A country's adapter counts people by (coarse unit, category): municipality x citizenship, kommune x
country background. A second, finer table counts fewer categories in smaller units: census
sections x {Italian, EU, non-EU, ten named citizenships}, bydeler x world region. `disaggregate`
moves each coarse count onto the fine units of its coarse unit, in proportion to the fine table's
matching category:

    count[s, c] = C[u, c] * F[s, k(c)] / sum_{s' in u} F[s', k(c)]

so coarse unit totals and national totals are kept exactly. `k(c)` is a chain of fine categories
tried in order ("CIT_MAR|ST19"): the first one with people in the coarse unit is used, and the
fine units' total population (`total_cat`) is the last resort. Units without fine data pass through.

The fine units then replace the coarse polygons (`replace_units`), with the coarse unit (or its
existing rescale group) as `rescale_group`, so `build.rescale` matches the grid per coarse unit and
keeps the fine split (DECISIONS D-014).

`taxonomy/country_groups.csv` maps every origin country to the groupings that fine tables use
(EU / non-EU, DST western, SSB world region, ...): `origin_group("MAR", "eu27_2020") -> "0"`.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

from .paths import ROOT

GROUPS_CSV = ROOT / "taxonomy" / "country_groups.csv"


@lru_cache(maxsize=1)
def country_groups() -> pd.DataFrame:
    return pd.read_csv(GROUPS_CSV, dtype=str, keep_default_na=False).set_index("iso3")


def origin_group(iso3: str | None, scheme: str) -> str | None:
    """Value of `scheme` (a column of taxonomy/country_groups.csv) for an origin country, or None."""
    if not iso3:
        return None
    g = country_groups()
    iso3 = iso3.upper()
    return g.at[iso3, scheme] if iso3 in g.index else None


def disaggregate(counts: pd.DataFrame, fine: pd.DataFrame, *, cat_col: str = "fcat", total_cat: str = "_T",
                 quantum: float | None = None, seed: int = 0) -> pd.DataFrame:
    """Split each row of `counts` over the fine units of its coarse unit.

    counts: `unit_id`, `count`, `cat_col` (fine categories to try, '|'-separated) and any other
        columns (group_id, basis, ...), which are carried through.
    fine: `fine_id`, `parent_id` (coarse unit_id), `fcat`, `count`. Rows with fcat == total_cat give
        each fine unit's population (the fallback). Categories may overlap (a named citizenship and
        "non-EU"): only the chosen one is used for a row.
    quantum: None splits every row exactly over all fine units with people in its category. A
        number (people) caps the rows: a row smaller than quantum x (number of those fine units) is
        cut into ceil(count / quantum) equal chunks placed on fine units drawn with probability
        F[s, k] / sum F (deterministic for a given seed). Expected counts are the exact split; the
        variance is below one dot (100 people) per chunk. Used where fine units are many (sections).

    Returns `counts` with `unit_id` set to the fine unit, `parent_id` the coarse unit and `fcat_used`
    the category that set the split ("" for units without fine data). Sum of `count` by
    (parent_id, carried columns) equals the input.
    """
    counts = counts.reset_index(drop=True)
    fine = fine[fine["count"] > 0][["fine_id", "parent_id", "fcat", "count"]].copy()
    fine["parent_id"] = fine["parent_id"].astype(str)
    fine["fine_id"] = fine["fine_id"].astype(str)
    counts["unit_id"] = counts["unit_id"].astype(str)
    has_fine = counts["unit_id"].isin(set(fine["parent_id"]))
    keep = counts[~has_fine].copy()
    keep["parent_id"] = keep["unit_id"]
    keep["fcat_used"] = ""
    rows = counts[has_fine].copy()
    rows["_row"] = np.arange(len(rows))
    if not len(rows):
        return keep.drop(columns=[cat_col])

    # 1. choose each row's fine category: the first in its chain with people in the coarse unit
    chains = rows[[cat_col]].drop_duplicates().copy()
    chains["_c"] = chains[cat_col].astype(str).str.split("|").map(lambda x: [c for c in x if c] + [total_cat])
    ex = chains.explode("_c")
    ex["_rank"] = ex.groupby(cat_col).cumcount()
    avail = fine.groupby(["parent_id", "fcat"], as_index=False)["count"].sum().rename(columns={"count": "_S"})
    cand = rows[["_row", "unit_id", cat_col]].merge(ex[[cat_col, "_c", "_rank"]], on=cat_col)
    cand = cand.merge(avail, left_on=["unit_id", "_c"], right_on=["parent_id", "fcat"])
    best = cand.sort_values(["_row", "_rank"]).drop_duplicates("_row")[["_row", "_c", "_S"]]
    rows = rows.merge(best, on="_row", how="left")
    if rows["_c"].isna().any():
        bad = rows.loc[rows["_c"].isna(), "unit_id"].unique()[:10]
        raise ValueError(f"fine table has no people (not even {total_cat!r}) in coarse units {list(bad)}")

    # 2. fine weights inside each (coarse unit, category)
    w = fine.merge(rows[["unit_id", "_c"]].drop_duplicates(), left_on=["parent_id", "fcat"], right_on=["unit_id", "_c"])
    w = w.drop(columns=["unit_id"]).sort_values(["parent_id", "_c", "fine_id"]).reset_index(drop=True)
    w["_w"] = w["count"] / w.groupby(["parent_id", "_c"])["count"].transform("sum")
    npos = w.groupby(["parent_id", "_c"]).size().rename("_n")
    rows = rows.merge(npos, left_on=["unit_id", "_c"], right_index=True, how="left")

    if quantum:
        small = rows["count"] < quantum * rows["_n"]
    else:
        small = pd.Series(False, index=rows.index)
    out = []
    big = rows[~small]
    if len(big):
        e = big.merge(w[["parent_id", "_c", "fine_id", "_w"]], left_on=["unit_id", "_c"], right_on=["parent_id", "_c"])
        e["count"] = e["count"] * e["_w"]
        out.append(e.drop(columns=["unit_id", "_w"]).rename(columns={"fine_id": "unit_id"}))
    sm = rows[small]
    if len(sm):
        # flat cumulative weights: block b occupies (b, b+1]; a draw u in block b lands at b + u
        blocks = w[["parent_id", "_c"]].drop_duplicates().reset_index(drop=True)
        blocks["_b"] = np.arange(len(blocks), dtype=np.float64)
        w2 = w.merge(blocks, on=["parent_id", "_c"])
        cum = w2.groupby("_b")["_w"].cumsum().to_numpy().copy()
        last = ~w2["_b"].duplicated(keep="last").to_numpy()
        cum[last] = 1.0
        key = w2["_b"].to_numpy() + np.minimum(cum, 1.0)
        sm = sm.merge(blocks, left_on=["unit_id", "_c"], right_on=["parent_id", "_c"]).sort_values("_row")
        k = np.ceil(sm["count"].to_numpy() / quantum).astype(np.int64)
        k = np.maximum(k, 1)
        rep = np.repeat(np.arange(len(sm)), k)
        rng = np.random.default_rng(seed)
        u = rng.random(len(rep))
        pos = np.searchsorted(key, sm["_b"].to_numpy()[rep] + u, side="left")
        pos = np.minimum(pos, len(key) - 1)
        ch = pd.DataFrame({"_i": rep, "unit_id": w2["fine_id"].to_numpy()[pos],
                           "count": (sm["count"].to_numpy() / k)[rep]})
        ch = ch.groupby(["_i", "unit_id"], as_index=False, sort=False)["count"].sum()
        base = sm.drop(columns=["unit_id", "count", "_b"]).reset_index(drop=True)
        e = ch.merge(base, left_on="_i", right_index=True).drop(columns=["_i"])
        out.append(e)
    res = pd.concat(out, ignore_index=True)
    res = res.rename(columns={"_c": "fcat_used"}).drop(columns=["_row", "_S", "_n", "fcat"], errors="ignore")
    res = pd.concat([res, keep], ignore_index=True)
    return res.drop(columns=[cat_col])


def check_invariant(before: pd.DataFrame, after: pd.DataFrame, keys: list[str], tol: float = 1e-6) -> float:
    """Largest relative difference of sum(count) by (coarse unit, keys) between input and output."""
    a = before.groupby(["unit_id", *keys])["count"].sum()
    b = after.groupby(["parent_id", *keys])["count"].sum()
    b.index = b.index.set_names(a.index.names)
    a, b = a.align(b, fill_value=0.0)
    d = float(((a - b).abs() / a.abs().clip(lower=1.0)).max()) if len(a) else 0.0
    if d > tol:
        raise AssertionError(f"finesplit changed coarse totals (max relative difference {d:.2e})")
    return d


def assign_parent(fine_geo, coarse_geo, coarse_id: str = "unit_id"):
    """Coarse unit containing each fine polygon's representative point (NaN where none)."""
    import geopandas as gpd
    rp = fine_geo[[]].copy()
    rp = gpd.GeoDataFrame(rp, geometry=fine_geo.geometry.representative_point(), crs=fine_geo.crs)
    j = gpd.sjoin(rp, coarse_geo[[coarse_id, "geometry"]].to_crs(fine_geo.crs), how="left", predicate="within")
    j = j[~j.index.duplicated()]
    return j[coarse_id].reindex(fine_geo.index)


def replace_units(units, fine_geo, *, clip: bool = True, remainder_min_share: float = 0.02):
    """Replace each coarse unit that has fine polygons by those polygons.

    units: GeoDataFrame unit_id, name, admin_level, source_pop, [rescale_group], geometry (EPSG:4326).
    fine_geo: GeoDataFrame fine_id, parent_id, name, source_pop, geometry.
    clip: cut fine polygons to their coarse polygon, so no fine unit reaches across the coarse
        boundary. Coarse area that no fine polygon covers and that is at least remainder_min_share
        of the coarse unit is kept as a unit "<parent>~rest" without counts: grid people there are
        drawn in the counted units of the same rescale group.
    Untouched units get rescale_group = their old rescale_group or their own unit_id; fine units
    get their coarse unit's.
    """
    import geopandas as gpd
    u = units.copy()
    if "rescale_group" not in u:
        u["rescale_group"] = u["unit_id"].astype(str)
    f = fine_geo.to_crs(u.crs).copy()
    f["parent_id"] = f["parent_id"].astype(str)
    par = u.set_index("unit_id")
    replaced = set(f["parent_id"]) & set(par.index)
    f = f[f["parent_id"].isin(replaced)]
    if clip:
        pieces = []
        for pid, grp in f.groupby("parent_id"):
            pg = par.at[pid, "geometry"]
            g = grp.copy()
            g["geometry"] = g.geometry.intersection(pg)
            pieces.append(g[~g.geometry.is_empty])
            rest = pg.difference(g.geometry.union_all())
            if not rest.is_empty and rest.area > remainder_min_share * pg.area:
                pieces.append(gpd.GeoDataFrame({"fine_id": [f"{pid}~rest"], "parent_id": [pid], "name": [f"{par.at[pid, 'name']} (rest)"],
                                                "source_pop": [0.0]}, geometry=[rest], crs=u.crs))
        f = pd.concat(pieces, ignore_index=True)
    f = gpd.GeoDataFrame(f, geometry="geometry", crs=u.crs)
    f["unit_id"] = f["fine_id"].astype(str)
    f["admin_level"] = f["parent_id"].map(par["admin_level"]).astype(int) + 1
    f["rescale_group"] = f["parent_id"].map(par["rescale_group"])
    cols = ["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]
    out = pd.concat([u[~u["unit_id"].isin(replaced)][cols], f[cols]], ignore_index=True)
    return gpd.GeoDataFrame(out, geometry="geometry", crs=u.crs)


def dissimilarity(m: pd.Series, total: pd.Series) -> float:
    """Index of dissimilarity of a group (m) against everyone else (total - m) across units."""
    m, total = m.align(total, fill_value=0.0)
    r = (total - m).clip(lower=0)
    if m.sum() <= 0 or r.sum() <= 0:
        return float("nan")
    return float(0.5 * (m / m.sum() - r / r.sum()).abs().sum())


def polygon_fine_labels(iso3: str, geoms, max_km: float = 2.0):
    """Fine labels for `pipeline.build.refine_fine` from sub-unit polygons (EPSG:4326 GeoSeries):
    label i+1 for the i-th polygon on every populated WorldPop cell whose centre it contains;
    unlabelled cells take the nearest labelled cell's label within `max_km` (else 0)."""
    from . import cells as C
    cells = C.load_cells(iso3)
    g = geoms.reset_index(drop=True)
    lab = C.rasterize_labels(cells, g, np.arange(1, len(g) + 1, dtype=np.uint32))
    lab, info = C.fill_unlabelled(cells, lab, max_km=max_km)
    info["fine_units_without_cells"] = int((np.bincount(lab, minlength=len(g) + 1)[1:] == 0).sum())
    return lab, info
