"""Saudi Arabia: Census 2022 (GASTAT), Saudi and non-Saudi population by region (13 regions), with
non-Saudis by country of citizenship from the census's national citizenship tables (Arab,
non-Arab Asian, sub-Saharan African and European nationals).

GASTAT's own portals are not reachable from here; the tables were taken from the Gulf Labour
Markets and Migration (GLMM) database, which reproduces them with "Source: GAStat, Saudi Arabia
census 2022" (mirror). Two-level method (D-011): the region gives the non-Saudi total, the national
tables give the nationality mix. Nationalities are converted with origin_mix (basis citizenship).
Regions are large, so counts are placed inside each region with the regional model
(model_regions, D-020): Saudis by GREG homelands; foreign nationals, who have no homeland there,
mostly by the urban share of the region's composition.
Boundaries: geoBoundaries gbOpen SAU ADM1 (13 regions).
"""
from __future__ import annotations

import io
import re
from functools import lru_cache
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "sau"
ISO3 = "SAU"
CIT_PAGES = {"glmm_10430.html": "Arab", "glmm_11033.html": "non-Arab Asian", "glmm_10249.html": "sub-Saharan African",
             "glmm_11031.html": "European"}
REGION = {"Riyadh": "Riyadh Region", "Makkah Al Mukarramah": "Makkah Region", "Eastern Region": "Eastern Region",
          "Al Madinah Al Munawwarah": "Al Madinah Region", "Aseer": "'Asir Region", "Jazan": "Jazan Region",
          "Al Qaseem": "Al-Qassim Region", "Tabuk": "Tabuk Region", "Hail": "Hayel Region", "Al Jawf": "Al Jawf Region",
          "Najran": "Najran Region", "Northern Borders": "Northern Borders Region", "Al Bahah": "Al Bahah Region"}


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def _table(name: str) -> pd.DataFrame:
    s = (RAW / name).read_text(encoding="utf-8", errors="ignore")
    t = [x for x in pd.read_html(io.StringIO(s)) if "Cookie" not in x.columns][0]
    t = t.iloc[1:, [0, 3]].copy()
    t.columns = ["name", "total"]
    t["total"] = pd.to_numeric(t.total, errors="coerce")
    return t.dropna(subset=["name"])


@lru_cache(maxsize=1)
def _leaves() -> frozenset:
    from pipeline.build import leaf_table
    lt = leaf_table()
    return frozenset(lt.index[lt["leaf"]])


def origin_shares(origin: str, dest: str) -> tuple[dict | None, str]:
    """Origin country's ethnic mix: its own build (with diaspora overrides), else EPR 2021 shares."""
    from pipeline.model_tier4 import epr_targets
    from pipeline.origin import origin_mix
    leaves = _leaves()
    ok = lambda m: {g: s for g, s in m.items() if g in leaves}
    m = origin_mix(origin, destination=dest)
    if m:
        m = ok(m)
        if m:
            t = sum(m.values())
            return {g: s / t for g, s in m.items()}, "build_or_override"
    e = ok(epr_targets().get(origin, {}))
    if e and sum(e.values()) > 0:
        t = sum(e.values())
        return {g: s / t for g, s in e.items()}, "epr2021"
    return None, "fallback_leaf"


def expand(xw: pd.DataFrame, dest: str) -> tuple[pd.DataFrame, dict]:
    """Crosswalk rows -> (source_code, group_id, share, basis, confidence), origin rows expanded."""
    rows, how = [], {}
    for r in xw.itertuples(index=False):
        m = re.match(r"origin:([A-Z]{3})", r.note)
        if not m:
            rows.append((r.source_code, r.group_id, r.share, r.basis, r.confidence))
            continue
        mix, h = origin_shares(m.group(1), dest)
        how[m.group(1)] = h
        if mix is None:
            mix = {r.group_id: 1.0}
        for g, s in mix.items():
            rows.append((r.source_code, g, r.share * s, r.basis, r.confidence))
    return pd.DataFrame(rows, columns=["source_code", "group_id", "share", "basis", "confidence"]), how


def citizenship() -> pd.Series:
    iso = pd.read_csv(HERE / "nationality_iso3.csv").set_index("name").iso3
    parts = []
    for f in CIT_PAGES:
        t = _table(f)
        t = t[t.name.isin(iso.index)]          # drops subtotal, total and "Other" rows
        parts.append(t)
    s = pd.concat(parts).groupby("name").total.sum()
    return s[s > 0]


def run():
    from pipeline.model_tier4 import model_regions
    reg = _table("glmm_9681.html").rename(columns={"total": "x"})
    s = (RAW / "glmm_9681.html").read_text(encoding="utf-8", errors="ignore")
    r = [x for x in pd.read_html(io.StringIO(s)) if "Cookie" not in x.columns][0].iloc[1:]
    r.columns = ["region", "saudi", "nonsaudi", "total"]
    r = r[r.region != "Total"].copy()
    for c in ("saudi", "nonsaudi", "total"):
        r[c] = pd.to_numeric(r[c])
    cit = citizenship()
    ns_total = r.nonsaudi.sum()
    shares = cit / ns_total
    other = 1 - shares.sum()
    if other < -1e-6:
        raise ValueError("citizenship tables exceed the non-Saudi total")
    shares["Other"] = max(other, 0.0)
    xw, how = expand(crosswalk(), ISO3)
    long = [pd.DataFrame({"unit_id": r.region, "source_code": "Saudi", "n": r.saudi})]
    for nm, sh in shares.items():
        long.append(pd.DataFrame({"unit_id": r.region, "source_code": f"NS|{nm}", "n": r.nonsaudi * sh}))
    long = pd.concat(long, ignore_index=True)
    c = long.merge(xw, on="source_code", how="left")
    if c.group_id.isna().any():
        raise ValueError(f"crosswalk lacks {sorted(c[c.group_id.isna()].source_code.unique())}")
    c["count"] = c.n * c.share
    c["source_id"] = ISO3
    c["year"] = 2022
    counts = c[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]]
    counts = counts[counts["count"] > 0]
    g = gpd.read_file(RAW / "geoBoundaries-SAU-ADM1.geojson").to_crs(4326)
    inv = {v: k for k, v in REGION.items()}
    g["unit_id"] = g.shapeName.map(inv)
    if g.unit_id.isna().any() or set(g.unit_id) != set(r.region):
        raise ValueError("region names unmatched")
    g["name"] = g.unit_id
    g["admin_level"] = 1
    g["source_pop"] = g.unit_id.map(r.set_index("region").total)
    res = model_regions(ISO3, g[["unit_id", "name", "admin_level", "source_pop", "geometry"]], counts)
    res.meta.update({"sources": ["GASTAT Census 2022 via GLMM database (Saudi/non-Saudi by region; citizenship tables)",
                                 "geoBoundaries SAU ADM1"],
                     "unit_level": "region (13), placed by regional model", "mix_level": "national (non-Saudi citizenship)",
                     "nonsaudi_unpublished_share": round(float(other), 4),
                     "origin_mix_source": how, "origins_without_build": sorted(k for k, v in how.items() if v != "build_or_override")})
    return res
