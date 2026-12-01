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

Units are the 5,9xx Census 2011 sub-districts (SHRUG open polygons, census codes). Statutory towns
outside every sub-district ("Area not under any Sub-district", code 99999) have no polygon in West
Bengal, Tripura and Uttara Kannada; their counts are spread over the district's sub-districts in
proportion to each sub-district's urban population. In Shajapur district C-16 reports sub-districts
03518-03522 inside 03523 (Kalapipal), so those polygons are merged.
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
        d = pd.read_excel(f, header=None, skiprows=6, dtype=str).iloc[:, [1, 2, 3, 4, 5, 7, 13]]
        d.columns = ["st", "dt", "sd", "area", "code", "total", "urban"]
        d = d[d.code.str.fullmatch(r"\d{6}", na=False) & (d.dt != "000") & (d.sd != "00000")]
        parts.append(d)
    d = pd.concat(parts, ignore_index=True)
    d["total"] = d.total.astype(np.int64)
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
    p = pd.read_excel(RAW / "pca" / "2011-IndiaStateDistSbDist-0000.xlsx", dtype={"State": str, "District": str, "Subdistt": str})
    p = p[(p.Level == "SUB-DISTRICT") & (p.TRU == "Total")]
    p = p.assign(key=(p.District + "_" + p.Subdistt).replace(MERGE))
    return p.groupby("key", as_index=False).agg(tot=("TOT_P", "sum"), st_pop=("P_ST", "sum"))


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


def run():
    from pipeline.build import AdapterResult
    xw = crosswalk()
    det, hdr = read_c16()
    pca = read_pca().set_index("key")
    units = read_units()
    have = set(units.key)

    # Urban population per unit (from the language header rows) weights the spread of dt_99999 towns.
    urban = hdr.groupby("key").urban.sum()
    names = det.drop_duplicates("key").set_index("key").area.str.strip()
    det = det[["key", "st", "code", "total"]].copy()
    det["total"] = det.total.astype(float)
    det, info = redistribute(det, ["total"], urban, have)
    pcad, _ = redistribute(pca.reset_index()[["key", "tot", "st_pop"]].astype({"tot": float, "st_pop": float}),
                           ["tot", "st_pop"], urban, have)
    st_pop = pcad.groupby("key").st_pop.sum()

    # Mother tongue -> leaf (state override first).
    lut = leaf_lookup(xw)
    keys = det[["st", "code"]].drop_duplicates()
    miss = []
    rows = []
    for s, c in keys.itertuples(index=False):
        v = lut.get((s, c)) or lut.get((None, c))
        if v is None:
            miss.append(c)
        else:
            rows.append((s, c, v[0], v[1]))
    if miss:
        raise ValueError(f"crosswalk.csv lacks mother tongue codes {sorted(set(miss))[:20]}")
    m = pd.DataFrame(rows, columns=["st", "code", "group_id", "confidence"])
    lang = det.merge(m, on=["st", "code"]).groupby(["key", "group_id"], as_index=False).agg(
        count=("total", "sum"), confidence=("confidence", "first"))
    lang = lang[lang["count"] > 0]
    source_pop = lang.groupby("key")["count"].sum()

    # Named Scheduled Tribes by district.
    a11 = read_a11()
    ts = tribe_shares(xw)
    nomap = [(s, c, n) for s, c, n in zip(a11.st, a11.stcode, a11.stname) if (s, c) not in ts]
    if nomap:
        raise ValueError(f"crosswalk.csv lacks tribes {nomap[:10]}")
    a11["group_id"] = [ts[(s, c)][0] for s, c in zip(a11.st, a11.stcode)]
    a11["basis"] = [ts[(s, c)][1] for s, c in zip(a11.st, a11.stcode)]
    a11["confidence"] = [ts[(s, c)][2] for s, c in zip(a11.st, a11.stcode)]
    a11["also"] = [tuple(ts[(s, c)][3]) for s, c in zip(a11.st, a11.stcode)]
    kept = a11[a11.basis != "official_category"]
    info["st_kept_with_language"] = int(kept.P.sum())
    tribes = a11[(a11.basis == "official_category") & (a11.P > 0)]

    counts, rinfo = r16(lang, tribes, st_pop)
    info.update(rinfo)
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR

    units = units[units.key.isin(source_pop.index)].rename(columns={"key": "unit_id"})
    info["polygons_without_counts"] = sorted(have - set(source_pop.index))
    units["name"] = units.unit_id.map(names).fillna(units.unit_id)
    units["admin_level"] = 3
    units["source_pop"] = units.unit_id.map(source_pop).fillna(0)
    meta = {"sources": ["Census of India 2011 C-16 (sub-district)", "A-11 Appendix (district ST)", "PCA 2011 (sub-district ST)",
                        "SHRUG 2.0 sub-district polygons (pc11)"], **info}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units[["unit_id", "name", "admin_level", "source_pop", "geometry"]], meta=meta)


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
