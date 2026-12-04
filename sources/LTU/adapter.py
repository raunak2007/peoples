"""Lithuania: Census 2021 ethnicity by municipality and eldership, raked to the 2025 register
(city detail, Dec 2026). Before: national targets only (Tier 4 homeland model).

Sources (Statistics Lithuania / State Data Agency, census of 1 Jan 2021):
- SDMX API (osp-rs.stat.gov.lt) S3R778_GBS010301: 60 municipalities x 7 groups (Lithuanian, Polish,
  Russian, Belarusian, Ukrainian, other, not indicated); S3R778_GBS010504: the 115 elderships
  (seniūnijos) of Vilnius county x the same 7 groups (Vilnius city's 21, the Vilnius, Šalčininkai,
  Trakai, Švenčionys, Širvintos, Elektrėnai and Ukmergė districts); S3R778_GBS010503: 60
  ethnicities nationally (splits "other": Jews, Tatars, Roma, Germans, Latvians ...).
- LT-Data ArcGIS layer CENSUS2021_SEN_GYV_SAV: 558 elderships / city municipalities with polygons,
  population and Lithuanian / other ethnicity (NAC_LT, NAC_OTH).

Counting units: the 60 municipalities. Their census counts are raked (IPF) to the national shares
of `national_targets.csv` (State Data Agency register, 1 Jan 2025: the cited totals of the map,
with the post-2022 Ukrainian and Belarusian arrivals), keeping each municipality's population; the
register's "other or not stated" (2.18%) is matched by census other + not indicated together.

Placement inside each municipality (`refine_fine`, after the overlays): the elderships. In Vilnius
county by the eldership x 7-group table (Poles in Vilnius district's and Vilnius city's
elderships, Russians in Naujoji Vilnia ...). Elsewhere Lithuanians follow NAC_LT and every other
group NAC_OTH (Russians in Klaipėda, Poles near Druskininkai and Varėna ...); not indicated
follows the population.
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "ltu" / "fine"
ISO3 = "LTU"
SOURCE_ID = "LTU"
YEAR = 2021
CATS = ["LT", "PL", "RU", "BY", "UA", "OTH", "XXX"]
TARGET = {"eeu.lithuanian": "LT", "eeu.polish": "PL", "eeu.russian": "RU", "eeu.belarusian": "BY",
          "eeu.ukrainian": "UA", "unk.no_response": "OX"}       # OX = other + not indicated


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def municipalities() -> pd.DataFrame:
    d = pd.read_csv(RAW / "osp_S3R778_GBS010301_2021.csv", dtype={"SavivaldybesM1411": str})
    d = d[d.SavivaldybesM1411.str.fullmatch(r"\d{2}") & (d.SavivaldybesM1411.astype(str) >= "11")]
    d = d.set_index("SavivaldybesM1411")
    if len(d) != 60 or d.TOT.sum() != 2810761 or (d[CATS].sum(axis=1) - d.TOT).abs().max() > 50:   # cells are perturbed by a few people
        raise ValueError("unexpected municipal table")
    return d


def rake(m: pd.DataFrame, iters: int = 200) -> tuple[pd.DataFrame, dict]:
    """IPF of municipality x {LT, PL, RU, BY, UA, OX} to the register's national shares, rows kept;
    OX is then split into OTH and XXX in each municipality's census proportion."""
    t = pd.read_csv(HERE / "national_targets.csv")
    share = t.set_index("group_id")["share"].rename(index=TARGET)
    X = m[["LT", "PL", "RU", "BY", "UA"]].astype(float).assign(OX=m.OTH + m.XXX)
    col = share.reindex(X.columns).to_numpy() / share.sum() * m.TOT.sum()
    A = X.to_numpy().copy()
    for _ in range(iters):
        A *= (col / A.sum(axis=0))[None, :]
        A *= (m.TOT.to_numpy() / A.sum(axis=1))[:, None]
    out = pd.DataFrame(A, index=m.index, columns=X.columns)
    ox = (m.OTH + m.XXX).replace(0, np.nan)
    out["OTH"] = (out.OX * m.OTH / ox).fillna(0.0)
    out["XXX"] = (out.OX * m.XXX / ox).fillna(out.OX)
    f = out[CATS].sum() / m[CATS].sum()
    return out[CATS], {"raking_factor": {k: round(float(v), 3) for k, v in f.items()},
                       "ipf_col_err": float(np.abs(A.sum(axis=0) - col).max())}


