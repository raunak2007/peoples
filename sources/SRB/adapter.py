"""Serbia: Census 2022 (RZS), ethnicity by municipality and city municipality (city detail, Dec 2026).
Before: national targets only (Tier 4 homeland model).

Source: RZS, Popis 2022, Excel table 1 "Становништво према националној припадности и полу, по
општинама и градовима" (popis2022.stat.gov.rs, /media/31324/...xlsx): 24 ethnicities + other,
regional affiliation, did not declare, unknown, by region, area (oblast), city and municipality,
including Belgrade's 17 and Niš's 5 city municipalities and the cities' sub-municipalities (Užice /
Sevojno, Vranje / Vranjska Banja, Požarevac / Kostolac). Rows with sex 'С' (both sexes) are used.
Kosovo is not covered by the census (as before).

Units: the 146 municipalities outside Belgrade and Niš, plus the cities of Belgrade (17 city
municipalities) and Niš (5) as one unit each; all 168 are GISCO LAU 2024 (RS) polygons, matched by
Latin name. Inside Belgrade and Niš the dots are placed by city municipality with `refine_fine`
after the overlays (each group by its own census distribution over the city municipalities). The
reason: the minorities overlay raises Roma from the census 131,936 to the CoE 600,000 by district
radius, taking people from the donors in proportion to their counts; with city municipalities as
units, the added Roma (two thirds of Belgrade's Roma dots) were spread like Serbs and Belgrade's
Roma D fell to 0.11 (census 0.29). As in HUN, the other groups' placement weights anticipate the
conversion (`anticipate_roma`), so Roma-heavy city municipalities do not swell.
No settlement-level ethnicity table exists in the 2022 Excel set; elsewhere dots are placed inside
each municipality by the WorldPop grid. Categories map as in national_targets.csv; Goranci now have
their leaf (before: unk.no_response). National totals are the same census.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import geopandas as gpd
import numpy as np
import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "srb" / "fine"
TABLE = RAW / "1_stanovnistvo-prema-nacionalnoj-pripadnosti-i-polu.xlsx"
LAU = ROOT / "data" / "raw" / "nor" / "LAU_RG_01M_2024_4326.gpkg"
ISO3 = "SRB"
SOURCE_ID = "SRB"
YEAR = 2022
COLS = ["Serbs", "Albanians", "Bosniaks", "Bulgarians", "Bunjevci", "Vlachs", "Goranci", "Yugoslavs", "Hungarians",
        "Macedonians", "Muslims", "Germans", "Roma", "Romanians", "Russians", "Ruthenians", "Slovaks", "Slovenians",
        "Ukrainians", "Croats", "Montenegrins", "Other", "Regional", "Undeclared", "Unknown"]   # columns 3..27


def norm(s: str) -> str:
    s = s.replace("đ", "dj").replace("Đ", "Dj")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]+", " ", s).strip()


def read_table() -> pd.DataFrame:
    """Every entity row (both sexes) with its Latin name and the city it belongs to."""
    ws = openpyxl.load_workbook(TABLE, read_only=True)["Sheet1"]
    rows, city = [], None
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if i < 2 or r[1] != "С":
            continue
        cyr = str(r[0]).strip()
        if cyr in ("Градска", "Остала"):
            continue
        lat = re.sub(r"\s+", " ", str(r[30])).strip()
        if lat.startswith("Grad ") or "Grad Beograd" in lat:
            city = lat.replace("Beogradska oblast (Grad Beograd)", "Grad Beograd")
        elif "oblast" in lat or "region" in lat.lower() or lat.startswith(("SRBIJA", "REPUBLIC")):
            city = None
        vals = [0 if v in (None, "-") else int(v) for v in r[3:28]]
        rows.append({"row": i, "name_cyr": cyr, "name": lat, "city": city, "T": int(r[2]), **dict(zip(COLS, vals))})
    d = pd.DataFrame(rows)
    if d.iloc[0]["T"] != 6647003:
        raise ValueError("unexpected national row")
    return d


def lau_units() -> gpd.GeoDataFrame:
    g = gpd.read_file(LAU, where="CNTR_CODE='RS'")[["GISCO_ID", "LAU_NAME", "geometry"]]
    g["geometry"] = g.geometry.make_valid()
    return g


def match(d: pd.DataFrame, g: gpd.GeoDataFrame) -> pd.DataFrame:
    """LAU -> table row. 'Belgrade - X' / 'Niš - X' match X inside that city; others by name, the
    lowest-level row first (a city's own municipality, e.g. Užice, rather than 'Grad Užice')."""
    d = d.copy()
    d["key"] = d.name.map(norm)
    d["ckey"] = d.city.fillna("").map(norm)
    out = {}
    for r in g.itertuples():
        nm = r.LAU_NAME
        if " - " in nm:
            c, m = nm.split(" - ", 1)
            ck = {"belgrade": "grad beograd", "nis": "grad nis"}[norm(c)]
            cand = d[(d.key == norm(m)) & (d.ckey == ck)]
        else:
            cand = d[(d.key == norm(nm)) & ~d.name.str.startswith("Grad ")]
            if len(cand) > 1:
                cand = cand[cand.ckey != "grad beograd"]
        if len(cand) != 1:
            raise ValueError(f"LAU {nm}: {len(cand)} table rows")
        out[r.GISCO_ID] = cand.index[0]
    m = d.loc[list(out.values())].copy()
    m["GISCO_ID"] = list(out)
    return m


CITIES = {"RS_BEG": ("Belgrade - ", "Belgrade (Grad Beograd)", (20.46, 44.81)), "RS_NIS": ("Niš - ", "Niš (Grad Niš)", (21.9, 43.32))}


def city_of(lau_name: str) -> str | None:
    return next((k for k, (pre, _, _) in CITIES.items() if lau_name.startswith(pre)), None)


def anticipate_roma(m: pd.DataFrame, g: gpd.GeoDataFrame) -> tuple[pd.Series, dict]:
    """Per LAU in Belgrade / Niš: factor (<= 1) on the non-Roma groups' placement weights, removing
    the Roma the minorities overlay is expected to add there, in proportion to census Roma."""
    import csv
    import re
    from pipeline import cells as C
    rows = [r for r in csv.DictReader((ROOT / "taxonomy" / "overlays" / "minorities_srb.csv").open(encoding="utf-8"))
            if r["iso3"] == ISO3 and r["group_id"] == "eeu.roma"]
    fac = pd.Series(1.0, index=m.index)
    if not rows:
        return fac, {}
    cited = next(float(x.group(1).replace(",", "")) for r in rows if (x := re.search(r"Cited total\s*([\d,\.]+)", r.get("note") or "")))
    na = m[["Other", "Regional", "Undeclared", "Unknown"]].sum(axis=1)
    have = float((m.Roma * m["T"] / (m["T"] - na)).sum())
    scale = max(cited - have, 0.0) / sum(float(r["people"]) for r in rows)
    cells = C.load_cells(ISO3)
    x, y = cells.xy()
    lab = C.rasterize_labels(cells, g.geometry.reset_index(drop=True), np.arange(1, len(g) + 1, dtype=np.uint32))
    unit = np.array([""] + [city_of(n) or "" for n in g.LAU_NAME])[lab]
    info = {}
    for r in rows:
        lon, lat, rad = float(r["lon"]), float(r["lat"]), float(r["radius_km"])
        near = (np.hypot((x - lon) * 111.32 * np.cos(np.radians(lat)), (y - lat) * 110.57) <= rad)
        for cid in CITIES:
            pin = float(cells.pop[near & (unit == cid)].sum())
            if pin <= 0:
                continue
            add = float(r["people"]) * scale * pin / float(cells.pop[near].sum())
            info[cid] = info.get(cid, 0.0) + add
    for cid, add in info.items():
        k = m.index[m.lau.map(city_of) == cid]
        roma = m.loc[k, "Roma"]
        take = add * roma / roma.sum()
        fac.loc[k] = (1 - take / (m.loc[k, "T"] - roma)).clip(lower=0.05)
    return fac, {k: round(v) for k, v in info.items()}


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def run():
    from pipeline.build import AdapterResult
    from pipeline.finesplit import polygon_fine_labels
    d = read_table()
    g = lau_units()
    m = match(d, g)
    if m["T"].sum() != d.iloc[0]["T"]:
        raise ValueError(f"matched municipalities sum to {m['T'].sum()}, not {d.iloc[0]['T']}")
    m["lau"] = m.GISCO_ID.map(g.set_index("GISCO_ID").LAU_NAME)
    m["unit"] = [city_of(n) or i for n, i in zip(m.lau, m.GISCO_ID)]
    long = m.melt(id_vars=["GISCO_ID", "unit"], value_vars=COLS, var_name="source_code", value_name="n")
    long = long[long.n > 0].merge(crosswalk(), on="source_code", how="left")
    if long.group_id.isna().any():
        raise ValueError("crosswalk gap")
    long["count"] = long.n * long.share
    counts = long.rename(columns={"unit": "unit_id"})[["unit_id", "group_id", "count", "basis", "confidence"]].copy()
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    u = g.merge(m[["GISCO_ID", "unit", "T"]], on="GISCO_ID")
    uu = u.dissolve(by="unit", aggfunc={"T": "sum", "LAU_NAME": "first"}, as_index=False)
    uu["name"] = [CITIES[k][1] if k in CITIES else n for k, n in zip(uu.unit, uu.LAU_NAME)]
    units = gpd.GeoDataFrame({"unit_id": uu.unit, "name": uu.name, "admin_level": 2, "source_pop": uu["T"]},
                             geometry=uu.geometry, crs=4326)
    # placement inside Belgrade and Niš: city municipalities (every LAU is a fine unit; elsewhere trivially one)
    gg = g.reset_index(drop=True)
    flab, finfo = polygon_fine_labels(ISO3, gg.geometry)
    sub_of = pd.Series(np.arange(1, len(gg) + 1), index=gg.GISCO_ID)
    mi = m.set_index("GISCO_ID")
    fac, ainfo = anticipate_roma(mi, gg)
    fl = long.copy()
    fl.loc[fl.group_id != "eeu.roma", "count"] *= fl.loc[fl.group_id != "eeu.roma", "GISCO_ID"].map(fac).to_numpy()
    fine_counts = pd.DataFrame({"sub": fl.GISCO_ID.map(sub_of).to_numpy(), "group_id": fl.group_id.to_numpy(),
                                "count": fl["count"].to_numpy()}).groupby(["sub", "group_id"], as_index=False)["count"].sum()
    meta = {"sources": ["RZS Census 2022, Excel table 1: population by ethnicity and sex, by municipalities and cities"],
            "unit_level": "municipality (146) + Belgrade + Niš; GISCO LAU 2024",
            "fine_level": "Belgrade's 17 and Niš's 5 city municipalities, refine_fine after overlays",
            "roma_overlay_expected": ainfo, "fine_labels": finfo,
            "source_total": int(d.iloc[0]["T"]), "units": int(len(units))}
    return AdapterResult(counts=counts, units=units, meta=meta, fine_labels=flab, fine_counts=fine_counts)
