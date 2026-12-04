"""India: Census 2011 mother tongue (C-16) by sub-district, with Scheduled Tribes (A-11 Appendix).

Language is the basis (brief section 5, "South Asia"): every person is placed by detailed mother
tongue (C-16 rows under each scheduled language, not the grouped totals). Named Scheduled Tribes
then override language (MILESTONE_0 R16):

1. A-11 Appendix gives each named tribe by district. A tribe's district count is spread over the
   district's sub-districts in proportion to each sub-district's total ST population (PCA, P_ST).
2. In each sub-district a tribe is first subtracted from speakers of its own language (mother
   tongues that map to the tribe's leaf, plus `also_own:` leaves in the crosswalk note). Those people
   are the tribe. The rest of the tribe count is subtracted pro rata from all remaining mother
   tongues of the sub-district.
3. ST people the census does not name ("generic tribes") and tribes marked basis=language in the
   crosswalk (caste-like ST categories without a leaf) stay with their mother tongue.

Units are the rural and the urban part of each of the 5,9xx Census 2011 sub-districts (SHRUG open
polygons, census codes): C-16 and the PCA give every count by rural and urban population, and steps
1-3 run per part (a tribe's district count is spread over the parts by their ST population). The
urban part is the densest grid cells of the sub-district holding its 2011 urban share (no open town
geometry); units are passed as cell labels, rescale group = the sub-district. Statutory towns
outside every sub-district ("Area not under any Sub-district", code 99999) have no polygon in West
Bengal, Tripura and Uttara Kannada; their counts are spread over the district's urban parts in
proportion to urban population. In Shajapur district C-16 reports sub-districts 03518-03522 inside
03523 (Kalapipal), so those polygons are merged.

Inside rural parts, dots are placed by census village (city detail, Dec 2026; refine_fine): every
cell takes its nearest inhabited 2011 village point; tribe leaves follow the village ST population
(SHRUG 2.0 PCA by shrid), everyone else its non-ST population.
"""
from __future__ import annotations

import re
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "ind"
SOURCE_ID = "IND"
YEAR = 2011
MERGE = {k: "436_03523" for k in ("436_03518", "436_03519", "436_03520", "436_03521", "436_03522")}


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


# ------------------------------------------------------------------ readers

def read_c16() -> pd.DataFrame:
    """Sub-district rows of every state C-16 file: key, st, dt, area, code, total, urban."""
    parts = []
    for f in sorted((RAW / "c16").glob("DDW-C16-STMT-MDDS-*.XLSX")):
        if f.name.endswith("-0000.XLSX"):
            continue
        d = pd.read_excel(f, header=None, skiprows=6, dtype=str).iloc[:, [1, 2, 3, 4, 5, 7, 10, 13]]
        d.columns = ["st", "dt", "sd", "area", "code", "total", "rural", "urban"]
        d = d[d.code.str.fullmatch(r"\d{6}", na=False) & (d.dt != "000") & (d.sd != "00000")]
        parts.append(d)
    d = pd.concat(parts, ignore_index=True)
    d["total"] = d.total.astype(np.int64)
    d["rural"] = d.rural.astype(np.int64)
    d["urban"] = d.urban.astype(np.int64)
    d["key"] = (d.dt + "_" + d.sd).replace(MERGE)
    d["lang"] = d.code.str[:3]
    hdr = d.code.str.endswith("000")
    det = d[~hdr]
    # Language header rows count only where the language has no detailed rows in that unit ("124 OTHERS").
    has_det = set(zip(det.dt + "_" + det.sd, det.lang))
    lone = d[hdr & ~pd.Series([(a, b) in has_det for a, b in zip(d.dt + "_" + d.sd, d.lang)], index=d.index)]
    return pd.concat([det, lone], ignore_index=True), d[hdr]


def read_pca() -> pd.DataFrame:
    """Sub-district rows by part: key, part (R/U), tot, st_pop."""
    p = pd.read_excel(RAW / "pca" / "2011-IndiaStateDistSbDist-0000.xlsx", dtype={"State": str, "District": str, "Subdistt": str})
    p = p[(p.Level == "SUB-DISTRICT") & p.TRU.isin(["Rural", "Urban"])]
    p = p.assign(key=(p.District + "_" + p.Subdistt).replace(MERGE), part=p.TRU.str[0])
    return p.groupby(["key", "part"], as_index=False).agg(tot=("TOT_P", "sum"), st_pop=("P_ST", "sum"))


