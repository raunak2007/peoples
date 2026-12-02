"""United States: 2020 Census Detailed DHC-A (race and Hispanic-origin groups) at census tract.

Every person is counted once (rule 3). The partition of each tract comes from the 2020
Redistricting Data (P.L. 94-171) tables P1 (race) and P2 (Hispanic or Latino, and not Hispanic
by race), which add up to the tract population:

  pool                                   split by (Detailed DHC-A, same tract)
  American Indian / Alaska Native alone   AIAN tribes "alone" (Hispanic and non-Hispanic: Indigenous
  (any origin)                            identity takes priority over the Hispanic residual, brief s.5)
  Hispanic or Latino, not AIAN alone      the 30 detailed Hispanic origins (ethnicity question)
  Not Hispanic, one race (W, B, A, NHPI,  that race's detailed groups "alone"; the race's checkbox-only
  SOR)                                    people ("..., not specified") net of Hispanic people of that race
  Not Hispanic, two or more races         each combination of k races gives 1/k to each race (brief s.5),
                                          split by "alone or in any combination" minus "alone"

Within a pool the published detailed counts are scaled to the pool. When they fall short (people
reporting two detailed groups of one race, e.g. German and Irish, and groups suppressed below 22
in the tract), the shortfall is split by the tract's multiple-response counts (AOIC minus alone)
and, failing those, by the county's (then state's, then nation's) distribution. White people
with no write-in are split by ACS 2020-2024 5-year ancestry (B04006, rule 8 second source) in
proportion to the tract's ancestry-reporting rate (B04007); the rest stay edn.white_usa.
"""
from __future__ import annotations

import io
import logging
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "usa"
CACHE = ROOT / "data" / "interim" / "USA"
SOURCE_ID = "USA"
log = logging.getLogger("dots")

RACES = ["W", "B", "AIAN", "A", "NHPI", "SOR"]
UNSPEC = {"W": "W|Other White, not specified", "B": "B|Other Black or African American, not specified",
          "AIAN": "AIAN|American Indian and Alaska Native, not specified", "A": "A|Other Asian, not specified",
          "NHPI": "NHPI|Other Native Hawaiian and Other Pacific Islander, not specified",
          "SOR": "SOR|Other Some Other Race, not specified", "HISP": "HISP|All other Hispanic or Latino, not specified"}
NOT_SPECIFIED = set(UNSPEC.values()) | {"AIAN|American Indian, not specified", "AIAN|Alaska Native, not specified"}
SOR_HISPANIC = {"SOR|Hispanic", "SOR|Latin American", "SOR|Mexican", "SOR|Puerto Rican", "SOR|Cuban",
                "SOR|All other Hispanic, Latino, or Spanish responses"}
WHITE_NOSPEC = UNSPEC["W"]


# ---------------------------------------------------------------- metadata

def iterations() -> pd.DataFrame:
    """The DDHC-A iterations list: iterid, block, form (alone/aoic/origin), name, regional, region, code."""
    v = pd.read_excel(RAW / "2020-census-hispanic-origin-and-race-iterations-list.xlsx", header=None, dtype=str)
    heads = {"White": "W", "Black or African American": "B", "American Indian and Alaska Native": "AIAN",
             "Asian": "A", "Native Hawaiian and Other Pacific Islander": "NHPI", "Some Other Race": "SOR"}
    rows, block, region = [], None, None
    for it, lab in zip(v[0], v[1]):
        if not isinstance(lab, str):
            continue
        lab = lab.strip()
        if lab.startswith("Hispanic or Latino (of any race)"):
            block = "HISP"
            continue
        if not (isinstance(it, str) and it.strip().isdigit()):
            for k, c in heads.items():
                if lab.startswith(k + " alone"):
                    block = c
            continue
        form = "aoic" if "alone or in any combination" in lab else ("alone" if block != "HISP" else "origin")
        name = re.sub(r"\s+alone( or in any combination( with one or more other races)?)?", "", lab).strip()
        regional = name.endswith("*")
        name = re.sub(r"[*\d]+$", "", name).strip()
        if block == "SOR" and name == "Hispanic responses":
            regional = True  # subtotal of the SOR Hispanic responses
        if regional:
            region = name
        rows.append(dict(iterid=int(it), block=block, form=form, name=name, regional=regional, region=region))
    d = pd.DataFrame(rows)
    d["code"] = d.block + "|" + d.name
    return d


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


# ---------------------------------------------------------------- P.L. 94-171 (tract partition)

P1N, P2N = 71, 73
P1_ALONE = {"W": 3, "B": 4, "AIAN": 5, "A": 6, "NHPI": 7, "SOR": 8}
P2_ALONE = {"W": 5, "B": 6, "AIAN": 7, "A": 8, "NHPI": 9, "SOR": 10}


