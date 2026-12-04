"""Hungary: Census 2022 (KSH), nationality by járás and settlement (city detail, Dec 2026).

Source: the KSH census database (nepszamlalas2022.ksh.hu/adatbazis), dataflow WBS003 "Population
data by settlement", 2022: for every county, járás (district; Budapest's 23 kerületek are járás
001-023) and settlement, the population and the number belonging to each of the 13 domestic
nationalities "based on all questions" (ethnicity, mother tongue, language used with family and
friends; BEG_*), Hungarian, other and no answer (BEG_NA). Same basis as national table 1.1.6.2
used before (Roma 209,909, Germans 142,551): the national totals are identical.

Counting units: the 174 járás and Budapest's 23 districts (197 units), with the county as rescale
group (D-014: the grid is matched per county, the census split between járás is kept). Placement
inside each unit: the 3,154 settlements (`fine_labels` / `fine_counts`, `pipeline.build.refine_fine`,
after the overlays), so a minority is drawn in the villages where the census counts it (Swabian
villages in Baranya and Tolna, Slovaks in Pilis and Békés, Roma in the Ormánság and Cserehát).
Budapest's districts have no finer table.

Suppression: KSH blanks small cells (OBS_STATUS Q). A blank járás value is the county value minus
the published járás of that county, shared among the blank ones by population; a blank settlement
value likewise from its (recovered) járás. Group totals are exact at county level.

Counting rule (unchanged): Hungary allows two nationalities and most minority members also declared
Hungarian; a person belonging to a minority is counted in the minority only (the overlap is not
published by area). Hungarian = population - the 13 minorities - no answer (BEG_NA, now published
per area instead of a national-proportion split). "Other" nationalities (BEG_O, incl. people who
speak a foreign language with family) stay in the Hungarian residual, as before.
Roma include Boyash (beás): the census category is "cigány (romani, beás)"; the taxonomy has no
Boyash leaf.

Roma undercount: the minorities overlay (taxonomy/overlays/minorities.csv, CoE estimate 750,000)
turns Hungarians into Roma in each county, spread over the county's járás by their Hungarian counts.
refine_fine places each group by its own settlement weights, so without care the added Roma would
go to the Roma settlements while the Hungarians they replaced stayed where Hungarians live, and Roma
villages would swell (+30-50% population). The Hungarian placement weights therefore anticipate the
overlay: in each járás, the expected conversions are removed from the Hungarian weights of its
settlements in proportion to their census Roma (`anticipate_roma`). Weights only; counts unchanged.

Polygons: GISCO LAU 2024 (settlements; GISCO_ID = "HU_" + KSH code), dissolved by járás; Budapest
(LAU HU_13578) replaced by the 23 kerület polygons of geoBoundaries HUN ADM2.
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "hun"
TABLE = RAW / "fine" / "ksh_nsz2022_settlement_ethnic.csv.gz"
LAU = ROOT / "data" / "raw" / "nor" / "LAU_RG_01M_2024_4326.gpkg"
ADM2 = RAW / "geoBoundaries-HUN-ADM2.geojson"
ISO3 = "HUN"
SOURCE_ID = "HUN"
YEAR = 2022
MINORITIES = {  # BEG code -> crosswalk source_code
    "BEG_BU": "bolgár", "BEG_GI": "cigány (roma)", "BEG_GR": "görög", "BEG_CR": "horvát", "BEG_PO": "lengyel",
    "BEG_GE": "német", "BEG_AR": "örmény", "BEG_RO": "román", "BEG_RU": "ruszin", "BEG_SE": "szerb",
    "BEG_SK": "szlovák", "BEG_SL": "szlovén", "BEG_UK": "ukrán"}
NA_CODE, HU_CODE = "nem válaszolt", "magyar (residual)"
COLS = [*MINORITIES, "BEG_NA", "T"]
ROMAN = {"I": 1, "V": 5, "X": 10}


def _roman(s: str) -> int:
    v = [ROMAN[ch] for ch in s]
    return sum(-a if a < b else a for a, b in zip(v, v[1:] + [0]))


def _recover(child: pd.DataFrame, parent: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Fill blank (suppressed) child cells: parent value minus the published children, shared among
    the blank children by population T."""
    out = child.copy()
    info = {}
    for col in COLS:
        blank = out[col].isna()
        if not blank.any():
            continue
        pub = out.groupby("parent")[col].sum(min_count=1).reindex(parent.index).fillna(0.0)
        rem = (parent[col] - pub).clip(lower=0.0)
        par = out.loc[blank, "parent"]
        w = out.loc[blank, "T"].fillna(1.0).clip(lower=1.0)
        wsum = w.groupby(par).transform("sum")
        out.loc[blank, col] = rem.reindex(par).to_numpy() * (w / wsum).to_numpy()
        info[col] = round(float(out.loc[blank, col].sum()))
    return out, info


