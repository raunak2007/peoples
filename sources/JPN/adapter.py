"""Japan: 2025 Census (令和7年国勢調査) table 49-1, population by nationality, by municipality.

Tier 3 proxy (brief section 5, MILESTONE_0 R4-R6, DECISIONS D-011):
- Japanese nationals are the national majority leaf eas.japanese (basis residual). The census
  has no ethnic question, so naturalised citizens, Ainu and Ryukyuans are inside it (rule 8:
  Ryukyuan is not created from the Okinawa total).
- Japanese/foreign "not stated" goes to unk.unspecified (rule 7).
- Foreign nationals in 24 named categories per municipality get their origin country's mix
  (pipeline.origin.origin_mix, which applies taxonomy/diaspora_overrides.csv: Nikkei Brazilians
  and Peruvians). 韓国、朝鮮 maps directly to Korean. 中国 is split China/Taiwan with the ISA
  end-2025 national ratio. "その他" is spread over the remaining ~170 nationalities and the
  stateless/unknown by the census national detail table 55 (two-level method, mix_level national).
Crosswalk rows whose note starts "origin:XXX" are expanded at run time; their group_id is the
fallback leaf used only if neither a build of XXX nor EPR shares exist.
Boundaries: MLIT National Land Numerical Information N03 (1 January 2025), dissolved by
municipality code (designated-city wards separate), matching the census codes one to one.
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "jpn"
ISO3 = "JPN"
SOURCE_ID = "JPN"
YEAR = 2025
DROP_CODES = {"01695", "01696", "01697", "01698", "01699", "01700"}  # Northern Territories villages (no census counts)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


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


def census_table() -> pd.DataFrame:
    hdr = pd.read_excel(RAW / "census2025_t49-1.xlsx", header=None, skiprows=6, nrows=1).iloc[0].tolist()
    d = pd.read_excel(RAW / "census2025_t49-1.xlsx", header=None, skiprows=10)
    d.columns = ["sex", "level", "pref", "area"] + hdr[4:]
    d = d[(d["sex"] == "0_総数") & ~d["level"].astype(str).isin(["a", "1"])].copy()
    d["unit_id"] = d["area"].str.split("_").str[0]
    d["name"] = d["area"].str.split("_", n=1).str[1]
    d["pref"] = d["pref"].str.split("_").str[0]
    return d


def run():
    from pipeline.build import AdapterResult
    d = census_table()
    xw, how = expand(crosswalk(), ISO3)
    cats = [c for c in d.columns if c not in ("sex", "level", "pref", "area", "unit_id", "name", "0_総数", "1_外国人")]
    missing = set(cats) - set(xw.source_code)
    if missing:
        raise ValueError(f"crosswalk.csv lacks {sorted(missing)}")
    long = d.melt(id_vars=["unit_id"], value_vars=cats, var_name="source_code", value_name="n")
    long["n"] = pd.to_numeric(long["n"], errors="coerce").fillna(0)
    long = long[long.n > 0]
    c = long.merge(xw, on="source_code")
    c["count"] = c.n * c.share
    c["source_id"] = SOURCE_ID
    c["year"] = YEAR
    counts = c[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]]

    tot = pd.to_numeric(d.set_index("unit_id")["0_総数"], errors="coerce")
    chk = d.set_index("unit_id")[cats].apply(pd.to_numeric, errors="coerce").fillna(0).sum(axis=1)
    bad = (chk - tot).abs() > 0.5
    if bad.any():
        raise ValueError(f"categories do not sum to the total in {int(bad.sum())} units")

    u = gpd.read_parquet(RAW / "n03_2025_municipalities.parquet")
    u = u[~u.code.isin(DROP_CODES) & u.code.isin(d.unit_id)].rename(columns={"code": "unit_id"})
    u = u.merge(d[["unit_id", "name", "pref"]], on="unit_id")
    u["admin_level"] = 2
    u["source_pop"] = u.unit_id.map(tot).astype(float)
    u["rescale_group"] = "P" + u["pref"]
    units = gpd.GeoDataFrame(u[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], crs=4326)
    meta = {"sources": ["Statistics Bureau of Japan, 2025 Census basic tabulation, tables 49-1 and 55",
                        "Immigration Services Agency, foreign residents end-2025 (Taiwan share, Nikkei overrides)",
                        "MLIT N03 administrative areas 2025-01-01"],
            "unit_level": "municipality (1,892 incl. designated-city wards)", "mix_level": "national (その他 only)",
            "origin_mix_source": how,
            "origins_without_build": sorted(k for k, v in how.items() if v != "build_or_override")}
    return AdapterResult(counts=counts, units=units, meta=meta)