def _combo_fields(first: int) -> list[tuple[int, tuple[str, ...]]]:
    """(field number, races) for every multi-race combination; `first` = field of 'Two races' subtotal."""
    from itertools import combinations
    out, f = [], first
    for k in range(2, 7):
        f += 1  # skip the "k races" subtotal
        for c in combinations(RACES, k):
            out.append((f, c))
            f += 1
    return out


P1_COMBOS = _combo_fields(10)   # P0010010 = Population of two races
# not-Hispanic two-race combinations shown as multiracial groups (D-046); "WA" = White and Asian,
# split by the tract's Asian groups reported in combination (East / South / Southeast Asian)
MIXCOMBO = {("W", "B"): "white_black", ("W", "AIAN"): "white_native_american", ("W", "A"): "WA",
            ("W", "NHPI"): "white_pacific", ("B", "AIAN"): "black_native_american", ("B", "A"): "black_asian",
            ("A", "NHPI"): "asian_pacific", ("B", "NHPI"): "multiracial_other", ("AIAN", "A"): "multiracial_other",
            ("AIAN", "NHPI"): "multiracial_other"}
WA_LEAVES = {"east": "white_east_asian", "south": "white_south_asian", "se": "white_southeast_asian"}


def _asian_family_shares(t, cty, stt, nat):
    """Per tract (county, state, nation) shares of East / South / Southeast Asian among Asian
    detailed groups reported in combination with another race (DDHC-A AOIC minus alone)."""
    xw = crosswalk()
    fam_of = {}
    for code, gid in zip(xw.source_code, xw.group_id):
        if code.startswith("A|") and code not in fam_of:
            fam_of[code] = ("east" if gid.startswith(("eas.", "tms.")) else "south" if gid.startswith(("sas.", "dsa."))
                            else "se" if gid.startswith(("msea.", "aun.", "tbu.")) else None)
    def sh(df, key):
        a = df[(df.block == "A") & (df.m > 0)].assign(f=lambda d: d.code.map(fam_of)).dropna(subset=["f"])
        s = a.groupby([key, "f"]).m.sum().unstack(fill_value=0.0).reindex(columns=list(WA_LEAVES), fill_value=0.0)
        return s[s.sum(axis=1) >= 20].pipe(lambda s: s.div(s.sum(axis=1), axis=0))
    return sh(t, "geo"), sh(cty, "county"), sh(stt, "state"), sh(nat, "nation")


def mixed_rows(mix: pd.DataFrame, t, cty, stt, nat) -> pd.DataFrame:
    """Multiracial pools (geo x combination) as crosswalk codes MIX|<leaf>."""
    parts = []
    for k in mix.columns:
        if k == "WA":
            continue
        parts.append(pd.DataFrame({"geo": mix.index, "code": f"MIX|{k}", "count": mix[k].to_numpy()}))
    if "WA" in mix.columns:
        st_, sc, ss, sn = _asian_family_shares(t, cty, stt, nat)
        geos = mix.index
        S = st_.reindex(geos)
        for frame, key in ((sc, geos.str[:5]), (ss, geos.str[:2])):
            miss = S.isna().any(axis=1).to_numpy()
            if miss.any():
                S.loc[miss] = frame.reindex(key[miss]).to_numpy()
        miss = S.isna().any(axis=1).to_numpy()
        if miss.any():
            S.loc[miss] = sn.iloc[0].to_numpy() if len(sn) else [1 / 3] * 3
        for f, leaf in WA_LEAVES.items():
            parts.append(pd.DataFrame({"geo": geos, "code": f"MIX|{leaf}", "count": mix["WA"].to_numpy() * S[f].to_numpy()}))
    out = pd.concat(parts, ignore_index=True)
    return out[out["count"] > 0]
P2_COMBOS = _combo_fields(12)   # P0020012


def pl_tracts() -> pd.DataFrame:
    """Tract-level P1 and P2 for the 50 states, DC and Puerto Rico (cached)."""
    out = CACHE / "pl_tracts.parquet"
    if out.exists():
        return pd.read_parquet(out)
    CACHE.mkdir(parents=True, exist_ok=True)
    cols = ["FILEID", "STUSAB", "CHARITER", "CIFSN", "LOGRECNO"] + [f"P1_{i}" for i in range(1, P1N + 1)] + [f"P2_{i}" for i in range(1, P2N + 1)]
    parts = []
    for z in sorted((RAW / "pl").glob("*2020.pl.zip")):
        st = z.name[:2]
        with zipfile.ZipFile(z) as zf:
            geo = pd.read_csv(zf.open(f"{st}geo2020.pl"), sep="|", header=None, usecols=[2, 4, 7, 8], dtype=str, encoding="latin-1")
            geo.columns = ["SUMLEV", "GEOCOMP", "LOGRECNO", "GEOID"]
            geo = geo[(geo.SUMLEV == "140") & (geo.GEOCOMP == "00")]
            keep = set(geo.LOGRECNO.astype(int))
            seg = []
            for ch in pd.read_csv(zf.open(f"{st}000012020.pl"), sep="|", header=None, names=cols, chunksize=200_000,
                                  dtype={"FILEID": str, "STUSAB": str, "CHARITER": str, "CIFSN": str}):
                seg.append(ch[ch.LOGRECNO.isin(keep)])
        s = pd.concat(seg).copy()
        s["geo"] = s.LOGRECNO.map(dict(zip(geo.LOGRECNO.astype(int), geo.GEOID.str[-11:])))
        parts.append(s.drop(columns=["FILEID", "STUSAB", "CHARITER", "CIFSN", "LOGRECNO"]))
        log.info("PL %s: %d tracts", st, len(s))
    d = pd.concat(parts, ignore_index=True)
    num = [c for c in d.columns if c != "geo"]
    d[num] = d[num].astype(np.int32)
    d.to_parquet(out, index=False)
    return d


