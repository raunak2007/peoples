"""Croatia: Census 2021 (DZS), ethnicity by town / municipality and Zagreb city district
(city detail, Dec 2026). Before: national targets only (Tier 4 homeland model).

Source: DZS, "Popis 2021 - stanovništvo po gradovima/općinama" (dzs.gov.hr), table 1 "Stanovništvo
prema narodnosti po gradovima/općinama": 22 ethnicities + Jews, other, regional affiliation,
declared religion, not classified, not declared, unknown, for the 555 towns / municipalities and
the City of Zagreb's 17 city districts (gradske četvrti).

Units: 555 towns and municipalities (GISCO LAU 2024 HR, matched by name; the three duplicated names
by population) plus the City of Zagreb as one unit. Inside Zagreb, dots are placed by city district
with `refine_fine` after the overlays (district polygons: Grad Zagreb open data, "Gradske četvrti"
RPJ_GC, 2025), each group by its own census distribution; the other groups' weights anticipate the
Roma overlay's conversions (as in HUN and SRB). National totals are the same census as
national_targets.csv.
"""
from __future__ import annotations

import csv
import re
import unicodedata
from pathlib import Path

import geopandas as gpd
import numpy as np
import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "hrv" / "fine"
TABLE = RAW / "popis_2021-stanovnistvo_po_gradovima_opcinama.xlsx"
ZG = RAW / "zagreb_gc" / "RPJ_GC.shp"
LAU = ROOT / "data" / "raw" / "nor" / "LAU_RG_01M_2024_4326.gpkg"
ISO3 = "HRV"
SOURCE_ID = "HRV"
YEAR = 2021
COLS = {7: "Croats", 9: "Albanians", 11: "Austrians", 13: "Bosniaks", 15: "Bulgarians", 17: "Montenegrins", 19: "Czechs",
        21: "Hungarians", 23: "Macedonians", 25: "Germans", 27: "Poles", 29: "Roma", 31: "Romanians", 33: "Russians",
        35: "Ruthenians", 37: "Slovaks", 39: "Slovenians", 41: "Serbs", 43: "Italians", 45: "Turks", 47: "Ukrainians",
        49: "Vlachs", 51: "Jews", 53: "Other", 55: "Regional", 57: "Religion", 59: "NotClassified", 61: "NotDeclared", 63: "Unknown"}
ZAGREB = "HR_ZAGREB"


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s).replace("đ", "dj")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]+", " ", s).strip()


def read_table() -> pd.DataFrame:
    ws = openpyxl.load_workbook(TABLE, read_only=True)["1."]
    rows = list(ws.iter_rows(values_only=True))
    if rows[8][5] != 3871833:
        raise ValueError("unexpected national row")
    out = []
    for r in rows[9:]:
        if not r[4]:
            continue
        vals = {k: (0 if r[i] in (None, "-", "z") else int(r[i])) for i, k in COLS.items()}
        out.append({"county": r[0], "kind": r[1], "name": str(r[4]).strip(), "T": int(r[5]), **vals})
    d = pd.DataFrame(out)
    if d["T"].sum() != 3871833:
        raise ValueError(f"towns, municipalities and Zagreb districts sum to {d['T'].sum()}")
    return d


def match(d: pd.DataFrame, g: gpd.GeoDataFrame) -> pd.Series:
    """Table row (towns / municipalities) -> GISCO_ID; duplicated names by closest LAU population."""
    m = d[d.kind != "Gradska četvrt"].copy()
    m["key"] = m.name.map(norm)
    g = g.assign(key=g.LAU_NAME.map(norm))
    out = {}
    for i, r in m.iterrows():
        cand = g[g.key == r.key]
        if len(cand) == 0:
            raise ValueError(f"no LAU for {r['name']}")
        out[i] = cand.iloc[(cand.POP_2024 - r["T"]).abs().argsort()].GISCO_ID.iloc[0]
    s = pd.Series(out)
    if s.duplicated().any():
        raise ValueError(f"LAU matched twice: {s[s.duplicated()].tolist()}")
    return s


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def anticipate_roma(z: pd.DataFrame) -> tuple[pd.Series, dict]:
    """Factor (<= 1) on the non-Roma placement weights of each Zagreb district: removes the Roma the
    minorities overlay is expected to add in the City of Zagreb, in proportion to census Roma."""
    rows = [r for r in csv.DictReader((ROOT / "taxonomy" / "overlays" / "minorities.csv").open(encoding="utf-8"))
            if r["iso3"] == ISO3 and r["group_id"] == "eeu.roma"]
    row = [r for r in rows if r["place_name"] == "City of Zagreb"]
    if not row:
        return pd.Series(1.0, index=z.index), {}
    cited = next(float(x.group(1).replace(",", "")) for r in rows if (x := re.search(r"Cited total\s*([\d,\.]+)", r.get("note") or "")))
    nat_roma = 17980.0
    add = float(row[0]["people"]) * max(cited - nat_roma, 0) / sum(float(r["people"]) for r in rows)
    take = add * z.Roma / z.Roma.sum()
    return (1 - take / (z["T"] - z.Roma)).clip(lower=0.05), {"zagreb_roma_expected": round(add)}