def read_a11() -> pd.DataFrame:
    """District rows of every A-11 Appendix file: st, dt, stcode, name, P (named tribes only)."""
    parts = []
    for f in sorted((RAW / "a11a").glob("ST-*-PCA-A11-APPENDIX.xlsx")):
        d = pd.read_excel(f, header=None, skiprows=6, dtype=str).iloc[:, :8]
        d.columns = ["tab", "st", "dloc", "area", "stcode", "stname", "tru", "P"]
        d = d[d.tru.astype(str).str.strip() == "Total"]
        parts.append(d)
    d = pd.concat(parts, ignore_index=True)
    d["P"] = d.P.astype(np.int64)
    d["dt"] = d.area.str.extract(r"(\d+)\s*$")[0].str.zfill(3)
    d = d[d.dloc.astype(str).str.strip().str.lstrip("0") != ""]          # drop state rows
    d = d[d.stcode != "500"]                                            # all-ST total
    parents = {(s, c[:3]) for s, c in zip(d.st, d.stcode) if len(c) == 6}
    d = d[[(s, c) not in parents for s, c in zip(d.st, d.stcode)]]     # Nagaland "Naga" total row
    return d[["st", "dt", "stcode", "stname", "P"]]


def read_units() -> gpd.GeoDataFrame:
    g = gpd.read_parquet(RAW / "bound" / "shrug-subdistrict-pc11.parquet")
    g["key"] = (g.pc11_d_id + "_" + g.pc11_sd_id).replace(MERGE)
    g["geometry"] = g.geometry.make_valid()
    g = g[["key", "geometry"]].dissolve(by="key").reset_index()
    return g.set_crs(4326, allow_override=True)


# ------------------------------------------------------------------ steps

def redistribute(df: pd.DataFrame, value_cols: list[str], weights: pd.Series, have: set[str]) -> tuple[pd.DataFrame, dict]:
    """Move rows of units without a polygon (dt_99999) onto the district's other units by `weights`."""
    lost = sorted(set(df.key) - have)
    info = {}
    if not lost:
        return df, info
    keep = df[df.key.isin(have)]
    moved = []
    for k in lost:
        dt = k.split("_")[0]
        tg = [u for u in weights.index if u.startswith(dt + "_") and u in have]
        if not tg:
            info.setdefault("dropped_units", []).append(k)
            continue
        w = weights.reindex(tg).fillna(0).to_numpy(dtype=float)
        if w.sum() <= 0:
            w = np.ones(len(tg))
        w = w / w.sum()
        src = df[df.key == k]
        for u, wi in zip(tg, w):
            s = src.copy()
            s["key"] = u
            for c in value_cols:
                s[c] = s[c] * wi
            moved.append(s)
        info.setdefault("spread_units", []).append(k)
    return pd.concat([keep] + moved, ignore_index=True), info


def leaf_lookup(xw: pd.DataFrame):
    mt = xw[xw.source_code.str.startswith("MT|")]
    table = {}
    for r in mt.itertuples():
        parts = r.source_code.split("|")
        k = (parts[1], parts[2]) if len(parts) == 3 else (None, parts[1])
        table[k] = (r.group_id, r.confidence)
    return table


def tribe_shares(xw: pd.DataFrame) -> dict:
    st = xw[xw.source_code.str.startswith("ST|")]
    out = {}
    for r in st.itertuples():
        _, s, c = r.source_code.split("|")
        also = re.findall(r"also_own:([\w.]+)", r.note)
        out[(s, c)] = (r.group_id, r.basis, r.confidence, also)
    return out


def part_units(det: pd.DataFrame, pca: pd.DataFrame, have: set[str]) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Mother tongue and PCA rows by unit part: key '<dt>_<sd>|R' (rural) or '|U' (urban, towns).

    Statutory towns outside every sub-district without a polygon (dt_99999) are spread over the
    district's urban parts by urban population (as before, now onto the urban parts only)."""
    lang = pd.concat([det.assign(key=det.key + "|R", total=det.rural.astype(float)),
                      det.assign(key=det.key + "|U", total=det.urban.astype(float))], ignore_index=True)
    lang = lang[lang.total > 0][["key", "st", "code", "total"]]
    pc = pca.assign(key=pca.key + "|" + pca.part)[["key", "tot", "st_pop"]].astype({"tot": float, "st_pop": float})
    have_p = {k + "|" + x for k in have for x in "RU"}
    urban = lang[lang.key.str.endswith("|U")].groupby("key").total.sum()
    lang, info = redistribute(lang, ["total"], urban, have_p)
    pc, _ = redistribute(pc, ["tot", "st_pop"], urban, have_p)
    return lang, pc, info


