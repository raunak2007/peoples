"""Shared code for the DHS-based regional adapters (DECISIONS D-036).

Each country adapter (sources/<ISO3>/adapter.py) names its survey files and calls `build()`.
Raw DHS recodes stay in data/raw/dhs/<iso3>/ (never committed; DHS terms forbid redistributing
microdata). Only aggregated regional counts leave this module:

1. Women (IR) and men (MR) respondents are pooled, with weights v005/mv005 divided by 1e6.
2. Clusters are attached by cluster number to the GPS file (GE); clusters at 0,0 are dropped. Each
   cluster is assigned to the geoBoundaries ADM2 unit it falls in (nearest unit within 10 km
   when it falls just outside, e.g. on a coast). `Survey.adm_levels` can name other levels
   (Malawi and Sierra Leone use ADM3 within ADM2); "ADM1/ADM2" below means (coarse, fine).
   Cluster coordinates are used only for this assignment and are never written anywhere.
3. An ADM2 unit is used on its own only with at least MIN_RESP respondents in MIN_CLUSTERS
   clusters (so no unit describes a single community). The other ADM2 units of the same ADM1 are merged into one "rest of <ADM1>" unit,
   whose shares come from their pooled respondents, or from the whole ADM1 when those are fewer
   than MIN_RESP. An ADM1 with fewer than MIN_RESP respondents takes the pooled respondents of
   the nearest clusters until MIN_RESP is reached.
   Surveys without GPS use the survey region (v024) mapped to ADM1 units.
4. Weighted shares per unit x the unit's 2025 grid population = counts.
5. Optional: shares are fitted with IPF so that national totals per survey code match census
   totals (Kenya, Malawi, Sierra Leone).
6. Survey codes go to taxonomy leaves through sources/<ISO3>/crosswalk.csv. A code with several
   leaves (e.g. "Kasai, Katanga, Tanganika") is split inside each unit in proportion to the
   crosswalk share of each leaf times the share of that leaf's homeland population (GREG) that
   lies in the unit (90%), mixed with the unit's share of national population (10%), so each
   leaf's national total stays close to its crosswalk share; IPF then makes each leaf's national
   total equal its crosswalk share exactly. A leaf GREG does not place can be
   restricted to named ADM1 units with "within: A|B" in the crosswalk note.
7. pipeline.model_tier4.model_regions places each unit's totals inside the unit by homelands
   (D-020).
"""
from __future__ import annotations

import io
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
MIN_RESP = 50
MIN_CLUSTERS = 3
HOMELAND_WEIGHT = 0.9


@dataclass
class Recode:
    zip: str                   # e.g. NGIR8BDT.ZIP
    cluster: str = "v001"
    weight: str = "v005"
    group: str = "v131"
    region: str = "v024"
    na_code: int | None = None   # code for respondents with no answer (e.g. foreigners not asked)


@dataclass
class Survey:
    iso3: str
    survey_id: str             # DHS survey id, e.g. NG2024DHS
    year: int
    recodes: list[Recode]
    ge: str | None = None      # GPS zip, e.g. NGGE8AFL.ZIP
    basis: str = "self_id"
    confidence: str = "medium"
    adm_levels: tuple[int, int] = (1, 2)   # (coarse, fine) geoBoundaries levels
    region_to_adm: dict = field(default_factory=dict)   # v024 code -> ADM shapeName(s) (no-GPS surveys)
    region_names: dict = field(default_factory=dict)    # v024 code (str) -> region name
    drop_codes: tuple = ()     # codes that are missing values (e.g. 99 "?")


def raw_dir(iso3: str) -> Path:
    return RAW / "dhs" / iso3.lower()


