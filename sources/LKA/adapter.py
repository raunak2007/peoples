"""Sri Lanka: Census of Population and Housing 2024, table A6 (ethnicity by DS division).

Department of Census and Statistics (DCS), A6 *Population by ethnicity and district according to
Divisional Secretary's Division, 2024*: 340 DS divisions in 25 districts, ten ethnic groups, exact
counts (national 21,781,800 = Table 6.1.8 of the final report, which `national_targets.csv` cites).

Units are geoBoundaries LKA ADM3 (330 DS divisions, OCHA ROAP / Survey Department 2020, CC BY 3.0
IGO). A6 names are matched to the polygons within each district (district from geoBoundaries ADM2 by
representative point): normalised names first, then `ALIAS`, then difflib >= 0.75 among the
district's leftovers. Ten DS divisions created after 2020 have no polygon and are merged with the
division they were carved from (`PARENT`); the grid/census ratios of the parents confirm each
choice (NOTES.md). The census's own district totals are the rescale groups (D-014).
"""
from __future__ import annotations

import difflib
import re
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "lka"
SOURCE_ID = "LKA_CPH2024_A6"
YEAR = 2024

# A6 columns 3..12 in table order
GROUPS = ["sas.sinhalese", "dsa.sri_lankan_tamil", "dsa.malaiyaha_tamil", "dsa.sri_lankan_moor", "mix.burgher",
          "aun.malay", "dsa.sri_lankan_chetty", "dsa.bharatha", "dsa.vedda", "unk.no_response"]
CONF = {"unk.no_response": "low"}

# A6 name -> geoBoundaries name where spelling differs beyond what difflib resolves safely
ALIAS = {
    "Kandy Four Gravets & Gangawata Korale": "Gangawata Korale",
    "Trincomalee Town and Gravets": "Town & Gravets",
    "Galle Four Gravets": "Galle4Gravets",
    "Ambanganga Korale": "Ambanganga",
    "Laggala-Pallegama": "Laggala",
    "Verugal (Eachchilampattu)": "Verugal",
    "Valikamam North": "Valikamam North (Thllippalai)",
    "Weligam": "Weligama",
}
# DS divisions created after the 2020 boundaries -> the 2020 polygon (geoBoundaries name) they were carved from
PARENT = {
    ("Ampara", "Kalmunai North Sub"): "Kalmunai",
    ("Galle", "Wanduramba"): "Baddegama",
    ("Galle", "Madampagama"): "Hikkaduwa",
    ("Galle", "Rathgama"): "Hikkaduwa",
    ("Nuwara Eliya", "Kothmale West"): "Kothmale",
    ("Nuwara Eliya", "Kothmale East"): "Kothmale",
    ("Nuwara Eliya", "Mathurata"): "Hanguranketa",
    ("Nuwara Eliya", "Nildandahinna"): "Walapane",
    ("Nuwara Eliya", "Thalawakele"): "Nuwara Eliya",
    ("Nuwara Eliya", "Norwood"): "Ambagamuwa",
    ("Ratnapura", "Kalthota"): "Balangoda",
}
DISTRICT_ALIAS = {"Moneragala": "Monaragala"}


def norm(s: str) -> str:
    return re.sub(r"[^a-z]", "", str(s).lower())


def read_a6() -> pd.DataFrame:
    x = pd.read_excel(RAW / "fine" / "CPH2024_A6_ethnicity_by_DS.xlsx", header=None)
    x = x[x[1].notna() & pd.to_numeric(x[2], errors="coerce").notna()]
    x["name"] = x[1].astype(str).str.split("\n").str[-1].str.strip()
    rows, dist, national = [], None, None
    for r in x.itertuples(index=False):
        name = r[-1]
        vals = [int(v) for v in r[2:13]]
        if name.endswith("Sri Lanka"):
            national = vals
            continue
        if "District" in name:
            dist = name.replace("District", "").strip()
            continue
        rows.append([DISTRICT_ALIAS.get(dist, dist), name] + vals)
    d = pd.DataFrame(rows, columns=["district", "ds", "total"] + GROUPS)
    if (d[GROUPS].sum(axis=1) != d.total).any():
        raise ValueError("A6: groups do not sum to totals")
    if national is None or int(d.total.sum()) != national[0]:
        raise ValueError(f"A6: DS divisions sum to {d.total.sum()}, national {national}")
    return d