def labels_by_part(units: gpd.GeoDataFrame, upop: pd.Series, cells) -> tuple[np.ndarray, dict, dict]:
    """Label every populated cell with its sub-district's rural or urban part.

    Sub-district from the SHRUG polygon (as the pipeline would rasterise it); inside it, the densest
    cells holding the 2011 urban share of the sub-district's grid people are the urban part (towns
    have no open polygons or points: section 'Towns' in NOTES.md). Label 2i-1 = rural part of
    polygon i (1-based), 2i = urban part. Returns labels, {key: polygon index} for polygons owning no
    cell (to hand their counts to a neighbour), and diagnostics."""
    from pipeline import cells as C
    u = units.reset_index(drop=True)
    n = len(u)
    lab = C.rasterize_labels(cells, u.geometry, np.arange(1, n + 1, dtype=np.uint32))
    lab, info = C.fill_unlabelled(cells, lab)
    owned = np.bincount(lab, minlength=n + 1)[1:] > 0
    moved = {}
    if (~owned).any():
        rp = u.geometry[~owned].representative_point()
        tgt = C.nearest_label(cells, lab, rp.x.to_numpy(), rp.y.to_numpy())
        moved = {k: u.key.iloc[int(t) - 1] for k, t in zip(u.key[~owned], tgt)}
    share = u.key.map(upop).fillna(0.0).clip(0, 1).to_numpy()
    pop = cells.pop
    tot = np.bincount(lab, weights=pop, minlength=n + 1)
    thr = np.concatenate([[0.0], share * tot[1:]])        # urban grid people wanted per polygon
    # densest cells first inside each polygon
    key = lab.astype(np.float64) * 1e5
    key += 99_999.0 - np.minimum(pop, 99_998.0)
    order = np.argsort(key)
    del key
    slab = lab[order]
    cs = np.cumsum(pop[order], dtype=np.float64)
    start = np.searchsorted(slab, np.arange(n + 2, dtype=np.uint32), side="left")
    gbase = np.concatenate([[0.0], cs])[start]            # cumulative people before each polygon
    cs -= gbase[slab]
    cs -= pop[order]                                      # grid people in denser cells of the polygon
    urb = cs < thr[slab]
    urb &= slab > 0
    del cs
    is_u = np.zeros(len(lab), bool)
    is_u[order[urb]] = True
    del order, urb, slab
    out = np.where(lab > 0, 2 * lab.astype(np.int64) - 1 + is_u, 0).astype(np.uint32)
    info["urban_cells"] = int(is_u.sum())
    info["urban_grid_pop"] = float(pop[is_u].sum())
    return out, moved, info