def run():
    from pipeline.build import AdapterResult
    from pipeline.finesplit import polygon_fine_labels
    d = read_table()
    g = gpd.read_file(LAU, where="CNTR_CODE='HR'")[["GISCO_ID", "LAU_NAME", "POP_2024", "geometry"]]
    g["geometry"] = g.geometry.make_valid()
    mun = d[d.kind != "Gradska četvrt"].copy()
    mun["unit"] = match(d, g)
    zsum = d[d.kind == "Gradska četvrt"][["T", *COLS.values()]].sum()       # the City of Zagreb = its districts
    mun = pd.concat([mun, pd.DataFrame([{**zsum.to_dict(), "unit": ZAGREB, "name": "Grad Zagreb", "kind": "Grad"}])], ignore_index=True)
    xw = crosswalk()
    cats = list(COLS.values())
    long = mun.melt(id_vars=["unit"], value_vars=cats, var_name="source_code", value_name="n")
    long = long[long.n > 0].merge(xw, on="source_code", how="left")
    long["count"] = long.n * long.share
    counts = long.rename(columns={"unit": "unit_id"})[["unit_id", "group_id", "count", "basis", "confidence"]].copy()
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    g["unit_id"] = g.GISCO_ID.where(g.LAU_NAME != "Grad Zagreb", ZAGREB)
    units = g.merge(mun[["unit", "T"]], left_on="unit_id", right_on="unit")
    units = gpd.GeoDataFrame({"unit_id": units.unit_id, "name": units.LAU_NAME, "admin_level": 2, "source_pop": units["T"]},
                             geometry=units.geometry, crs=4326)
    # fine units: Zagreb's 17 city districts; every other unit is its own single fine unit (so that no
    # cell of a neighbouring municipality carries only a Zagreb label)
    zg = gpd.read_file(ZG).to_crs(4326)
    z = d[d.kind == "Gradska četvrt"].copy()
    z["key"] = z.name.map(norm)
    zg["key"] = zg.JMS_IME.map(norm)
    z = z.merge(zg[["key", "geometry"]], on="key", how="left")
    if z.geometry.isna().any() or len(z) != 17:
        raise ValueError("Zagreb districts do not match")
    fac, ainfo = anticipate_roma(z)
    z["fac"] = z.index.map(fac)
    other = mun[mun.unit != ZAGREB].merge(g[["GISCO_ID", "geometry"]], left_on="unit", right_on="GISCO_ID").assign(fac=1.0)
    fu = pd.concat([z, other], ignore_index=True)
    flab, finfo = polygon_fine_labels(ISO3, gpd.GeoSeries(fu.geometry, crs=4326), max_km=5.0)
    zl = fu.reset_index(names="sub").melt(id_vars=["sub", "fac"], value_vars=cats, var_name="source_code", value_name="n")
    zl = zl[zl.n > 0].merge(xw, on="source_code")
    zl["count"] = zl.n * zl.share * np.where(zl.group_id == "eeu.roma", 1.0, zl.fac)
    fine_counts = pd.DataFrame({"sub": zl["sub"] + 1, "group_id": zl.group_id, "count": zl["count"]}).groupby(
        ["sub", "group_id"], as_index=False)["count"].sum()
    meta = {"sources": ["DZS Census 2021, population by towns/municipalities, table 1 (ethnicity)",
                        "Grad Zagreb open data: Gradske četvrti (RPJ_GC, 2025)"],
            "unit_level": "town / municipality (555) + City of Zagreb; GISCO LAU 2024",
            "fine_level": "Zagreb's 17 city districts, refine_fine after overlays",
            "fine_labels": finfo, **ainfo, "source_total": 3871833, "units": int(len(units))}
    return AdapterResult(counts=counts, units=units, meta=meta, fine_labels=flab, fine_counts=fine_counts)
