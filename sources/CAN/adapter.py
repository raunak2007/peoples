"""Canada: Census 2021 Census Profile (98-401-X2021006), ethnic or cultural origin at dissemination area.

The profile CSVs come from the Borealis (Scholars Portal Dataverse) mirror of Statistics Canada's
file, doi:10.5683/SP3/V8OZ4R (regional DA files). Only characteristic 1 (population 2021) and
1698-1948 (ethnic or cultural origin, 25% sample, total responses: 250 origins) are kept.

- Each DA's origin responses are scaled to the DA's 2021 population (brief section 5, total
  responses: k origins of one person each get 1/k on average).
- DAs whose origin data are suppressed (symbol "x") get their census division's origin mix,
  scaled to the DA population (confidence low).
- Boundaries: Statistics Canada's 2021 DA files and the geo.statcan.gc.ca query service are not
  reachable from this machine; the DA polygons are the 2016 DA file from ftp.maps.canada.ca
  (Natural Resources Canada mirror of Statistics Canada). 2021 DAs whose code exists in 2016 use
  that polygon. Within each census subdivision, 2021 DAs with new codes are pooled and placed on
  the union of the CSD's retired 2016 DA polygons; where a CSD has no retired polygon, the pooled
  counts are spread over the CSD's matched DAs in proportion to their population.
- rescale_group = census division (DECISIONS D-014).
"""
from __future__ import annotations

import csv
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "can"
SOURCE_ID = "CAN"
YEAR = 2021
REGIONS = ["territories", "atlantic", "quebec", "ontario", "prairies", "bc"]
CACHE = RAW / "profile_ethnic_2021.parquet"


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def extract() -> pd.DataFrame:
    """Long table (geo, level, csd, cid, n) from ext_<region>.csv (rows of chars 1 and 1698-1948).

    ext_<region>.csv was cut from the regional DA zip with
    unzip -p <zip> <csv> | LC_ALL=C grep -E '^CENSUS_YEAR|"[0-9]+",(1|169[89]|17..|18..|19[0-3].|194[0-8]),"'
    """
    if CACHE.exists():
        return pd.read_parquet(CACHE)
    rows = []
    for r in REGIONS:
        with open(RAW / f"ext_{r}.csv", encoding="latin-1", newline="") as f:
            rd = csv.reader(f)
            next(rd)
            csd = None
            for x in rd:
                lvl = x[3]
                if lvl == "Census subdivision":
                    csd = x[2]
                if lvl not in ("Dissemination area", "Census division"):
                    continue
                n = float(x[11]) if x[11] not in ("", "x", "F", "..", "...") else np.nan
                rows.append((x[2], "DA" if lvl == "Dissemination area" else "CD", csd if lvl == "Dissemination area" else None,
                             int(x[8]), n))
    d = pd.DataFrame(rows, columns=["geo", "level", "csd", "cid", "n"])
    d = d.drop_duplicates(["geo", "level", "cid"])
    d["cid"] = d.cid.astype("int16")
    d["n"] = d.n.astype("float32")
    d.to_parquet(CACHE)
    return d


def to_groups_popgroup(persons: pd.DataFrame, pop: pd.Series, xw: pd.DataFrame):
    """Origin persons (DA x origin code) -> DA x group, then constrain DAs with population-group data
    to their visible-minority / Indigenous-identity counts (popgroup.py). Returns the new table and an
    identity crosswalk on group ids."""
    from pipeline.taxonomy import macro_groups
    import importlib.util
    spec = importlib.util.spec_from_file_location("can_popgroup", HERE / "popgroup.py")
    PG = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(PG)
    constrain = PG.constrain
    M = xw.pivot_table(index="source_code", columns="group_id", values="share", aggfunc="sum").fillna(0.0)
    M.index = M.index.astype(int)
    M = M.reindex(index=persons.columns).fillna(0.0)
    pg = persons.dot(M)
    _, macro_of = macro_groups()
    con, idx = constrain(pg, pop, macro_of)
    pg = pg.reindex(columns=pg.columns.union(con.columns), fill_value=0.0)
    pg.loc[idx] = con.reindex(columns=pg.columns, fill_value=0.0).to_numpy()
    first = xw.drop_duplicates("group_id").set_index("group_id")
    xw2 = pd.DataFrame({"source_code": pg.columns, "source_label": pg.columns, "group_id": pg.columns, "share": 1.0})
    xw2["basis"] = xw2.group_id.map(first.basis).fillna("population group")
    xw2["confidence"] = xw2.group_id.map(first.confidence).fillna("medium")
    xw2["note"] = ""
    return pg, xw2, len(idx)


def da_counts(d: pd.DataFrame, origins: list[int]) -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    da = d[d.level == "DA"]
    wide = da.pivot_table(index="geo", columns="cid", values="n", aggfunc="first")
    pop = wide[1].fillna(0)
    csd = da.drop_duplicates("geo").set_index("geo").csd
    resp = wide.reindex(columns=origins).fillna(0)
    tot = resp.sum(axis=1)
    cdw = d[d.level == "CD"].pivot_table(index="geo", columns="cid", values="n", aggfunc="first").reindex(columns=origins).fillna(0)
    cd_mix = cdw.div(cdw.sum(axis=1), axis=0)
    have = tot > 0
    persons = resp[have].div(tot[have], axis=0).mul(pop[have], axis=0)
    supp = pop[(~have) & (pop > 0)]
    fill = cd_mix.reindex(supp.index.str[:4]).set_axis(supp.index).mul(supp, axis=0).fillna(0)
    persons["suppressed"] = 0.0
    fill["suppressed"] = 1.0
    out = pd.concat([persons, fill])
    return out, pop, csd