def to_groups(long: pd.DataFrame) -> pd.DataFrame:
    m = long.merge(crosswalk(), on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk lacks {sorted(m[m.group_id.isna()].source_code.unique())}")
    m["count"] = m.n * m.share
    return m


def elderships() -> gpd.GeoDataFrame:
    g = gpd.read_file(RAW / "census2021_seniunijos_nac_bcountry.gpkg")
    g = g[(g.tipas != "WATER") & (g.POP > 0)].reset_index(drop=True)
    g["geometry"] = g.geometry.make_valid()
    g["SAV_KODAS"] = g.SAV_KODAS.astype(str).str.zfill(2)
    return g


def fine_table(g: gpd.GeoDataFrame) -> tuple[pd.DataFrame, dict]:
    """Eldership (row of g) x category placement weights."""
    v = pd.read_csv(RAW / "osp_S3R778_GBS010504_2021.csv", dtype={"GBS_vilniaus": str})
    v["sav"] = v.GBS_vilniaus.where(v.GBS_vilniaus.str.len() == 2).ffill()   # rows follow their municipality
    v = v[v.GBS_vilniaus.str.len() == 4].copy()
    key = g.SAV_KODAS + "|" + g.PAV_unit.str.strip()
    v["row"] = (v.sav + "|" + v.name.str.strip()).map(pd.Series(g.index, index=key))
    for i in v.index[v.row.isna()]:          # e.g. "Švenčionių miesto sen." = layer "Švenčionių sen."
        cand = g[(g.SAV_KODAS == v.at[i, "sav"]) & (g.POP == float(v.at[i, "TOT"])) & ~g.index.isin(v.row.dropna())]
        if len(cand) == 1:
            v.at[i, "row"] = cand.index[0]
    W = pd.DataFrame(0.0, index=g.index, columns=CATS)
    W["LT"] = g.NAC_LT.fillna(0).to_numpy()
    for c in ["PL", "RU", "BY", "UA", "OTH"]:
        W[c] = g.NAC_OTH.fillna(0).to_numpy()
    W["XXX"] = g.POP.to_numpy()
    hit = v[v.row.notna()]
    W.loc[hit.row.astype(int), CATS] = hit[CATS].to_numpy(dtype=float)
    vil = set(v.sav)
    info = {"vilnius_county_elderships_matched": int(len(hit)), "unmatched": v[v.row.isna()].name.tolist(),
            "vilnius_county_munis": sorted(vil)}
    return W, info


def run():
    from pipeline.build import AdapterResult
    from pipeline.finesplit import polygon_fine_labels
    m = municipalities()
    r, rinfo = rake(m)
    long = r.reset_index().melt(id_vars="SavivaldybesM1411", var_name="source_code", value_name="n").rename(columns={"SavivaldybesM1411": "area"})
    c = to_groups(long[long.n > 0])
    counts = c.rename(columns={"area": "unit_id"})[["unit_id", "group_id", "count", "basis", "confidence"]].copy()
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    g = elderships()
    u = g.dissolve(by="SAV_KODAS", as_index=False)[["SAV_KODAS", "geometry"]]
    u["unit_id"] = u.SAV_KODAS
    u["name"] = u.unit_id.map(m["name"])
    u["admin_level"] = 2
    u["source_pop"] = u.unit_id.map(m["TOT"])
    if u.name.isna().any():
        raise ValueError("municipality without table row")
    units = u[["unit_id", "name", "admin_level", "source_pop", "geometry"]]
    flab, finfo = polygon_fine_labels(ISO3, g.geometry)
    W, winfo = fine_table(g)
    wl = W.reset_index().melt(id_vars="index", var_name="source_code", value_name="n").rename(columns={"index": "area"})
    f = to_groups(wl[wl.n > 0])
    fine_counts = pd.DataFrame({"sub": f.area.to_numpy() + 1, "group_id": f.group_id.to_numpy(), "count": f["count"].to_numpy()})
    fine_counts = fine_counts.groupby(["sub", "group_id"], as_index=False)["count"].sum()
    meta = {"sources": ["Statistics Lithuania census 2021 (SDMX S3R778_GBS010301, _GBS010504, _GBS010503)",
                        "LT-Data CENSUS2021_SEN_GYV_SAV (eldership polygons, Lithuanian / other)",
                        "national_targets.csv (State Data Agency register 2025) for the national totals"],
            "unit_level": "municipality (60)", "fine_level": "eldership (553 populated), refine_fine after overlays",
            "raking": rinfo, "fine": winfo, "fine_labels": finfo, "source_total": int(m.TOT.sum())}
    return AdapterResult(counts=counts, units=units, meta=meta, fine_labels=flab, fine_counts=fine_counts)