# ---------------------------------------------------------------- Detailed DHC-A

def ddhca(levels=("TRACT", "COUNTY", "STATE", "USA", "PR-TRACT", "PR-COUNTY", "PR-STATE")) -> pd.DataFrame:
    """T01001 long table: level, geo, iterid, count (suppressed rows dropped). Cached."""
    out = CACHE / "ddhca_t01001.parquet"
    if not out.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        d = pd.read_csv(RAW / "ddhca" / "ddhca_t01001.csv", usecols=["REGION_TYPE", "REGION_ID", "ITERID", "COUNT"],
                        dtype={"REGION_TYPE": "category", "REGION_ID": str, "ITERID": np.int16, "COUNT": np.int64})
        d = d[d.COUNT >= 0]
        d = d.rename(columns={"REGION_TYPE": "level", "REGION_ID": "geo", "ITERID": "iterid", "COUNT": "count"})
        d["count"] = d["count"].astype(np.int32)
        d.to_parquet(out, index=False)
    d = pd.read_parquet(out)
    return d[d.level.isin(levels)]


def detail_table(d: pd.DataFrame, it: pd.DataFrame) -> pd.DataFrame:
    """Per (geo, code): d = alone/origin count, m = AOIC minus alone (>= 0). Regional groups dropped."""
    meta = it[~it.regional][["iterid", "block", "form", "code"]]
    x = d.merge(meta, on="iterid")
    a = x[x.form != "aoic"][["geo", "block", "code", "count"]].rename(columns={"count": "d"})
    c = x[x.form == "aoic"][["geo", "block", "code", "count"]].rename(columns={"count": "aoic"})
    t = a.merge(c, on=["geo", "block", "code"], how="outer")
    t["d"] = t.d.fillna(0.0)
    t["m"] = (t.aoic.fillna(0.0) - t.d).clip(lower=0.0)
    return t.drop(columns="aoic")


# ---------------------------------------------------------------- allocation

def _normalise(w: pd.DataFrame, key: str, col: str) -> pd.DataFrame:
    w = w[w[col] > 0][[key, "block", "code", col]]
    tot = w.groupby([key, "block"])[col].transform("sum")
    return w.assign(share=w[col] / tot)[[key, "block", "code", "share"]]


def distribute(need: pd.DataFrame, levels: list[tuple[str, pd.DataFrame]]) -> tuple[pd.DataFrame, dict]:
    """Split need (geo, block, amount) by the first level whose weights exist.

    levels: (key, weights[key, block, code, share]); the key is derived from the tract geoid
    ('geo' itself, 'county' = first 5 digits, 'state' = 2, 'nation' = constant)."""
    need = need[need.amount > 0].copy()
    need["county"], need["state"], need["nation"] = need.geo.str[:5], need.geo.str[:2], "1"
    parts, info = [], {}
    for i, (key, w) in enumerate(levels):
        if need.empty:
            break
        j = need.merge(w, on=[key, "block"])
        j["count"] = j.amount * j.share
        parts.append(j[["geo", "code", "count"]])
        have = j[["geo", "block"]].drop_duplicates()
        info[f"level{i}_{key}"] = float(j["count"].sum())
        need = need.merge(have, on=["geo", "block"], how="left", indicator=True)
        need = need[need._merge == "left_only"].drop(columns="_merge")
    if len(need):
        info["to_unspecified"] = float(need.amount.sum())
        parts.append(need.assign(code=need.block.map(UNSPEC), count=need.amount)[["geo", "code", "count"]])
    return pd.concat(parts, ignore_index=True), info