def read_table() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    d = pd.read_csv(TABLE, dtype={"TERUL_GEO5": str, "parent": str}).set_index("TERUL_GEO5")
    country = d.loc["HU"]
    county = d[d.index.str.match(r"^HU\d{3}$")]
    jaras = d[d.index.str.match(r"^\d{3}$")].copy()
    settl = d[d.index.str.match(r"^\d{5}$") & d.parent.str.match(r"^\d{3}$", na=False)].copy()
    if abs(county["T"].sum() - country["T"]) > 0.5 or county[COLS].isna().any().any():
        raise ValueError("unexpected county rows")
    jaras, ji = _recover(jaras, county)
    settl, si = _recover(settl, jaras)
    for col in COLS:
        if abs(jaras[col].sum() - country[col]) > 1:
            raise ValueError(f"járás {col} {jaras[col].sum()} vs national {country[col]}")
    info = {"recovered_jaras_cells": ji, "recovered_settlement_cells": si,
            "population": float(country["T"]), "roma": float(country["BEG_GI"])}
    return jaras, settl, info


def long_counts(t: pd.DataFrame) -> pd.DataFrame:
    """Area x nationality (wide) -> long (area, source_code, n), Hungarian as the residual."""
    parts = [pd.DataFrame({"area": t.index, "source_code": code, "n": t[col].to_numpy()}) for col, code in MINORITIES.items()]
    parts.append(pd.DataFrame({"area": t.index, "source_code": NA_CODE, "n": t["BEG_NA"].to_numpy()}))
    hu = t["T"] - t[list(MINORITIES)].sum(axis=1) - t["BEG_NA"]
    parts.append(pd.DataFrame({"area": t.index, "source_code": HU_CODE, "n": hu.clip(lower=0).to_numpy()}))
    out = pd.concat(parts, ignore_index=True)
    return out[out.n > 0]