def read_recode(iso3: str, r: Recode) -> tuple[pd.DataFrame, dict]:
    z = zipfile.ZipFile(raw_dir(iso3) / r.zip)
    dta = [n for n in z.namelist() if n.lower().endswith(".dta")][0]
    rd = pd.io.stata.StataReader(io.BytesIO(z.read(dta)))
    vlab = rd.value_labels()
    cols = [r.cluster, r.weight, r.group, r.region]
    d = rd.read(columns=cols, convert_categoricals=False)
    d.columns = ["clu", "w", "code", "reg"]
    d["w"] = d["w"].astype(float) / 1e6
    key = [k for k in vlab if k.lower() == r.group.lower()] or [k for k in vlab if k.lower().startswith(r.group.lower())]
    labels = {int(k): str(v) for k, v in vlab.get(key[0], {}).items()} if key else {}
    if r.na_code is not None:
        d["code"] = d["code"].fillna(r.na_code)
        labels.setdefault(r.na_code, "not asked")
    return d, labels


def respondents(s: Survey) -> tuple[pd.DataFrame, dict]:
    frames, labels = [], {}
    for r in s.recodes:
        d, lab = read_recode(s.iso3, r)
        frames.append(d)
        for k, v in lab.items():
            labels.setdefault(k, v)
    d = pd.concat(frames, ignore_index=True)
    d = d[d.code.notna() & (d.w > 0)].copy()
    d["code"] = d.code.astype(int)
    d = d[~d.code.isin(s.drop_codes)]
    d["clu"] = d.clu.astype(int)
    return d, labels


def clusters(s: Survey) -> gpd.GeoDataFrame:
    zp = raw_dir(s.iso3) / s.ge
    shp = [n for n in zipfile.ZipFile(zp).namelist() if n.lower().endswith(".shp")][0]
    g = gpd.read_file(f"zip://{zp}!{shp}")
    g = g[["DHSCLUST", "LATNUM", "LONGNUM"]].copy()
    ok = ~((g.LATNUM.abs() < 1e-6) & (g.LONGNUM.abs() < 1e-6)) & (g.LATNUM.abs() <= 90)
    g = g[ok]
    return gpd.GeoDataFrame({"clu": g.DHSCLUST.astype(int).to_numpy()},
                            geometry=gpd.points_from_xy(g.LONGNUM, g.LATNUM), crs=4326)


def admin(iso3: str, level: int) -> gpd.GeoDataFrame:
    f = RAW / iso3.lower() / f"geoBoundaries-{iso3.upper()}-ADM{level}.geojson"
    g = gpd.read_file(f)[["shapeName", "shapeID", "geometry"]].to_crs(4326)
    g["geometry"] = g.geometry.make_valid()
    return g.reset_index(drop=True)


def _assign(points: gpd.GeoDataFrame, polys: gpd.GeoDataFrame, idcol: str) -> pd.Series:
    j = gpd.sjoin(points, polys[[idcol, "geometry"]], how="left", predicate="within")
    j = j[~j.index.duplicated()]
    out = j[idcol]
    miss = out.isna()
    if miss.any():
        pm = points[miss].to_crs(3857)
        n = gpd.sjoin_nearest(pm, polys[[idcol, "geometry"]].to_crs(3857), how="left", max_distance=10_000)
        n = n[~n.index.duplicated()]
        out.loc[n.index] = n[idcol]
    return out


