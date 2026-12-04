"""Regional country-of-birth / citizenship mixes for 1 km census-grid adapters (city detail, Dec 2026;
approach "C" of docs/reports/city_detail/audit_europe2_africa.md section 3.5).

The Eurostat census grid counts, per 1 km cell, people born in the country, in another EU state and
outside the EU. Grid adapters split the two foreign-born classes into countries with one national
table, so every town gets the same mix of origins. The 2021 census tables `cens_21cob_r3`
(country of birth) and `cens_21ctz_r3` (citizenship) give about 225 countries for every NUTS 3
region. This module splits each NUTS 3 region's foreign-born classes into countries by that region's
own table:

    n[r, c] = IPF(seed = table[r, c], rows = grid class total of r, cols = national table[c] scaled)

so the national country totals stay those of the national table and each region keeps its grid
total. Every region's seed is blended with a little of the national mix (any origin can occur
anywhere). Data: data/raw/eurostat_fine/ (Eurostat SDMX extract, all ages, both sexes) and GISCO
NUTS 2021 level 3 polygons.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

from .paths import RAW

DIR = RAW / "eurostat_fine"
FILES = {"cob": ("cens_21cob_r3_T_TOTAL.csv.gz", "c_birth"), "ctz": ("cens_21ctz_r3_T_TOTAL.csv.gz", "citizen")}
NUTS3 = DIR / "NUTS_RG_01M_2021_4326_LEVL_3_EL_PT_AT_MT_BE.gpkg"
EU27 = {"BE", "BG", "CZ", "DK", "DE", "EE", "IE", "EL", "ES", "FR", "HR", "IT", "CY", "LV", "LT", "LU", "HU", "MT", "NL",
        "AT", "PL", "PT", "RO", "SI", "SK", "FI", "SE"}
ISO2_FIX = {"EL": "GRC", "UK": "GBR", "XK": "XKX", "RS_ME": "SRB", "AN": "CUW"}


@lru_cache(maxsize=None)
def iso3_of(code: str) -> str | None:
    import pycountry
    if code in ISO2_FIX:
        return ISO2_FIX[code]
    if len(code) != 2:
        return None
    c = pycountry.countries.get(alpha_2=code)
    return c.alpha_3 if c else None


def table(cc: str, kind: str = "cob") -> pd.DataFrame:
    """NUTS 3 region x origin code (Eurostat 2-letter, countries only, the reporting country left out)."""
    f, dim = FILES[kind]
    d = pd.read_csv(DIR / f, usecols=[dim, "geo", "OBS_VALUE"], keep_default_na=False, na_values={"OBS_VALUE": [""]})   # "NA" = Namibia
    d = d[d.geo.str.startswith(cc) & (d.geo.str.len() == 5) & ~d.geo.str.endswith("ZZZ")]
    d = d[d[dim].map(lambda k: iso3_of(k) is not None) & (d[dim] != cc)]
    t = d.pivot_table(index="geo", columns=dim, values="OBS_VALUE", aggfunc="sum", fill_value=0.0)
    return t.clip(lower=0)


def cell_regions(cc: str, x, y, res: int = 1000) -> np.ndarray:
    """NUTS 3 id of each 1 km cell (south-west corners x, y in EPSG:3035), by its centre; cells
    outside every region take the nearest region."""
    import geopandas as gpd
    g = gpd.read_file(NUTS3)
    g = g[g.CNTR_CODE == cc].to_crs(3035).reset_index(drop=True)
    pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy(np.asarray(x) + res / 2, np.asarray(y) + res / 2), crs=3035)
    j = gpd.sjoin_nearest(pts, g[["NUTS_ID", "geometry"]], how="left")
    j = j[~j.index.duplicated()]
    return j["NUTS_ID"].reindex(pts.index).to_numpy()


def split(cc: str, region_totals: pd.DataFrame, kind: str = "cob", blend: float = 0.02,
          national: pd.Series | None = None, iters: int = 300) -> dict[str, pd.DataFrame]:
    """Per foreign-born class ("EU_OTH", "OTH"): region x origin ISO3 counts.

    region_totals: index NUTS 3 id, columns EU_OTH and OTH (the grid's counts in each region).
    national: origin ISO3 -> national count (default: the sum of the regional table), the column
    targets, scaled to the grid's class total."""
    t = table(cc, kind)
    t.columns = [iso3_of(c) for c in t.columns]
    t = t.T.groupby(level=0).sum().T
    eu = {iso3_of(c) for c in EU27}
    out = {}
    for cls, in_eu in (("EU_OTH", True), ("OTH", False)):
        cols = [c for c in t.columns if (c in eu) == in_eu]
        rows = region_totals[cls].reindex(t.index.union(region_totals.index), fill_value=0.0)
        S = t.reindex(index=rows.index, columns=cols, fill_value=0.0)
        nat = (national.reindex(cols).fillna(0.0) if national is not None else S.sum()).clip(lower=0)
        nat = nat[nat > 0]
        S = S[nat.index]
        target = nat / nat.sum() * rows.sum()
        share = S.div(S.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)
        seed = ((1 - blend) * share + blend * (nat / nat.sum()).to_numpy()[None, :]).mul(rows, axis=0).to_numpy()
        A = seed.copy()
        for _ in range(iters):
            A *= (target.to_numpy() / np.maximum(A.sum(axis=0), 1e-12))[None, :]
            A *= (rows.to_numpy() / np.maximum(A.sum(axis=1), 1e-12))[:, None]
        out[cls] = pd.DataFrame(A, index=rows.index, columns=nat.index)
    return out


def leaf_mixes(shares: dict[str, pd.DataFrame], mix_for, min_share: float = 1e-5) -> pd.DataFrame:
    """Per (class, region): leaf mix = sum over origins of the origin's share x its ethnic mix
    (`mix_for(iso3) -> {leaf: share}`). Returns long (cls, region, group_id, share)."""
    mixes = {}
    rows = []
    for cls, A in shares.items():
        W = A.div(A.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)
        M = {}
        for c in W.columns:
            if c not in mixes:
                mixes[c] = mix_for(c)
            for g, s in mixes[c].items():
                M.setdefault(g, pd.Series(0.0, index=W.columns))[c] += s
        Mx = pd.DataFrame(M).fillna(0.0)                     # origin x leaf
        L = W.to_numpy() @ Mx.to_numpy()                   # region x leaf
        L = pd.DataFrame(L, index=W.index, columns=Mx.columns)
        long = L.stack().rename("share").reset_index()
        long.columns = ["region", "group_id", "share"]
        long = long[long.share >= min_share]
        long["share"] = long.share / long.groupby("region").share.transform("sum")
        long["cls"] = cls
        rows.append(long)
    return pd.concat(rows, ignore_index=True)


def origin_blocks(cc: str, isos, mix_for, min_share: float = 0.001) -> list[list]:
    """Crosswalk rows (source_code '<cc>|C|<ISO3>') with each origin's ethnic mix; leaves under
    `min_share` of the origin are dropped and the rest renormalised (per origin, not per class)."""
    rows = []
    for iso in sorted(set(isos)):
        m = {g: s for g, s in mix_for(iso).items() if s >= min_share}
        tot = sum(m.values())
        items = sorted(m.items(), key=lambda x: -x[1])
        shares = [round(s / tot, 8) for _, s in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        rows += [[f"{cc}|C|{iso}", f"Born in / citizen of {iso}", g, s, "birthplace", "medium", "origin mix (pipeline.origin.origin_mix)"]
                 for (g, _), s in zip(items, shares)]
    return rows


def block_mix(xw: pd.DataFrame, cc: str):
    """mix_for(iso3) from the '<cc>|C|<ISO3>' blocks of a crosswalk table."""
    b = xw[xw.source_code.str.startswith(f"{cc}|C|")]
    d = {k[len(cc) + 3:]: dict(zip(v.group_id, v.share.astype(float))) for k, v in b.groupby("source_code")}
    return lambda iso: d.get(iso, {"unk.foreign_unspecified": 1.0})


def expand_cells(cells: pd.DataFrame, mixes: pd.DataFrame, tiny: float, anchor: pd.Series) -> pd.DataFrame:
    """cells: cell, k10, region, cls, n (foreign-born count of the class in the cell); mixes: cls,
    region, group_id, share. Returns (cell, group_id, count); rows under `tiny` people are pooled
    per (10 km cell, group) and given to the 10 km cell's most populous 1 km cell (`anchor`)."""
    out = []
    for (cls, reg), part in cells.groupby(["cls", "region"], sort=False):
        mx = mixes[(mixes.cls == cls) & (mixes.region == reg)][["group_id", "share"]]
        if not len(mx) or not len(part):
            continue
        m = part[["cell", "k10", "n"]].merge(mx, how="cross")
        m["count"] = m.n * m.share
        small = m["count"] < tiny
        sm = m[small].groupby(["k10", "group_id"], as_index=False)["count"].sum()
        sm["cell"] = sm.k10.map(anchor)
        out.append(pd.concat([m[~small][["cell", "group_id", "count"]], sm[["cell", "group_id", "count"]]], ignore_index=True))
    c = pd.concat(out, ignore_index=True)
    return c.groupby(["cell", "group_id"], as_index=False)["count"].sum()