def village_labels(cells, lab: np.ndarray, pts: pd.DataFrame, chunk: int = 4_000_000) -> np.ndarray:
    """Fine label of each rural-part cell: 1 + row of the nearest inhabited village point (0 elsewhere)."""
    from scipy.spatial import cKDTree
    t = cells.transform
    k = np.cos(np.radians(22.0))
    tree = cKDTree(np.column_stack([pts.lon.to_numpy(np.float64) * k, pts.lat.to_numpy(np.float64)]))
    out = np.zeros(len(lab), dtype=np.uint32)
    rural = np.flatnonzero((lab % 2 == 1) & (lab > 0))
    W = cells.shape[1]
    for i in range(0, len(rural), chunk):
        r = rural[i:i + chunk]
        idx = cells.idx[r]
        x = t.c + (idx % W + 0.5) * t.a
        y = t.f + (idx // W + 0.5) * t.e
        _, j = tree.query(np.column_stack([x * k, y]), workers=2)
        out[r] = (j + 1).astype(np.uint32)
    return out


def village_table(have: set[str]) -> pd.DataFrame:
    """Inhabited census villages: point, unit key, 2011 population and ST share (SHRUG shrid ST share).

    Census village codes are unique nationally; the point layer carries post-2011 state and district
    codes in places (Telangana, Andhra Pradesh, new districts), so villages are joined to the SHRUG
    key by village code alone and take the 2011 sub-district from it. Villages the key lacks (3.5%)
    take the sub-district and ST share of the nearest joined village."""
    from scipy.spatial import cKDTree
    v = pd.read_parquet(RAW / "fine" / "census_villages_pc11_points.parquet")
    v = v[v.pop2011 > 0].reset_index(drop=True)
    key = pd.read_csv(RAW / "fine" / "shrug_pc11r_shrid_key.tab.gz", sep="\t", dtype=str,
                      usecols=["shrid2", "pc11_district_id", "pc11_subdistrict_id", "pc11_village_id"])
    key = key.drop_duplicates("pc11_village_id")
    pca = pd.read_parquet(RAW / "fine" / "shrug_pc11_pca_shrid_st_sc.parquet").set_index("shrid2")
    st_share = (pca.pc11_pca_p_st / pca.pc11_pca_tot_p.where(pca.pc11_pca_tot_p > 0)).clip(0, 1)
    key["st_share"] = key.shrid2.map(st_share)
    key["key"] = (key.pc11_district_id.str.zfill(3) + "_" + key.pc11_subdistrict_id.str.zfill(5)).replace(MERGE)
    k = key.set_index(key.pc11_village_id.str.zfill(6))
    vid = v.vil.str.zfill(6)
    v["key"] = vid.map(k.key)
    v["st_share"] = vid.map(k.st_share)
    ok = v.key.notna() & v.st_share.notna()
    if (~ok).any():
        c = np.cos(np.radians(22.0))
        t = cKDTree(np.column_stack([v.lon[ok].to_numpy(np.float64) * c, v.lat[ok].to_numpy(np.float64)]))
        _, j = t.query(np.column_stack([v.lon[~ok].to_numpy(np.float64) * c, v.lat[~ok].to_numpy(np.float64)]))
        src = v[ok].iloc[j]
        v.loc[~ok, "key"] = src.key.to_numpy()
        v.loc[~ok, "st_share"] = src.st_share.to_numpy()
    v.attrs["joined"] = float(ok.mean())
    return v


def fine_weights(v: pd.DataFrame, counts: pd.DataFrame, rural_st_share: pd.Series) -> tuple[pd.DataFrame, dict]:
    """Placement weights per village: each Scheduled Tribe leaf of the village's rural part by the
    village's ST population (split by the part's tribe mix); the rest ('*', which only sets each
    village's total) by its non-ST population. Every other group fills villages up to their share
    of the part's people (pipeline.build.refine_fine)."""
    info = {"villages": int(len(v)), "villages_joined_to_shrug": v.attrs.get("joined")}
    sts = v.st_share.fillna(v.key.map(rural_st_share)).fillna(0.0)
    v = v.assign(st_pop=v.pop2011 * sts, sub=np.arange(1, len(v) + 1))
    tr = counts[(counts.basis == "official_category") & counts.unit_id.str.endswith("|R")].copy()
    tr["key"] = tr.unit_id.str[:-2]
    tr["s"] = tr["count"] / tr.groupby("key")["count"].transform("sum")
    w = v[v.st_pop > 0][["sub", "key", "st_pop"]].merge(tr[["key", "group_id", "s"]], on="key")
    w["count"] = w.st_pop * w.s
    placed = w.groupby("sub")["count"].sum()
    rest = v.set_index("sub").pop2011.astype(float) - placed.reindex(v["sub"]).fillna(0.0).to_numpy()
    star = pd.DataFrame({"sub": v["sub"].to_numpy(), "group_id": "*", "count": rest.clip(lower=0).to_numpy()})
    fc = pd.concat([w[["sub", "group_id", "count"]], star], ignore_index=True)
    fc["sub"] = fc["sub"].astype(np.int64)
    fc["group_id"] = fc.group_id.astype("category")
    info["st_weight"] = float(w["count"].sum())
    info["fine_weight_rows"] = int(len(fc))
    return fc[fc["count"] > 0].reset_index(drop=True), info


def run():
    from pipeline import cells as C
    from pipeline.build import AdapterResult
    xw = crosswalk()
    det, hdr = read_c16()
    pca = read_pca()
    units = read_units()
    have = set(units.key)
    names = det.drop_duplicates("key").set_index("key").area.str.strip()
    lang_rows, pc, info = part_units(det, pca, have)
    st_pop = pc.groupby("key").st_pop.sum()

    # Mother tongue -> leaf (state override first).
    lut = leaf_lookup(xw)
    keys = lang_rows[["st", "code"]].drop_duplicates()
    miss, rows = [], []
    for s_, c_ in keys.itertuples(index=False):
        v = lut.get((s_, c_)) or lut.get((None, c_))
        if v is None:
            miss.append(c_)
        else:
            rows.append((s_, c_, v[0], v[1]))
    if miss:
        raise ValueError(f"crosswalk.csv lacks mother tongue codes {sorted(set(miss))[:20]}")
    m = pd.DataFrame(rows, columns=["st", "code", "group_id", "confidence"])
    lang = lang_rows.merge(m, on=["st", "code"]).groupby(["key", "group_id"], as_index=False).agg(
        count=("total", "sum"), confidence=("confidence", "first"))
    lang = lang[lang["count"] > 0]

    # Named Scheduled Tribes by district -> unit parts by ST population (R16).
    a11 = read_a11()
    ts = tribe_shares(xw)
    nomap = [(s_, c_, n_) for s_, c_, n_ in zip(a11.st, a11.stcode, a11.stname) if (s_, c_) not in ts]
    if nomap:
        raise ValueError(f"crosswalk.csv lacks tribes {nomap[:10]}")
    a11["group_id"] = [ts[(s_, c_)][0] for s_, c_ in zip(a11.st, a11.stcode)]
    a11["basis"] = [ts[(s_, c_)][1] for s_, c_ in zip(a11.st, a11.stcode)]
    a11["confidence"] = [ts[(s_, c_)][2] for s_, c_ in zip(a11.st, a11.stcode)]
    a11["also"] = [tuple(ts[(s_, c_)][3]) for s_, c_ in zip(a11.st, a11.stcode)]
    kept = a11[a11.basis != "official_category"]
    info["st_kept_with_language"] = int(kept.P.sum())
    tribes = a11[(a11.basis == "official_category") & (a11.P > 0)]
    counts, rinfo = r16(lang, tribes, st_pop)
    info.update(rinfo)

    # Cells: sub-district polygon, then its rural or urban part.
    cells = C.load_cells("IND")
    upop = det.groupby("key").urban.sum() / det.groupby("key").total.sum()
    upop = upop.reindex(units.key).fillna(1.0)          # dt_99999 polygons: statutory towns only
    units = units[units.key.isin({k[:-2] for k in counts.unit_id})].reset_index(drop=True)
    lab, moved, linfo = labels_by_part(units, upop, cells)
    info.update(linfo)
    # polygons without a cell hand their counts to the polygon at their representative point
    if moved:
        counts["unit_id"] = [moved.get(k[:-2], k[:-2]) + k[-2:] for k in counts.unit_id]
        info["polygons_without_cells"] = moved
    ukey = units.reset_index(drop=True).key
    allkeys = pd.DataFrame({"label": np.arange(1, 2 * len(ukey) + 1, dtype=np.uint32),
                            "unit_id": [f"{k}|{p}" for k in ukey for p in "RU"]})
    owned = np.bincount(lab, minlength=2 * len(ukey) + 1)[1:] > 0
    # a part without cells (a sub-district of one cell, or no grid town) gives its counts to the other part
    sib = {}
    for uid, o in zip(allkeys.unit_id, owned):
        if not o:
            other = uid[:-1] + ("U" if uid.endswith("R") else "R")
            sib[uid] = other
    counts["unit_id"] = counts.unit_id.map(lambda k: sib.get(k, k))
    info["parts_without_cells"] = len(sib)
    counts = counts.groupby(["unit_id", "group_id"], as_index=False).agg(
        count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    source_pop = counts.groupby("unit_id")["count"].sum()
    lu = allkeys[allkeys.unit_id.isin(source_pop.index) | owned].copy()
    lost = sorted(set(source_pop.index) - set(lu.unit_id))
    if lost:
        raise ValueError(f"counts for units without cells: {lost[:10]}")
    lu["name"] = [names.get(k[:-2], k[:-2]) + (" (urban)" if k.endswith("U") else " (rural)") for k in lu.unit_id]
    lu["admin_level"] = 3
    lu["source_pop"] = lu.unit_id.map(source_pop).fillna(0.0)
    lu["rescale_group"] = lu.unit_id.str[:-2]
    info["polygons_without_counts"] = sorted(have - {k[:-2] for k in source_pop.index})

    # Villages inside rural parts (placement only).
    vt = village_table(have)
    fine_lab = village_labels(cells, lab, vt)
    del cells
    rss = pc[pc.key.str.endswith("|R")].set_index("key")
    rural_st = (rss.st_pop / rss.tot.where(rss.tot > 0)).rename(lambda k: k[:-2])
    fc, finfo = fine_weights(vt, counts, rural_st)
    info.update(finfo)
    meta = {"sources": ["Census of India 2011 C-16 (sub-district, rural/urban)", "A-11 Appendix (district ST)",
                        "PCA 2011 (sub-district ST, rural/urban)", "SHRUG 2.0 sub-district polygons (pc11)",
                        "SHRUG 2.0 PCA by shrid (ST) and census 2011 village points (placement inside rural parts)"], **info}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         labels=lab, label_units=lu.reset_index(drop=True), meta=meta,
                         fine_labels=fine_lab, fine_counts=fc)


def r16(lang: pd.DataFrame, tribes: pd.DataFrame, st_pop: pd.Series) -> tuple[pd.DataFrame, dict]:
    """Assign named tribes first, subtract them from their own language, then pro rata (R16)."""
    info = {"st_named": float(tribes.P.sum()), "st_from_own_language": 0.0, "st_pro_rata": 0.0, "st_overflow": 0.0}
    L = {k: g.set_index("group_id")["count"].astype(float).to_dict() for k, g in lang.groupby("key")}
    conf = {(k, g): c for k, g, c in zip(lang.key, lang.group_id, lang.confidence)}
    by_dt: dict[str, list[str]] = {}
    for k in L:
        by_dt.setdefault(k.split("_")[0], []).append(k)
    out = []
    missing_dt = {}
    tb_by_dt = {dt: list(tb[["group_id", "also", "P", "confidence"]].itertuples(index=False)) for dt, tb in tribes.groupby("dt")}
    for dt, tb in tb_by_dt.items():
        units = by_dt.get(dt)
        if not units:
            missing_dt[dt] = float(sum(r.P for r in tb))
            continue
        w = st_pop.reindex(units).fillna(0).to_numpy(dtype=float)
        if w.sum() <= 0:
            w = np.array([sum(L[u].values()) for u in units])
        w = w / w.sum()
        for u, sh in zip(units, w):
            if sh <= 0:
                continue
            lu = L[u]
            excess = 0.0
            for g, also, P, c in sorted(tb, key=lambda r: -r.P):
                t = P * sh
                own = [g] + [a for a in also if a != g]
                avail = sum(lu.get(l, 0.0) for l in own)
                take = min(t, avail)
                if take > 0:
                    for l in own:
                        v = lu.get(l, 0.0)
                        if v > 0:
                            tl = take * v / avail
                            lu[l] = v - tl
                            out.append((u, l, tl, "official_category", c))
                info["st_from_own_language"] += take
                if t > take:
                    out.append((u, g, t - take, "official_category", c))
                    excess += t - take
            if excess > 0:
                rest = sum(lu.values())
                f = max(0.0, 1 - excess / rest) if rest > 0 else 0.0
                if rest < excess:
                    info["st_overflow"] += excess - rest
                for l in lu:
                    lu[l] *= f
                info["st_pro_rata"] += min(excess, rest)
    for u, lu in L.items():
        for g, v in lu.items():
            if v > 0:
                out.append((u, g, v, "language", conf[(u, g)]))
    info["st_districts_without_units"] = missing_dt
    c = pd.DataFrame(out, columns=["unit_id", "group_id", "count", "basis", "confidence"])
    # Tribe rows first so a unit+group present under both bases is labelled by the tribe table.
    c["o"] = (c.basis != "official_category").astype(int)
    c = c.sort_values(["unit_id", "group_id", "o"]).groupby(["unit_id", "group_id"], as_index=False).agg(
        count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
    return c, info