def run():
    from pipeline.build import AdapterResult
    xw = crosswalk()
    origins = sorted(int(c) for c in xw.source_code.unique())
    d = extract()
    persons, pop, csd = da_counts(d, origins)
    supp = persons.pop("suppressed")
    persons, xw, n_pg = to_groups_popgroup(persons, pop, xw)

    g = gpd.read_file(RAW / "dissemination_areas_en.gdb.zip", columns=["DAUID", "CSDUID", "CDUID", "CSDNAME"])
    g = g.to_crs(4326)
    matched = persons.index.isin(g.DAUID)
    # unit id per 2021 DA: own code if it exists in 2016, else "<CSD>-new"
    uid = pd.Series(np.where(matched, persons.index, "CSD" + csd.reindex(persons.index).fillna("x").values + "-new"), index=persons.index)
    retired = g[~g.DAUID.isin(persons.index)].copy()
    retired["unit_id"] = "CSD" + retired.CSDUID + "-new"
    pooled_ok = set(retired.unit_id)
    # CSDs with new DAs but no retired polygon: spread over the CSD's matched DAs by population
    orphan = uid[~matched & ~uid.isin(pooled_ok)]
    orphan_rows = persons.loc[orphan.index]
    persons_m = persons[~persons.index.isin(orphan.index)].copy()
    persons_m["unit_id"] = uid[persons_m.index]
    spread = []
    m_csd = csd.reindex(persons_m.index)
    is_matched = (persons_m.unit_id == persons_m.index).values
    unplaced = 0.0
    for c, idx in orphan.groupby(csd.reindex(orphan.index).fillna("x").values).groups.items():
        tgt = persons_m.index[(m_csd == c).values & is_matched]
        tot = orphan_rows.loc[idx].sum()
        if len(tgt) == 0:
            unplaced += float(tot.sum())
            continue
        w = pop.reindex(tgt).clip(lower=1)
        add = pd.DataFrame(np.outer(w / w.sum(), tot.values), index=tgt, columns=tot.index)
        add["unit_id"] = tgt
        spread.append(add)
    allp = pd.concat([persons_m] + spread)
    long = allp.groupby("unit_id").sum().reset_index().melt(id_vars="unit_id", var_name="source_code", value_name="n")
    long = long[long.n > 0]
    long["source_code"] = long.source_code.astype(str)
    sup_units = set(uid[supp[supp > 0].index])
    m = long.merge(xw.drop(columns=["source_label", "note"]), on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk.csv lacks {m[m.group_id.isna()].source_code.unique()[:5]}")
    m["count"] = m.n * m.share
    m.loc[m.unit_id.isin(sup_units), "confidence"] = "low"
    counts = m.groupby(["unit_id", "group_id"], as_index=False).agg(
        count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR

    upop = allp.drop(columns="unit_id").sum(axis=1).groupby(allp.unit_id).sum()
    keep = g[g.DAUID.isin(persons_m.unit_id)].rename(columns={"DAUID": "unit_id"})
    keep["name"] = keep.CSDNAME + " DA " + keep.unit_id
    pooled = retired[retired.unit_id.isin(set(uid))].dissolve(by="unit_id", as_index=False, aggfunc={"CDUID": "first", "CSDNAME": "first"})
    pooled["name"] = pooled.CSDNAME + " (2021 DAs with new codes)"
    units = pd.concat([keep[["unit_id", "name", "CDUID", "geometry"]], pooled[["unit_id", "name", "CDUID", "geometry"]]], ignore_index=True)
    units = gpd.GeoDataFrame(units, crs=4326)
    units["admin_level"] = 6
    units["rescale_group"] = units.CDUID
    units["source_pop"] = units.unit_id.map(upop).fillna(0)
    units = units[units.source_pop > 0][["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]]
    counts = counts[counts.unit_id.isin(units.unit_id)]
    meta = {"sources": ["Statistics Canada Census Profile 2021 98-401-X2021006 via Borealis", "DA 2016 boundaries via ftp.maps.canada.ca"],
            "source_pop_2021": float(pop.sum()), "das_2021": int(len(pop)), "das_suppressed_cd_mix": int((supp > 0).sum()),
            "pop_suppressed": float(pop[supp[supp > 0].index].sum()), "das_popgroup_constrained": n_pg,
            "das_new_code": int((~matched).sum()), "pop_new_code": float(pop.reindex(persons.index[~matched]).sum()),
            "pop_spread_in_csd": float(orphan_rows.sum().sum()), "pop_unplaced": unplaced,
            "pop_no_count": float(pop[(pop > 0) & ~pop.index.isin(persons.index)].sum())}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units, meta=meta)