def pools(pl: pd.DataFrame) -> pd.DataFrame:
    """Per tract and block: alone pool and multi-race pool sizes, and Hispanic-by-race corrections."""
    p = pl.set_index("geo")
    rows = {}
    hisp_alone = {r: (p[f"P1_{P1_ALONE[r]}"] - p[f"P2_{P2_ALONE[r]}"]).clip(lower=0) for r in RACES}
    for r in RACES:
        rows[("alone", r)] = p[f"P2_{P2_ALONE[r]}"]
    rows[("alone", "AIAN")] = p[f"P1_{P1_ALONE['AIAN']}"]               # every AIAN-alone person
    rows[("alone", "HISP")] = (p["P2_2"] - hisp_alone["AIAN"]).clip(lower=0)
    multi = {r: pd.Series(0.0, index=p.index) for r in RACES}
    mixp: dict[str, pd.Series] = {}
    for f, races in P2_COMBOS:
        # D-046: two-race combinations without "Some Other Race" and all combinations of three or
        # more races are multiracial groups of their own; combinations with SOR (mostly ethnic
        # write-ins such as "Lebanese" or "Cajun") still give 1/k to each race.
        key = MIXCOMBO.get(races) if len(races) == 2 else "three_or_more"
        if key:
            mixp[key] = mixp.get(key, 0.0) + p[f"P2_{f}"]
        else:
            for r in races:
                multi[r] = multi[r] + p[f"P2_{f}"] / len(races)
    for r in RACES:
        rows[("multi", r)] = multi[r]
    for k, v in mixp.items():
        rows[("mix", k)] = v
    pool = pd.DataFrame(rows)
    pool.columns = pd.MultiIndex.from_tuples(pool.columns)
    corr = pd.DataFrame({r: hisp_alone[r] for r in RACES})
    corr["hisp_multi"] = (p["P1_9"] - p["P2_11"]).clip(lower=0)
    corr["total"] = p["P1_1"]
    return pool, corr


