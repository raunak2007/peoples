"""Canada: constrain each DA's ethnic-origin mix to its visible-minority and Indigenous-identity counts.

Ethnic origin (characteristics 1698-1948) is an ancestry question with several answers per person.
Read on its own it under-counts racialised groups whose members often give long-settled origins:
in North Preston (Nova Scotia), for example, most people are Black but many report "Canadian",
"Scottish" or "English". The census population-group question (visible minority, characteristics
1684-1697) and Indigenous identity (1403-1409) count those people directly, at the same DAs.

Method, per DA:
- Buckets: Not a visible minority minus Indigenous identity ("white"), First Nations, Métis, Inuk
  (multiple and n.i.e. Indigenous answers go to First Nations), and the twelve visible-minority
  categories. Bucket counts are scaled to the DA's 2021 population.
- Each bucket's people are split over the origins compatible with it (table COMPAT, by group and
  macro), in proportion to the DA's own origin responses plus K responses' worth of the census
  division's mix for that bucket (province, then Canada, if the CD has none). If no compatible
  origin is reported anywhere, the bucket's default leaf is used (e.g. Black -> Black Canadian).
- DAs without population-group data (suppressed) keep the plain origin method.
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[2] / "data" / "raw" / "can"
REGIONS = ["territories", "atlantic", "quebec", "ontario", "prairies", "bc"]
CACHE = RAW / "profile_popgroup_2021.parquet"
K = 5.0

CID = {1405: "fn", 1406: "metis", 1407: "inuk", 1408: "fn", 1409: "fn",
       1685: "sas", 1686: "chn", 1687: "blk", 1688: "fil", 1689: "arab", 1690: "lat", 1691: "sea",
       1692: "wasia", 1693: "kor", 1694: "jpn", 1695: "vm_nie", 1696: "vm_multi"}
NOT_VM, INDIG = 1697, 1403
BUCKETS = ["white", "fn", "metis", "inuk", "sas", "chn", "blk", "fil", "arab", "lat", "sea", "wasia",
           "kor", "jpn", "vm_nie", "vm_multi"]
DEFAULT = {"white": "edn.white_can", "fn": "ind.first_nations_unspecified", "metis": "mix.metis",
           "inuk": "ind.inuit", "sas": "sas.indian_unspecified", "chn": "eas.han.unspecified",
           "blk": "afd.black_canadian", "fil": "aun.filipino_unspecified", "arab": "mena.arab_unspecified",
           "lat": "mix.latino_unspecified", "sea": "msea.viet", "wasia": "iac.iranian_unspecified",
           "kor": "eas.korean_people", "jpn": "eas.japanese", "vm_nie": "mix.multiracial_other",
           "vm_multi": "mix.multiracial_other"}

# group-level compatibility (bucket -> weight); checked before the macro rules
GROUP_COMPAT = {
    "mix.metis": {"metis": 1},
    "ind.inuit": {"inuk": 1},
    "ind.maya_unspecified": {"lat": 1},
    "eeu.roma": {"white": 1},
    "mena.jewish_unspecified": {"white": 1, "wasia": 0.1, "arab": 0.1},
    "eas.korean_people": {"kor": 1, "vm_multi": 0.5},
    "eas.japanese": {"jpn": 1, "vm_multi": 0.5},
    "eas.unspecified": {"chn": 1, "kor": 1, "jpn": 1, "vm_multi": 0.5},
    "aun.unspecified": {"sea": 1, "chn": 1, "vm_multi": 0.5},
    "tbu.tibetan": {"sea": 1, "chn": 1, "vm_nie": 1},
    "tms.mongol.unspecified": {"vm_nie": 1, "chn": 1, "kor": 1},
    "sas.indo_caribbean": {"sas": 1, "vm_nie": 1, "vm_multi": 1},
    "sas.indo_fijian": {"sas": 1, "vm_nie": 1, "vm_multi": 0.5},
    "sas.indo_mauritian": {"sas": 1, "vm_nie": 1, "vm_multi": 0.5},
    "aun.malagasy_unspecified": {"blk": 1, "vm_nie": 1},
    "mena.assyrian": {"arab": 1, "wasia": 1, "white": 0.5},
    "mena.egyptian.copt": {"arab": 1, "white": 0.5},
    "iac.armenian_people": {"wasia": 1, "white": 1},
    "iac.turkish": {"wasia": 1, "white": 1},
    "mix.mulato_cub": {"lat": 1, "blk": 1, "vm_multi": 1},
    "afd.afro_cuban": {"blk": 1, "lat": 1},
}
FILIPINO = {"aun.filipino_unspecified", "aun.ilocano", "aun.other_philippine_highland"}
CHINESE = ("eas.han", "eas.taiwanese")
MACRO_COMPAT = {
    "european": {"white": 1},
    "south_asian": {"sas": 1, "vm_multi": 0.5},
    "african": {"blk": 1, "vm_multi": 0.5},
    "mena": {"arab": 1, "wasia": 0.2, "white": 0.3, "vm_multi": 0.3},
    "iranian_caucasian": {"wasia": 1, "white": 0.3, "vm_multi": 0.3},
    "central_asian": {"wasia": 1, "vm_nie": 1},
    "latam_mixed": {"lat": 1, "white": 0.5, "vm_multi": 0.5},
    "pacific": {"vm_nie": 1, "vm_multi": 0.5},
    "indigenous_american": {"fn": 1},
}


def compat(group_id: str, macro: str | None) -> dict[str, float]:
    if group_id in GROUP_COMPAT:
        return GROUP_COMPAT[group_id]
    if group_id in FILIPINO:
        return {"fil": 1, "vm_multi": 0.5}
    if group_id.startswith(CHINESE):
        return {"chn": 1, "vm_multi": 0.5}
    if macro == "southeast_asian":
        return {"sea": 1, "chn": 0.2, "vm_multi": 0.5}
    if macro == "east_asian":
        return {"chn": 1, "vm_multi": 0.5}
    return MACRO_COMPAT.get(macro or "", {})


def extract() -> pd.DataFrame:
    """Wide DA x bucket counts from ext_vm_<region>.csv, cut from the regional DA zips with
    unzip -p <zip> '*English_CSV_data_*.csv' | LC_ALL=C grep -E '^CENSUS_YEAR|"[0-9]+",(1|140[3-7]|168[4-9]|169[0-7]),"'
    (characteristics 1408-1409 are folded in as 1403 minus 1405-1407)."""
    if CACHE.exists():
        return pd.read_parquet(CACHE)
    rows = []
    for r in REGIONS:
        with open(RAW / f"ext_vm_{r}.csv", encoding="latin-1", newline="") as f:
            rd = csv.reader(f)
            next(rd)
            for x in rd:
                if x[3] not in ("Dissemination area", "Census division", "Province", "Territory"):
                    continue
                n = float(x[11]) if x[11] not in ("", "x", "F", "..", "...") else np.nan
                rows.append((x[2], x[3], int(x[8]), n))
    d = pd.DataFrame(rows, columns=["geo", "level", "cid", "n"]).drop_duplicates(["geo", "level", "cid"])
    w = d.pivot_table(index=["level", "geo"], columns="cid", values="n", aggfunc="first")
    out = pd.DataFrame(index=w.index)
    for b in BUCKETS:
        out[b] = 0.0
    for cid, b in CID.items():
        if cid in w:
            out[b] += w[cid].fillna(0)
    # Indigenous answers not in 1405-1407 (multiple / n.i.e.) -> First Nations
    named = w.reindex(columns=[1405, 1406, 1407]).fillna(0).sum(axis=1)
    out["fn"] = w.reindex(columns=[1405]).fillna(0)[1405] + (w[INDIG].fillna(0) - named).clip(lower=0)
    out["white"] = (w[NOT_VM] - w[INDIG].fillna(0)).clip(lower=0)
    out["ok"] = w[NOT_VM].notna()
    out = out.reset_index()
    out.to_parquet(CACHE)
    return out


def constrain(resp_g: pd.DataFrame, pop: pd.Series, macro_of: dict[str, str]) -> tuple[pd.DataFrame, pd.Index]:
    """resp_g: DA x group origin responses (crosswalk applied). Returns (DA x group persons for DAs
    with population-group data, index of those DAs)."""
    pg = extract()
    da = pg[pg.level == "Dissemination area"].set_index("geo")
    da = da[da.ok & (da[BUCKETS].sum(axis=1) > 0)]
    da = da.loc[da.index.intersection(pop.index)]
    V = da[BUCKETS].astype(float)
    V = V.div(V.sum(axis=1), axis=0).mul(pop.reindex(V.index), axis=0)

    groups = list(resp_g.columns)
    C = pd.DataFrame(0.0, index=groups, columns=BUCKETS)
    for g in groups:
        for b, wt in compat(g, macro_of.get(g)).items():
            C.loc[g, b] = wt

    R = resp_g.reindex(V.index).fillna(0.0)
    cd = R.index.str[:4]
    pr = R.index.str[:2]
    Rcd = R.groupby(cd).sum()
    Rpr = R.groupby(pr).sum()
    Rca = R.sum()
    out = np.zeros((len(V), len(groups) + len(BUCKETS)))
    Rv = R.to_numpy()
    for j, b in enumerate(BUCKETS):
        c = C[b].to_numpy()
        if not c.any():
            out[:, len(groups) + j] = V[b].to_numpy()
            continue
        own = Rv * c
        prior = np.zeros_like(own)
        # census-division prior, falling back to province, then Canada
        for lvl, agg, key in (("cd", Rcd, cd), ("pr", Rpr, pr)):
            A = (agg.to_numpy() * c)
            s = A.sum(axis=1, keepdims=True)
            A = np.divide(A, s, out=np.zeros_like(A), where=s > 0)
            pos = agg.index.get_indexer(key)
            sel = (prior.sum(axis=1) == 0)
            prior[sel] = A[pos[sel]]
        nat = Rca.to_numpy() * c
        if nat.sum() > 0:
            sel = prior.sum(axis=1) == 0
            prior[sel] = nat / nat.sum()
        w = own + K * prior
        s = w.sum(axis=1, keepdims=True)
        share = np.divide(w, s, out=np.zeros_like(w), where=s > 0)
        vb = V[b].to_numpy()[:, None]
        out[:, :len(groups)] += share * vb
        out[:, len(groups) + j] += np.where(s[:, 0] > 0, 0.0, V[b].to_numpy())
    cols = groups + [f"pg_default:{b}" for b in BUCKETS]
    res = pd.DataFrame(out, index=V.index, columns=cols)
    # merge default columns into their leaves
    for b in BUCKETS:
        col = f"pg_default:{b}"
        leaf = DEFAULT[b]
        if leaf not in res:
            res[leaf] = 0.0
        res[leaf] += res.pop(col)
    return res, V.index