def units_from_gps(s: Survey, resp: pd.DataFrame) -> tuple[gpd.GeoDataFrame, pd.DataFrame, dict]:
    """Units (polygons) and per-unit weighted code shares."""
    lo, hi = s.adm_levels
    a1 = admin(s.iso3, lo).rename(columns={"shapeID": "a1", "shapeName": "a1_name"})
    a2 = admin(s.iso3, hi).rename(columns={"shapeID": "a2", "shapeName": "a2_name"})
    rp = a2.copy(); rp["geometry"] = a2.geometry.representative_point()
    a2["a1"] = _assign(gpd.GeoDataFrame(rp[["a2"]], geometry=rp.geometry, crs=4326), a1, "a1").to_numpy()
    if a2.a1.isna().any():   # representative point just outside every ADM1 (lake shores, boundary mismatch): nearest
        m = a2.a1.isna()
        pts = gpd.GeoDataFrame(rp.loc[m, ["a2"]], geometry=rp.geometry[m], crs=4326).to_crs(3857)
        n = gpd.sjoin_nearest(pts, a1[["a1", "geometry"]].to_crs(3857), how="left")
        n = n[~n.index.duplicated()]
        a2.loc[n.index, "a1"] = n["a1"].to_numpy()
    if a2.a1.isna().any():
        raise ValueError(f"ADM{hi} units outside every ADM{lo}: {a2[a2.a1.isna()].a2_name.tolist()[:10]}")
    cl = clusters(s)
    cl["a2"] = _assign(cl, a2, "a2").to_numpy()
    info = {"clusters_gps": int(len(cl)), "clusters_unassigned": int(cl.a2.isna().sum())}
    cl = cl[cl.a2.notna()]
    r = resp.merge(cl[["clu", "a2"]], on="clu", how="inner")
    info["respondents"] = int(len(resp)); info["respondents_located"] = int(len(r))
    r = r.merge(a2[["a2", "a1"]], on="a2")
    n2 = r.groupby("a2").agg(n=("w", "size"), k=("clu", "nunique"))
    own = set(n2.index[(n2.n >= MIN_RESP) & (n2.k >= MIN_CLUSTERS)])
    a2["unit_id"] = np.where(a2.a2.isin(own), "A2-" + a2.a2.astype(str), "A1R-" + a2.a1.astype(str))
    r["unit_id"] = r.a2.map(dict(zip(a2.a2, a2.unit_id)))
    # shares per unit
    nu = r.groupby("unit_id").agg(n=("w", "size"), k=("clu", "nunique"))
    src = {u: r[r.unit_id == u] for u in a2.unit_id.unique()}
    fallback = {}
    for u in a2.unit_id.unique():
        if u in nu.index and nu.n[u] >= MIN_RESP and nu.k[u] >= MIN_CLUSTERS:
            continue
        a1id = u.split("-", 1)[1] if u.startswith("A1R-") else a2.a1[a2.unit_id == u].iloc[0]
        pool = r[r.a1 == a1id]
        if len(pool) >= MIN_RESP and pool.clu.nunique() >= MIN_CLUSTERS:
            src[u] = pool; fallback[u] = "adm1"
        else:
            # nearest clusters to the unit until MIN_RESP respondents are reached
            geom = a2[a2.unit_id == u].geometry.union_all()
            c = cl.copy(); c["d"] = c.to_crs(3857).distance(gpd.GeoSeries([geom], crs=4326).to_crs(3857).iloc[0])
            per = r.groupby("clu").size()
            c = c[c.clu.isin(per.index)].sort_values("d")
            need = np.searchsorted(np.cumsum(per.reindex(c.clu).to_numpy()), MIN_RESP) + 1
            take = set(c.clu.iloc[:max(need, MIN_CLUSTERS)])
            src[u] = r[r.clu.isin(take)]; fallback[u] = "nearest"
    rows = []
    for u, d in src.items():
        sh = d.groupby("code").w.sum() / d.w.sum()
        for code, v in sh.items():
            rows.append((u, int(code), float(v)))
    shares = pd.DataFrame(rows, columns=["unit_id", "code", "share"])
    a1n = dict(zip(a1.a1, a1.a1_name))
    geo = a2.dissolve("unit_id", as_index=False, aggfunc="first")
    geo["admin_level"] = np.where(geo.unit_id.str.startswith("A2-"), hi, lo)
    geo["name"] = np.where(geo.unit_id.str.startswith("A2-"), geo.a2_name + ", " + geo.a1.map(a1n),
                           "rest of " + geo.a1.map(a1n))
    full = set(a2.groupby("a1").unit_id.nunique()[lambda x: x == 1].index)
    geo.loc[geo.a1.isin(full) & geo.unit_id.str.startswith("A1R-"), "name"] = geo.a1.map(a1n)
    geo["n_resp"] = geo.unit_id.map(lambda u: len(src[u]))
    geo["shares_from"] = geo.unit_id.map(lambda u: fallback.get(u, "unit"))
    geo["adm1"] = geo.a1.map(a1n)
    info.update({"units": int(len(geo)), "units_adm2": int(geo.unit_id.str.startswith("A2-").sum()),
                 "units_from_adm1_pool": int(sum(v == "adm1" for v in fallback.values())),
                 "units_from_nearest_clusters": int(sum(v == "nearest" for v in fallback.values()))})
    return geo[["unit_id", "name", "admin_level", "n_resp", "shares_from", "adm1", "geometry"]], shares, info


