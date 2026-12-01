"""Taiwan: household registration (Ministry of the Interior, October 2026) by township, with
the Council of Indigenous Peoples' indigenous population by township and people (list of
2026-11-27) and the Ministry of Labor's migrant workers by county and nationality (end 2025).

- Indigenous peoples (16 recognised peoples, "not declared", and Pingpu registered since 2025)
  are counted per township from the register (basis official_category: self-declared status).
- The rest of the registered population is the Han majority, eas.han.unspecified (residual).
  Hoklo/Hakka/Mainlander shares exist only nationally (surveys), so they are not split (rule 8).
- Migrant workers (not in household registration) are counted by county and nationality and
  spread over the county's townships in proportion to registered population (confidence low);
  their nationality is converted with origin_mix (basis citizenship).
- Other foreign residents (students, professionals, unnaturalised spouses; about 0.15 M) have
  no county-by-nationality table here and are not counted separately.
Boundaries: MOI/NLSC township boundaries via the taiwan-atlas npm package (TopoJSON, 368 towns,
TOWNCODE = household-register district code[:8]).
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "twn"
ISO3 = "TWN"
SOURCE_ID = "TWN"
CIP_DATE = "20261127"
PEOPLES = ["阿美族", "泰雅族", "排灣族", "布農族", "魯凱族", "卑南族", "鄒族", "賽夏族", "雅美族", "邵族", "噶瑪蘭族",
           "太魯閣族", "撒奇萊雅族", "賽德克族", "拉阿魯哇族", "卡那卡那富族", "尚未申報"]
COUNTIES = {"新北市", "臺北市", "桃園市", "臺中市", "臺南市", "高雄市", "宜蘭縣", "新竹縣", "苗栗縣", "彰化縣", "南投縣",
            "雲林縣", "嘉義縣", "屏東縣", "臺東縣", "花蓮縣", "澎湖縣", "基隆市", "新竹市", "嘉義市", "金門縣", "連江縣"}
MOL_COLS = {"印尼_數量": "印尼", "馬來西亞_數量": "馬來西亞", "菲律賓_數量": "菲律賓", "泰國_數量": "泰國", "越南_數量": "越南",
            "蒙古_數量": "蒙古", "其他_數量": "其他"}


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


def registered() -> pd.DataFrame:
    rows = []
    for p in sorted(RAW.glob("ris_odrp014_11510_p*.json")):
        rows += json.loads(p.read_text())["responseData"]
    d = pd.DataFrame(rows)
    d["town"] = d.district_code.str[:8]
    d["pop"] = d.people_total.astype(int)
    return d.groupby("town").agg(pop=("pop", "sum"), site=("site_id", "first")).reset_index()


def indigenous() -> pd.DataFrame:
    """Rows (site = county+township name, people, n) for the CIP list of CIP_DATE."""
    d = json.loads((RAW / "cip_110049_001.dat").read_text(encoding="utf-8-sig"))
    r = d[0]["result"] if isinstance(d, list) else d["result"]
    df = pd.DataFrame(r["records"])
    df = df[df.DateListed == CIP_DATE].sort_values("Seq")
    out = {}
    for ident in ("不分平地山地", "平埔原住民"):
        x = df[df["身分"] == ident].copy()
        county, sites = None, []
        for name in x["區域別"]:
            if name in COUNTIES:
                county = name
                sites.append(None)
            elif name in ("合計", "臺灣省", "福建省", "總計"):  # aggregates
                sites.append(None)
            else:
                sites.append(county + name)
        x["site"] = sites
        x = x[x.site.notna()]
        cols = PEOPLES if ident == "不分平地山地" else ["總計"]
        x[cols] = x[cols].apply(pd.to_numeric, errors="coerce").fillna(0)
        out[ident] = x.groupby("site")[cols].sum()
    allp, pingpu = out["不分平地山地"], out["平埔原住民"]["總計"]
    allp["尚未申報"] = allp["尚未申報"] - pingpu.reindex(allp.index).fillna(0)
    allp["平埔原住民"] = pingpu.reindex(allp.index).fillna(0)
    if (allp["尚未申報"] < 0).any():
        raise ValueError("Pingpu exceed 'not declared' in some township")
    return allp


def run():
    from pipeline.build import AdapterResult
    xw, how = expand(crosswalk(), ISO3)
    reg = registered()
    ind = indigenous()
    miss = sorted(set(ind.index) - set(reg.site))
    if miss:
        raise ValueError(f"CIP townships not in household register: {miss[:10]}")
    reg = reg.merge(ind, left_on="site", right_index=True, how="left").fillna(0)
    icols = PEOPLES + ["平埔原住民"]
    reg["ind_total"] = reg[icols].sum(axis=1)
    reg["residual"] = reg["pop"] - reg["ind_total"]
    if (reg.residual < 0).any():
        raise ValueError("indigenous count exceeds registered population")
    parts = []
    for col in icols:
        parts.append(pd.DataFrame({"unit_id": reg.town, "source_code": "CIP|" + col, "n": reg[col]}))
    parts.append(pd.DataFrame({"unit_id": reg.town, "source_code": "RIS|residual", "n": reg.residual}))
    # Migrant workers: county x nationality, spread by registered population.
    mol = pd.read_csv(RAW / "mol_Q5d.dat", dtype={"縣市代碼": str})
    mol["county"] = mol["縣市代碼"].str.zfill(5)
    reg["county"] = reg.town.str[:5]
    reg["w"] = reg["pop"] / reg.groupby("county")["pop"].transform("sum")
    lost = set(mol.county) - set(reg.county)
    if lost:
        raise ValueError(f"MOL counties not matched: {lost}")
    for col, lab in MOL_COLS.items():
        m = reg.merge(mol[["county", col]], on="county", how="left").fillna({col: 0})
        parts.append(pd.DataFrame({"unit_id": m.town, "source_code": "MOL|" + lab, "n": m[col] * m.w}))
    long = pd.concat(parts, ignore_index=True)
    long = long[long.n > 0]
    c = long.merge(xw, on="source_code", how="left")
    if c.group_id.isna().any():
        raise ValueError(f"crosswalk lacks {sorted(c[c.group_id.isna()].source_code.unique())}")
    c["count"] = c.n * c.share
    c["source_id"] = SOURCE_ID
    c["year"] = 2026
    counts = c[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]]
    src_pop = long.groupby("unit_id").n.sum()

    g = gpd.read_file(RAW / "taiwan-atlas-2021.9.20-towns-10t.json", layer="towns").set_crs(4326, allow_override=True)
    g["unit_id"] = g.TOWNCODE.astype(str)
    nomatch = sorted(set(reg.town) ^ set(g.unit_id))
    if nomatch:
        raise ValueError(f"townships unmatched between register and boundaries: {nomatch}")
    g["name"] = g.COUNTYNAME + g.TOWNNAME
    g["admin_level"] = 3
    g["source_pop"] = g.unit_id.map(src_pop).fillna(0)
    units = gpd.GeoDataFrame(g[["unit_id", "name", "admin_level", "source_pop", "geometry"]], crs=4326)
    meta = {"sources": ["MOI household registration ODRP014 (2026-10)", "Council of Indigenous Peoples A53000000A-110049-001 (" + CIP_DATE + ")",
                        "Ministry of Labor migrant workers by county and nationality (end 2025)", "taiwan-atlas 2021.9.20 (MOI/NLSC towns)"],
            "unit_level": "township (368)", "mix_level": "county (migrant workers only)",
            "origin_mix_source": how, "origins_without_build": sorted(k for k, v in how.items() if v != "build_or_override")}
    return AdapterResult(counts=counts, units=units, meta=meta)