def read_units() -> gpd.GeoDataFrame:
    g = gpd.read_parquet(RAW / "bound" / "geoBoundaries-LKA-ADM3.parquet").to_crs(4326).reset_index(drop=True)
    a2 = gpd.read_file(RAW / "bound" / "geoBoundaries-LKA-ADM2_simplified.geojson").to_crs(4326)
    a2["district"] = a2.shapeName.str.replace(" District", "", regex=False)
    rp = g.copy()
    rp["geometry"] = g.representative_point()
    j = gpd.sjoin(rp, a2[["district", "geometry"]], how="left", predicate="within")
    g["district"] = j.groupby(level=0).district.first()
    if g.district.isna().any():
        raise ValueError(f"LKA ADM3 without district: {g[g.district.isna()].shapeName.tolist()}")
    return g


def match(d: pd.DataFrame, g: gpd.GeoDataFrame) -> tuple[pd.Series, dict]:
    """A6 row -> geoBoundaries shapeID."""
    out = pd.Series(index=d.index, dtype=object)
    info: dict = {"fuzzy": {}, "merged_new_divisions": {}}
    for dist, rows in d.groupby("district"):
        gd = g[g.district.map(norm) == norm(dist)]
        if gd.empty:
            raise ValueError(f"no ADM3 polygons for district {dist}")
        by = {norm(n): sid for n, sid in zip(gd.shapeName, gd.shapeID)}
        left = dict(by)
        pending = []
        for i, ds in zip(rows.index, rows.ds):
            if (dist, ds) in PARENT:
                continue
            k = norm(ALIAS.get(ds, ds))
            if k in by:
                out[i] = by[k]
                left.pop(k, None)
            else:
                pending.append(i)
        bare = {norm(re.sub(r"\(.*?\)", "", gd.set_index("shapeID").at[sid, "shapeName"])): k for k, sid in left.items()}
        still = []
        for i in pending:
            k = norm(re.sub(r"\(.*?\)", "", rows.at[i, "ds"]))
            if k in bare and bare[k] in left:
                out[i] = left.pop(bare[k])
            else:
                still.append(i)
        for i in still:
            ds = rows.at[i, "ds"]
            cand = difflib.get_close_matches(norm(ds), list(left), n=1, cutoff=0.75)
            if not cand:
                raise ValueError(f"LKA: no polygon for {dist} / {ds}; left {list(left)}")
            out[i] = left.pop(cand[0])
            info["fuzzy"][f"{dist}/{ds}"] = gd.set_index("shapeID").at[out[i], "shapeName"]
        for i, ds in zip(rows.index, rows.ds):
            if (dist, ds) in PARENT:
                p = PARENT[(dist, ds)]
                out[i] = by[norm(p)]
                left.pop(norm(p), None)
                info["merged_new_divisions"][f"{dist}/{ds}"] = p
        if left:
            info.setdefault("polygons_without_rows", []).extend(gd.set_index("shapeID").loc[list(left.values()), "shapeName"])
    return out, info


def run():
    from pipeline.build import AdapterResult
    d = read_a6()
    g = read_units()
    d["unit_id"], info = match(d, g)
    long = d.melt(id_vars=["unit_id", "district"], value_vars=GROUPS, var_name="group_id", value_name="count")
    long = long.groupby(["unit_id", "district", "group_id"], as_index=False)["count"].sum()
    long = long[long["count"] > 0]
    long["basis"] = "self_id"
    long["confidence"] = long.group_id.map(CONF).fillna("high")
    long["source_id"] = SOURCE_ID
    long["year"] = YEAR
    pop = d.groupby("unit_id").total.sum()
    names = d.groupby("unit_id").ds.apply(lambda s: " + ".join(s))
    u = g[g.shapeID.isin(pop.index)].rename(columns={"shapeID": "unit_id"})
    u["name"] = u.unit_id.map(names)
    u["admin_level"] = 3
    u["source_pop"] = u.unit_id.map(pop).astype(float)
    u["rescale_group"] = u.district
    info["ds_divisions"] = int(len(d))
    info["units"] = int(len(u))
    meta = {"sources": ["DCS Sri Lanka, Census of Population and Housing 2024, table A6 (ethnicity by DS division)",
                        "geoBoundaries LKA ADM3 / ADM2 (OCHA ROAP, Survey Department of Sri Lanka, 2020)"], **info}
    return AdapterResult(counts=long[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=u[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], meta=meta)