def units_from_regions(s: Survey, resp: pd.DataFrame) -> tuple[gpd.GeoDataFrame, pd.DataFrame, dict]:
    """No GPS: survey regions (v024) mapped to coarse admin units by name."""
    a1 = admin(s.iso3, s.adm_levels[0])
    lut = {}
    for k, v in s.region_to_adm.items():
        for name in ([v] if isinstance(v, str) else v):
            lut[name] = f"R{k}"
    a1["unit_id"] = a1.shapeName.map(lut)
    if a1.unit_id.isna().any():
        raise ValueError(f"ADM units without a survey region: {a1[a1.unit_id.isna()].shapeName.tolist()}")
    r = resp.copy(); r["unit_id"] = "R" + r.reg.astype(int).astype(str)
    sh = (r.groupby(["unit_id", "code"]).w.sum() / r.groupby("unit_id").w.sum()).rename("share").reset_index()
    geo = a1.dissolve("unit_id", as_index=False, aggfunc="first")
    names = getattr(s, "region_names", None) or {}
    geo["name"] = geo.unit_id.map(lambda u: names.get(u[1:]) or " + ".join(sorted(a1.shapeName[a1.unit_id == u])))
    geo["admin_level"] = 1   # survey regions
    geo["n_resp"] = geo.unit_id.map(r.groupby("unit_id").size()).fillna(0).astype(int)
    geo["shares_from"] = "survey region"
    geo["adm1"] = geo.name
    if (geo.n_resp < MIN_RESP).any():
        raise ValueError("survey region with too few respondents")
    return geo[["unit_id", "name", "admin_level", "n_resp", "shares_from", "adm1", "geometry"]], sh, {"units": int(len(geo)), "respondents": int(len(resp))}


def grid_and_homelands(iso3: str, units: gpd.GeoDataFrame, leaves: set[str]) -> tuple[pd.Series, pd.DataFrame]:
    """2025 grid population per unit, and homeland population per (unit, leaf) for `leaves`."""
    from pipeline import cells as C
    from pipeline import model_tier4 as M
    from pipeline.regions_lean import _fill
    cells = C.load_cells(iso3)
    u = units.reset_index(drop=True)
    ulab = C.rasterize_labels(cells, u.geometry, np.arange(1, len(u) + 1, dtype=np.uint32))
    ulab, _ = _fill(cells, ulab, 50.0)
    pop = np.bincount(ulab, weights=cells.pop, minlength=len(u) + 1)[1:]
    gpop = pd.Series(pop, index=u.unit_id.to_numpy())
    H = pd.DataFrame(0.0, index=u.unit_id.to_numpy(), columns=sorted(leaves))
    if leaves:
        G = M.greg()
        b = u.total_bounds
        poly = G.cx[b[0] - 0.5:b[2] + 0.5, b[1] - 0.5:b[3] + 0.5].reset_index(drop=True)
        xw = M.greg_xwalk(); unm: set[str] = set()
        mixes = [M.polygon_mix(r, iso3, xw, unm) for r in poly.itertuples(index=False)]
        plab = C.rasterize_labels(cells, poly.geometry, np.arange(1, len(poly) + 1, dtype=np.uint32))
        npoly = len(poly) + 1
        P = np.bincount(ulab.astype(np.int64) * npoly + plab, weights=cells.pop, minlength=(len(u) + 1) * npoly).reshape(len(u) + 1, npoly)
        for p, mix in enumerate(mixes, start=1):
            for g, s in mix.items():
                if g in H.columns:
                    H[g] += P[1:, p] * s
    return gpop, H