def anticipate_roma(settl: pd.DataFrame, jaras: pd.DataFrame) -> tuple[pd.Series, dict]:
    """Hungarian placement weight per settlement after the expected Roma overlay conversions."""
    import csv
    import re
    rows = [r for r in csv.DictReader((ROOT / "taxonomy" / "overlays" / "minorities.csv").open(encoding="utf-8"))
            if r["iso3"] == ISO3 and r["group_id"] == "eeu.roma"]
    hu = settl["T"] - settl[list(MINORITIES)].sum(axis=1) - settl["BEG_NA"]
    if not rows:
        return hu.clip(lower=0), {}
    cited = next(float(m.group(1).replace(",", "")) for r in rows
                 if (m := re.search(r"Cited total\s*([\d,\.]+)", r.get("note") or "")))
    county = jaras["parent"]
    cname = {c: n for c, n in zip(county.unique(), county.unique())}
    d = pd.read_csv(TABLE, dtype={"TERUL_GEO5": str}, usecols=["TERUL_GEO5", "name"]).set_index("TERUL_GEO5")["name"]
    region = {c: ("Pest" if c == "HU110" else d[c].replace(" vármegye", "")) for c in cname}
    jhu = jaras["T"] - jaras[list(MINORITIES)].sum(axis=1) - jaras["BEG_NA"]
    jreg = county.map(region)
    # the overlay's starting point: census Roma plus their share of the no-answers (resolve)
    have = float((jaras["BEG_GI"] * jaras["T"] / (jaras["T"] - jaras["BEG_NA"])).sum())
    people = {r["place_name"]: float(r["people"]) for r in rows}
    need = max(cited - have, 0.0)
    add_reg = {k: need * v / sum(people.values()) for k, v in people.items()}
    add_j = jhu / jhu.groupby(jreg).transform("sum") * jreg.map(add_reg).fillna(0.0)
    roma_j = settl.groupby("parent")["BEG_GI"].transform("sum")
    take = settl["parent"].map(add_j).fillna(0.0) * np.where(roma_j > 0, settl["BEG_GI"] / roma_j.where(roma_j > 0, 1), 0.0)
    out = (hu - take).clip(lower=0)
    return out, {"roma_overlay_expected": round(need), "hungarian_weight_removed": round(float((hu - out).sum())),
                 "short": round(float((take - (hu - out)).sum()))}


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def to_groups(long: pd.DataFrame) -> pd.DataFrame:
    m = long.merge(crosswalk(), on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk lacks {sorted(m[m.group_id.isna()].source_code.unique())}")
    m["count"] = m.n * m.share
    return m


def polygons(settl: pd.DataFrame) -> tuple[gpd.GeoDataFrame, gpd.GeoDataFrame]:
    """Settlement polygons (incl. Budapest's districts) and járás polygons (dissolved)."""
    lau = gpd.read_file(LAU, where="CNTR_CODE='HU'")[["GISCO_ID", "geometry"]]
    lau["code"] = lau.GISCO_ID.str[3:]
    lau = lau[lau.code != "13578"]                                   # Budapest as one LAU
    adm = gpd.read_file(ADM2)[["shapeName", "geometry"]]
    adm = adm[adm.shapeName.str.endswith("kerület")].copy()
    adm["jaras"] = adm.shapeName.str.extract(r"^([IVX]+)\.")[0].map(_roman).map(lambda n: f"{n:03d}")
    bud = settl[settl.parent.isin(adm.jaras)].reset_index()[["TERUL_GEO5", "parent"]]
    adm = adm.merge(bud, left_on="jaras", right_on="parent").rename(columns={"TERUL_GEO5": "code"})
    s = pd.concat([lau[["code", "geometry"]], adm[["code", "geometry"]]], ignore_index=True)
    s = gpd.GeoDataFrame(s, geometry="geometry", crs=4326)
    s["geometry"] = s.geometry.make_valid()
    miss = sorted(set(settl.index) ^ set(s.code))
    if miss:
        raise ValueError(f"settlements without polygon or row: {miss[:10]}")
    s["jaras"] = s.code.map(settl["parent"])
    j = s.dissolve(by="jaras", as_index=False)[["jaras", "geometry"]]
    return s.reset_index(drop=True), j


def run():
    from pipeline.build import AdapterResult
    from pipeline.finesplit import polygon_fine_labels
    jaras, settl, info = read_table()
    m = to_groups(long_counts(jaras))
    counts = m.rename(columns={"area": "unit_id"})[["unit_id", "group_id", "count", "basis", "confidence"]].copy()
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    s, j = polygons(settl)
    j["unit_id"] = j.jaras
    j["name"] = j.jaras.map(jaras["name"])
    j["admin_level"] = 2
    j["source_pop"] = j.jaras.map(jaras["T"])
    j["rescale_group"] = j.jaras.map(jaras["parent"])                 # county (HUxxx); Budapest HU110
    units = j[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]]
    # placement inside each járás by settlement (refine_fine, after the overlays)
    flab, finfo = polygon_fine_labels(ISO3, s.geometry)
    sub_of = pd.Series(np.arange(1, len(s) + 1), index=s.code)
    hu_w, ainfo = anticipate_roma(settl, jaras)
    lf = long_counts(settl)
    hu_rows = lf.source_code == HU_CODE
    lf.loc[hu_rows, "n"] = lf.loc[hu_rows, "area"].map(hu_w).to_numpy()
    f = to_groups(lf[lf.n > 0])
    fine_counts = pd.DataFrame({"sub": f.area.map(sub_of).to_numpy(), "group_id": f.group_id.to_numpy(),
                                "count": f["count"].to_numpy()})
    fine_counts = fine_counts.groupby(["sub", "group_id"], as_index=False)["count"].sum()
    meta = {"sources": ["KSH Census 2022 database, dataflow WBS003 (population data by settlement), V67"],
            "unit_level": "járás (174) + Budapest districts (23); rescale group county",
            "fine_level": "settlement (3,154) + Budapest districts, refine_fine after overlays",
            "boundaries": "GISCO LAU 2024 (settlements, dissolved to járás); geoBoundaries HUN ADM2 (Budapest kerületek)",
            "source_total": info["population"],
            "suppression": {k: v for k, v in info.items() if k.startswith("recovered")},
            "fine_labels": finfo, "roma_anticipation": ainfo,
            "method": "minorities = BEG_* (all questions); no answer = BEG_NA; Hungarian = population - minorities - no answer"}
    return AdapterResult(counts=counts, units=units, meta=meta, fine_labels=flab, fine_counts=fine_counts)