def allocate(pl: pd.DataFrame, tract: pd.DataFrame, county: pd.DataFrame, state: pd.DataFrame, nation: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Counts per (tract geo, code) summing to each tract's P1 total."""
    pool, corr = pools(pl)
    t = tract.copy()
    # Hispanic people who checked a race box with no write-in sit in that race's "not specified" group.
    for r in ["W", "B", "A", "NHPI"]:
        sel = t.code == UNSPEC[r]
        t.loc[sel, "d"] = (t.loc[sel, "d"] - t.loc[sel, "geo"].map(corr[r]).fillna(0)).clip(lower=0)
    sel = t.code == UNSPEC["W"]
    t.loc[sel, "m"] = (t.loc[sel, "m"] - t.loc[sel, "geo"].map(corr["hisp_multi"]).fillna(0)).clip(lower=0)
    # Hispanic answers to the race question (SOR "Mexican", "Hispanic"...) belong to Hispanic people, who are
    # pooled by origin; Hispanic SOR-alone people without such an answer are removed from "SOR, not specified".
    hr = t[t.code.isin(SOR_HISPANIC)].groupby("geo").d.sum()
    extra = (corr["SOR"] - hr.reindex(corr.index).fillna(0)).clip(lower=0)
    sel = t.code == UNSPEC["SOR"]
    t.loc[sel, "d"] = (t.loc[sel, "d"] - t.loc[sel, "geo"].map(extra).fillna(0)).clip(lower=0)
    t = t[~t.code.isin(SOR_HISPANIC)]
    county, state, nation = (x[~x.code.isin(SOR_HISPANIC)] for x in (county, state, nation))
    info: dict = {}
    parts = []

    # 1. alone pools: published counts first
    alone = pool["alone"].stack().rename("pool").reset_index()
    alone.columns = ["geo", "block", "pool"]
    S = t.groupby(["geo", "block"]).d.sum().rename("S").reset_index()
    alone = alone.merge(S, on=["geo", "block"], how="left").fillna({"S": 0.0})
    a = t[t.d > 0].merge(alone, on=["geo", "block"])
    a["count"] = np.where(a.S >= a.pool, a.d * a.pool / a.S.where(a.S > 0, 1), a.d)
    parts.append(a[["geo", "code", "count"]])
    short = alone.assign(amount=(alone.pool - alone.S).clip(lower=0))[["geo", "block", "amount"]]
    info["alone_published"] = float(a["count"].sum())

    spec = lambda df: df[~df.code.isin(NOT_SPECIFIED)]
    cty, stt, nat = county.rename(columns={"geo": "county"}), state.rename(columns={"geo": "state"}), nation.rename(columns={"geo": "nation"})
    nat = nat.assign(nation="1")
    # 2. shortfall of alone pools. Two kinds of people are missing from the tract's published groups:
    #  (a) people reporting two detailed groups of the race (German and Irish): split by the tract's
    #      multiple-response counts (AOIC minus alone), halved because each such person gives ~2 responses;
    #  (b) people in groups not published for the tract (suppressed below 22, or published only for
    #      states, e.g. "Other European", Hispanic "Hispanic"/"Latino"): the "unseen" mass of each group,
    #      county total minus its tracts' published counts (plus state minus counties for state-only
    #      groups), spread over the county's tracts in proportion to their pool.
    alone["county"], alone["state"] = alone.geo.str[:5], alone.geo.str[:2]
    pc = alone.groupby(["county", "block"]).pool.sum().rename("pc")
    ps = alone.groupby(["state", "block"]).pool.sum().rename("ps")
    tsum = t.assign(county=t.geo.str[:5]).groupby(["county", "block", "code"]).d.sum().rename("dt")
    uc = cty.set_index(["county", "block", "code"]).d.sub(tsum, fill_value=0).clip(lower=0).rename("uc").reset_index()
    uc = uc[uc.uc > 0]
    csum = cty.assign(state=cty.county.str[:2]).groupby(["state", "block", "code"]).d.sum().rename("dc")
    us_ = stt.set_index(["state", "block", "code"]).d.sub(csum, fill_value=0).clip(lower=0).rename("us").reset_index()
    us_ = us_[us_.us > 0]
    cs = pc.reset_index().assign(state=lambda x: x.county.str[:2]).merge(ps.reset_index(), on=["state", "block"])
    cs["k"] = np.where(cs.ps > 0, cs.pc / cs.ps, 0.0)
    us_c = us_.merge(cs[["county", "state", "block", "k"]], on=["state", "block"])
    us_c["uc"] = us_c.us * us_c.k
    unseen = pd.concat([uc, us_c[["county", "block", "code", "uc"]]]).groupby(["county", "block", "code"], as_index=False).uc.sum()
    utot = unseen.groupby(["county", "block"]).uc.sum().rename("utot")
    mt = (spec(t).groupby(["geo", "block"]).m.sum() * 0.5).rename("mt")
    sh = short.merge(mt.reset_index(), on=["geo", "block"], how="left").fillna({"mt": 0.0})
    sh["county"] = sh.geo.str[:5]
    sh = sh.merge(utot.reset_index(), on=["county", "block"], how="left").merge(pc.reset_index(), on=["county", "block"], how="left")
    sh = sh.merge(alone[["geo", "block", "pool"]], on=["geo", "block"], how="left")
    sh["ut"] = (sh.utot.fillna(0) * sh.pool / sh.pc.where(sh.pc > 0)).fillna(0.0)
    den = sh.mt + sh.ut
    sh["a_multi"] = np.where(den > 0, sh.amount * sh.mt / den.where(den > 0, 1), 0.0)
    sh["a_unseen"] = sh.amount - sh.a_multi
    r, i2a = distribute(sh[["geo", "block"]].assign(amount=sh.a_multi), [("geo", _normalise(spec(t), "geo", "m"))])
    parts.append(r)
    r, i2b = distribute(sh[["geo", "block"]].assign(amount=sh.a_unseen),
                        [("county", _normalise(unseen, "county", "uc")),
                         ("county", _normalise(spec(cty), "county", "d")),
                         ("state", _normalise(spec(stt), "state", "d")),
                         ("nation", _normalise(spec(nat), "nation", "d"))])
    parts.append(r)
    info["alone_shortfall"] = {"multi_detail": i2a, "unseen": i2b}
    # 3. multi-race pools
    multi = pool["multi"].stack().rename("amount").reset_index()
    multi.columns = ["geo", "block", "amount"]
    r, i3 = distribute(multi, [("geo", _normalise(t, "geo", "m")),
                               ("geo", _normalise(t, "geo", "d")),
                               ("county", _normalise(cty, "county", "m")),
                               ("county", _normalise(cty, "county", "d")),
                               ("state", _normalise(stt, "state", "m")),
                               ("nation", _normalise(nat, "nation", "m"))])
    parts.append(r)
    info["multi"] = i3
    if "mix" in pool.columns.get_level_values(0):
        mx = mixed_rows(pool["mix"], t, cty, stt, nat)
        parts.append(mx)
        info["multiracial"] = float(mx["count"].sum())
    out = pd.concat(parts, ignore_index=True).groupby(["geo", "code"], as_index=False)["count"].sum()
    tot = out.groupby("geo")["count"].sum()
    gap = (tot - corr["total"].reindex(tot.index)).abs()
    info["max_tract_gap"] = float(gap.max()) if len(gap) else 0.0
    info["pl_total"] = float(corr["total"].sum())
    info["allocated_total"] = float(out["count"].sum())
    return out, info


# ---------------------------------------------------------------- ACS ancestry split of White, no write-in

def acs_split(out: pd.DataFrame, xw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    shells = pd.read_csv(RAW / "acs" / "ACS20245YR_Table_Shells.txt", sep="|", dtype=str)
    shells = shells[shells["Table ID"] == "B04006"] if "Table ID" in shells.columns else shells[shells.iloc[:, 0] == "B04006"]
    lab = dict(zip(shells.iloc[:, 3], shells.iloc[:, 4].str.strip()))
    acs_codes = {c[4:] for c in xw.source_code if c.startswith("ACS|")}
    use = {k.replace("_", "_E"): v for k, v in lab.items() if v in acs_codes}
    b6 = pd.read_csv(RAW / "acs" / "acsdt5y2024-b04006.dat", sep="|", usecols=["GEO_ID"] + list(use), dtype={"GEO_ID": str})
    b6 = b6[b6.GEO_ID.str.startswith("1400000US")]
    b7 = pd.read_csv(RAW / "acs" / "acsdt5y2024-b04007.dat", sep="|", usecols=["GEO_ID", "B04007_E001", "B04007_E002"], dtype={"GEO_ID": str})
    b7 = b7[b7.GEO_ID.str.startswith("1400000US")]
    b6["geo"], b7["geo"] = b6.GEO_ID.str[-11:], b7.GEO_ID.str[-11:]
    # Connecticut: ACS 2022+ uses planning regions as counties; tract codes are unchanged.
    tracts = out.geo.drop_duplicates()
    ct = tracts[tracts.str.startswith("09")]
    ct_map = pd.Series(ct.values, index="09" + ct.str[5:]).groupby(level=0).first()
    for b in (b6, b7):
        g = b.geo.astype(object)
        isct = g.str.startswith("09")
        g[isct] = ("09" + g[isct].str[5:]).map(ct_map)
        b["geo"] = g
    f = (b7.set_index("geo").B04007_E002 / b7.set_index("geo").B04007_E001.where(lambda s: s > 0)).dropna()
    f = f[~f.index.isna()]
    long = b6.drop(columns="GEO_ID").melt(id_vars="geo", var_name="var", value_name="n")
    long = long[(long.n > 0) & long.geo.notna()]
    long["code"] = "ACS|" + long["var"].map(use)
    long["share"] = long.n / long.groupby("geo").n.transform("sum")
    w = out[out.code == WHITE_NOSPEC][["geo", "count"]].copy()
    w["f"] = w.geo.map(f).fillna(0.0)
    w = w[w.geo.isin(long.geo.unique())]
    j = w.merge(long[["geo", "code", "share"]], on="geo")
    j["count"] = j["count"] * j.f * j.share
    moved = j.groupby("geo")["count"].sum()
    out = out.copy()
    sel = out.code == WHITE_NOSPEC
    out.loc[sel, "count"] = out.loc[sel, "count"] - out.loc[sel, "geo"].map(moved).fillna(0.0)
    out = pd.concat([out, j[["geo", "code", "count"]]], ignore_index=True)
    info = {"white_nospec_total": float(w["count"].sum() if len(w) else 0), "moved_to_acs_ancestry": float(moved.sum())}
    return out, info


# ---------------------------------------------------------------- assembly

def to_counts(out: pd.DataFrame, xw: pd.DataFrame, year=2020) -> pd.DataFrame:
    c = out.merge(xw[["source_code", "group_id", "share", "basis", "confidence"]], left_on="code", right_on="source_code", how="left")
    missing = c[c.group_id.isna()].code.unique()
    if len(missing):
        raise ValueError(f"crosswalk.csv lacks {len(missing)} codes, e.g. {list(missing[:10])}")
    c["count"] = c["count"] * c["share"]
    c = c.groupby(["geo", "group_id"], as_index=False).agg(count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
    c = c.rename(columns={"geo": "unit_id"})
    c["source_id"], c["year"] = SOURCE_ID, year
    return c[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]]


def tract_units(states: set[str], pl: pd.DataFrame):
    import geopandas as gpd
    u = gpd.read_file(f"zip://{RAW / 'geo' / 'cb_2020_us_tract_500k.zip'}")
    u = u[u.STATEFP.isin(states)].to_crs(4326)
    u = u.rename(columns={"GEOID": "unit_id"})
    u["name"] = u.NAMELSAD + ", " + u.NAMELSADCO + ", " + u.STUSPS
    u["admin_level"] = 4
    u["rescale_group"] = u.unit_id.str[:5]
    u["source_pop"] = u.unit_id.map(pl.set_index("geo")["P1_1"]).fillna(0).astype(float)
    return u[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]].reset_index(drop=True)


def stochastic_round(out: pd.DataFrame, q: float = 1.0) -> pd.DataFrame:
    """Rows under q people become q with probability count/q, else 0 (seeded by tract and code).

    Keeps every group's expected total while cutting millions of sub-person rows (unbiased; the
    pipeline's own random rounding to dots is equally unbiased)."""
    small = out["count"] < q
    h = pd.util.hash_pandas_object(out.loc[small, ["geo", "code"]], index=False).to_numpy()
    u = (h >> np.uint64(11)).astype(np.float64) / float(1 << 53)
    out = out.copy()
    out.loc[small, "count"] = np.where(u < out.loc[small, "count"].to_numpy() / q, q, 0.0)
    return out[out["count"] > 0]


def build(states: set[str], pr: bool = False):
    """Allocate state by state (memory), then concatenate."""
    it = iterations()
    xw = crosswalk()
    pl_all = pl_tracts()
    tl, cl, sl, nl = (("PR-TRACT", "PR-COUNTY", "PR-STATE", "PR-STATE") if pr else ("TRACT", "COUNTY", "STATE", "USA"))
    d = ddhca()
    tract_all = detail_table(d[d.level == tl], it)
    county_all = detail_table(d[d.level == cl], it)
    state_all = detail_table(d[d.level == sl], it)
    nation = detail_table(d[d.level == nl], it)
    del d
    outs, infos = [], {}
    for st in sorted(states):
        pl = pl_all[pl_all.geo.str[:2] == st]
        if pl.empty:
            continue
        sel = lambda x: x[x.geo.str[:2] == st]
        out, info = allocate(pl, sel(tract_all), sel(county_all), sel(state_all), nation)
        n0 = len(out)
        out = stochastic_round(out, q=5.0)
        info["rows_before_after_rounding"] = [n0, len(out)]
        outs.append(out)
        infos[st] = info
        log.info("USA state %s: %s", st, info)
    out = pd.concat(outs, ignore_index=True)
    pl = pl_all[pl_all.geo.str[:2].isin(states)]
    if not pr:                       # Puerto Rico's adapter splits White-alone Puerto Ricans itself
        out = white_hispanic(out, pl)
    return out, summarise(infos), xw, pl


def white_hispanic(out: pd.DataFrame, pl: pd.DataFrame) -> pd.DataFrame:
    """Hispanic or Latino people who are White alone count as European (owner decision, D-040).

    Per tract, the share of Hispanics who are White alone (P1 White alone minus P2 non-Hispanic
    White alone, over P2 Hispanic total) is taken out of every Hispanic-origin row and given to
    the code WHITE_HISPANIC (crosswalk: Spanish). The rest keep their origin (Mexican mestizo …)."""
    p = pl.set_index("geo")
    hw = (p["P1_3"] - p["P2_5"]).clip(lower=0)
    f = (hw / p["P2_2"].where(p["P2_2"] > 0)).clip(0, 1).fillna(0.0)
    m = out.code.astype(str).str.startswith("HISP|")
    fr = out.loc[m, "geo"].map(f).fillna(0.0).to_numpy()
    moved = out.loc[m, ["geo", "code"]].assign(count=out.loc[m, "count"].to_numpy() * fr)
    moved["code"] = "WHITE|" + moved["code"].astype(str).str[len("HISP|"):]      # White Mexican, White Cuban … (D-041)
    out = out.copy()
    out.loc[m, "count"] = out.loc[m, "count"].to_numpy() * (1 - fr)
    add = moved.groupby(["geo", "code"], as_index=False)["count"].sum()
    log.info("USA white Hispanic: %.0f people moved to WHITE|<origin>", add["count"].sum())
    return pd.concat([out, add[add["count"] > 0][["geo", "code", "count"]]], ignore_index=True)


def summarise(infos: dict) -> dict:
    """Add up the per-state allocation diagnostics."""
    def add(a, b):
        if isinstance(b, dict):
            a = a if isinstance(a, dict) else {}
            for k, v in b.items():
                a[k] = add(a.get(k), v)
            return a
        if isinstance(b, list):
            return [x + y for x, y in zip(a, b)] if a else list(b)
        if isinstance(b, (int, float)):
            return (a or 0) + b
        return b
    tot: dict = {}
    for v in infos.values():
        tot = add(tot, v)
    tot["max_tract_gap"] = max(v["max_tract_gap"] for v in infos.values())
    return tot


def label_cells(iso3: str, units) -> tuple[np.ndarray, dict]:
    """Label each populated grid cell with the tract containing its centre, in a memory-lean way.

    The generic pipeline path (pipeline.cells.rasterize_labels + fill_unlabelled) needs well over
    10 GB for the US grid: it is 430,706 columns wide (the Aleutians cross 180 degrees) and has
    212 M populated cells. Same rules here, in 256-row blocks split into column clusters, with
    unlabelled cells filled from the nearest labelled cell within 5 km found in nearby rows.
    """
    import rasterio
    from rasterio import features
    from scipy.spatial import cKDTree
    from shapely.geometry import box
    from pipeline.cells import load_cells
    cells = load_cells(iso3)
    width, t = cells.shape[1], cells.transform
    lab = np.zeros(cells.idx.shape, dtype=np.uint32)
    geoms = units.geometry.reset_index(drop=True)
    labels = np.arange(1, len(units) + 1, dtype=np.uint32)
    sidx = geoms.sindex
    B = 256
    starts = np.searchsorted(cells.idx, np.arange(0, cells.shape[0] + B, B, dtype=np.int64) * width)
    for b, r0 in enumerate(range(0, cells.shape[0], B)):
        lo, hi = starts[b], starts[b + 1]
        if lo == hi:
            continue
        h = min(B, cells.shape[0] - r0)
        local = cells.idx[lo:hi] - r0 * width
        rr, cc = (local // width).astype(np.int32), (local % width).astype(np.int32)
        order = np.argsort(cc, kind="stable")
        cs = cc[order]
        cuts = np.flatnonzero(np.diff(cs) > 4000) + 1
        for grp in np.split(order, cuts):
            c0, c1 = int(cc[grp].min()), int(cc[grp].max()) + 1
            win_t = rasterio.Affine(t.a, t.b, t.c + c0 * t.a, t.d, t.e, t.f + r0 * t.e)
            hits = sidx.query(box(win_t.c, win_t.f + h * t.e, win_t.c + (c1 - c0) * t.a, win_t.f))
            if len(hits) == 0:
                continue
            blk = features.rasterize(((geoms.iloc[i], int(labels[i])) for i in hits), out_shape=(h, c1 - c0),
                                     transform=win_t, fill=0, dtype="uint32")
            lab[lo + grp] = blk[rr[grp], cc[grp] - c0]
    miss = np.flatnonzero(lab == 0)
    info = {"unlabelled_cells": int(len(miss)), "unlabelled_pop": float(cells.pop[miss].sum())}
    # fill: nearest labelled cell within 5 km (about 50 rows), searched in a band of rows
    filled = 0.0
    band = 60
    mrows = cells.idx[miss] // width
    for r0 in range(int(mrows.min()) if len(miss) else 0, int(mrows.max()) + 1 if len(miss) else 0, 512):
        m = miss[(mrows >= r0) & (mrows < r0 + 512)]
        if len(m) == 0:
            continue
        lo, hi = np.searchsorted(cells.idx, np.array([max(r0 - band, 0), r0 + 512 + band]) * width)
        cand = np.arange(lo, hi)
        cand = cand[lab[cand] > 0]
        if len(cand) == 0:
            continue
        def xy(ix):
            r, c = ix // width, ix % width
            lon, lat = t.c + (c + 0.5) * t.a, t.f + (r + 0.5) * t.e
            return lon, lat
        lon, lat = xy(cells.idx[cand])
        k = np.cos(np.radians(lat.mean()))
        tree = cKDTree(np.column_stack([lon * k, lat]))
        mlon, mlat = xy(cells.idx[m])
        d, j = tree.query(np.column_stack([mlon * k, mlat]), distance_upper_bound=5.0 / 111.0)
        ok = np.isfinite(d)
        lab[m[ok]] = lab[cand[j[ok]]]
        filled += float(cells.pop[m[ok]].sum())
    info["filled_pop"] = filled
    info["still_unlabelled_pop"] = info["unlabelled_pop"] - filled
    # units too small to own a populated cell: their counts go to the unit owning the cell
    # nearest their representative point (as the pipeline does for polygon units)
    owned = np.bincount(lab, minlength=len(units) + 1)[1:] > 0
    merge = {}
    if (~owned).any():
        have = np.flatnonzero(lab > 0)
        if len(have) > 5_000_000:
            have = np.sort(np.random.default_rng(0).choice(have, 5_000_000, replace=False))
        r, c = cells.idx[have] // width, cells.idx[have] % width
        lon, lat = t.c + (c + 0.5) * t.a, t.f + (r + 0.5) * t.e
        k = np.cos(np.radians(np.nanmean(lat)))
        tree = cKDTree(np.column_stack([lon * k, lat]))
        rp = geoms[~owned].representative_point()
        _, j = tree.query(np.column_stack([rp.x.to_numpy() * k, rp.y.to_numpy()]))
        tgt = lab[have[j]]
        uid = units.unit_id.to_numpy()
        merge = dict(zip(uid[~owned], uid[tgt.astype(np.int64) - 1]))
        info["units_without_cells"] = int((~owned).sum())
    del cells
    return lab, merge, info


def run():
    from pipeline.build import AdapterResult
    import gc
    states = {f"{i:02d}" for i in range(1, 57)} - {"03", "07", "14", "43", "52"}
    out, info, xw, pl = build(states)
    out, ainfo = acs_split(out, xw)
    info["acs"] = ainfo
    counts = to_counts(out, xw)
    del out
    units = tract_units(states, pl)
    gc.collect()
    lab, merge, linfo = label_cells("USA", units)
    info["labelling"] = linfo
    if merge:  # counts of cell-less tracts move to their neighbour (same county for rescaling purposes)
        counts["unit_id"] = counts.unit_id.map(lambda u: merge.get(u, u))
        counts = counts.groupby(["unit_id", "group_id"], as_index=False).agg(
            count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"),
            source_id=("source_id", "first"), year=("year", "first"))
    ut = pd.DataFrame(units.drop(columns="geometry"))
    ut["label"] = np.arange(1, len(ut) + 1, dtype=np.uint32)
    ut["merged_into"] = ut.unit_id.map(lambda u: merge.get(u, u))
    log.info("USA allocation: %s", info)
    return AdapterResult(counts=counts, labels=lab, label_units=ut, meta={
        "sources": ["2020 Census Detailed DHC-A T01001 (tract)", "2020 Census P.L. 94-171 P1/P2 (tract)",
                    "ACS 2020-2024 5-year B04006/B04007 (tract)"],
        "allocation": info})