def ipf_codes(X: pd.DataFrame, col_targets: pd.Series, iters: int = 500) -> pd.DataFrame:
    """X: units x codes (people). Keep row sums, match column sums to col_targets (people)."""
    A = X.to_numpy(float).copy()
    rows = A.sum(1)
    t = col_targets.reindex(X.columns).to_numpy(float)
    for _ in range(iters):
        cs = A.sum(0); A *= np.divide(t, cs, out=np.ones_like(cs), where=cs > 0)[None, :]
        rs = A.sum(1); A *= np.divide(rows, rs, out=np.zeros_like(rs), where=rs > 0)[:, None]
    return pd.DataFrame(A, index=X.index, columns=X.columns)


def read_crosswalk(iso3: str) -> pd.DataFrame:
    xw = pd.read_csv(ROOT / "sources" / iso3.upper() / "crosswalk.csv", dtype=str, keep_default_na=False)
    xw["share"] = xw.share.astype(float)
    xw["code"] = xw.source_code.astype(int)
    return xw


def code_targets_from_census(iso3: str, xw: pd.DataFrame, survey_nat: pd.Series) -> pd.Series:
    """National census share per survey code: sum of the census shares of the code's leaves.

    Codes whose leaves have no census share (e.g. "other", "don't know") share the census
    remainder (1 - listed shares) in proportion to their survey shares.
    """
    t = pd.read_csv(ROOT / "sources" / iso3.upper() / "national_targets.csv").groupby("group_id").share.sum()
    out = {}
    for code, d in xw.groupby("code"):
        if code not in survey_nat.index:
            continue
        v = sum(t.get(g, 0.0) for g in d.group_id.unique())
        if v > 0:
            out[code] = v
    used = set().union(*[set(d.group_id) for c, d in xw.groupby("code") if c in out]) if out else set()
    rest = max(0.0, 1.0 - sum(out.values()))
    free = [c for c in survey_nat.index if c not in out]
    fs = survey_nat.reindex(free).sum()
    for c in free:
        out[c] = rest * survey_nat[c] / fs if fs > 0 else 0.0
    s = pd.Series(out)
    missing = sorted(set(t.index) - used)
    return s / s.sum(), missing


def build(s: Survey, census_fit: bool = False):
    """Run the whole method; returns (units, counts, meta) ready for model_regions."""
    resp, labels = respondents(s)
    xw = read_crosswalk(s.iso3)
    miss = sorted(set(resp.code.unique()) - set(xw.code))
    if miss:
        raise ValueError(f"crosswalk.csv lacks codes {[(c, labels.get(c)) for c in miss]}")
    tot = xw.groupby("code").share.sum()
    if (abs(tot - 1) > 1e-6).any():
        raise ValueError(f"crosswalk shares do not sum to 1 for codes {tot[abs(tot - 1) > 1e-6].to_dict()}")
    if s.ge:
        units, shares, info = units_from_gps(s, resp)
    else:
        units, shares, info = units_from_regions(s, resp)
    multi = xw.groupby("code").group_id.nunique()
    multi_codes = set(multi.index[multi > 1])
    leaves = set(xw[xw.code.isin(multi_codes)].group_id)
    gpop, H = grid_and_homelands(s.iso3, units, leaves)
    X = shares.pivot_table(index="unit_id", columns="code", values="share", fill_value=0.0)
    X = X.reindex(units.unit_id).fillna(0.0)
    X = X.mul(gpop.reindex(X.index).to_numpy(), axis=0)
    nat_w = resp.groupby("code").w.sum() / resp.w.sum()
    gw = X.sum() / X.to_numpy().sum()
    meta = {"survey": s.survey_id, "survey_national_shares": {int(k): round(float(v), 5) for k, v in nat_w.items()},
            "grid_weighted_national_shares": {int(k): round(float(v), 5) for k, v in gw.items()}, **info}
    if census_fit:
        tgt, missing = code_targets_from_census(s.iso3, xw, nat_w)
        X = ipf_codes(X, tgt * X.to_numpy().sum())
        meta["census_fit"] = {"targets": {int(k): round(float(v), 5) for k, v in tgt.items()}, "census_leaves_not_in_crosswalk": missing}
    # codes -> leaves
    rows = []
    p = gpop.reindex(X.index).to_numpy(); p = p / p.sum()
    for code, d in xw.groupby("code"):
        if code not in X.columns:
            continue
        col = X[code].to_numpy()
        if len(d) == 1:
            rows.append(pd.DataFrame({"unit_id": X.index, "group_id": d.group_id.iloc[0], "count": col * d.share.iloc[0]}))
            continue
        W = []
        for g, sh, note in zip(d.group_id, d.share, d.note):
            h = H[g].reindex(X.index).fillna(0).to_numpy() if g in H.columns else np.zeros(len(X))
            if "within:" in note:
                # leaf without a usable homeland: restrict it to the named ADM1 units (by population)
                allowed = {x.strip() for x in note.split("within:", 1)[1].split(";")[0].split("|")}
                adm = units.set_index("unit_id").adm1.reindex(X.index).fillna("")
                h = p * np.array([any(a in allowed for a in str(v).split(" + ")) for v in adm])
            h = h / h.sum() if h.sum() > 0 else p
            W.append(sh * (HOMELAND_WEIGHT * h + (1 - HOMELAND_WEIGHT) * p))
        W = np.array(W)
        zero = W.sum(0) <= 0
        W[:, zero] = d.share.to_numpy()[:, None]   # no candidate fits the unit: national split
        # IPF: each unit keeps its count for the code, each leaf gets its crosswalk share nationally
        A = ipf_codes(pd.DataFrame((W / W.sum(0)[None, :] * col[None, :]).T),
                      pd.Series(d.share.to_numpy() * col.sum()), iters=300).to_numpy().T
        for g, w in zip(d.group_id, A):
            rows.append(pd.DataFrame({"unit_id": X.index, "group_id": g, "count": w}))
    counts = pd.concat(rows, ignore_index=True)
    counts = counts[counts["count"] > 0].groupby(["unit_id", "group_id"], as_index=False)["count"].sum()
    bas = xw.groupby("group_id").basis.first().to_dict()
    conf = xw.groupby("group_id").confidence.first().to_dict()
    counts["basis"] = counts.group_id.map(bas).fillna(s.basis)
    counts["confidence"] = counts.group_id.map(conf).fillna(s.confidence)
    counts["source_id"] = s.survey_id
    counts["year"] = s.year
    units = units.copy()
    units["source_pop"] = gpop.reindex(units.unit_id).to_numpy()
    meta["respondents_total"] = int(len(resp))
    meta["min_respondents_per_unit"] = MIN_RESP
    return units[["unit_id", "name", "admin_level", "source_pop", "geometry"]], counts, meta


def run(s: Survey, census_fit: bool = False, extra_meta: dict | None = None):
    from pipeline.model_tier4 import model_regions
    units, counts, meta = build(s, census_fit=census_fit)
    res = model_regions(s.iso3, units, counts)
    meta.update(extra_meta or {})
    meta["placement"] = "survey shares per region (ADM2 where >= 50 respondents, else ADM1); placement inside each region from GREG homelands (D-020, D-036)"
    res.meta.update(meta)
    return res
