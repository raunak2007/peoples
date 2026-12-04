"""Kazakhstan: National Population Census 2021, statistical collection "Численность населения
Республики Казахстан по этносам, населенным пунктам и по возрастам" (Bureau of National
Statistics, published 2025-11-28), table 2.1 "population of ethnic groups by settlement".

Table 2.1 has 45 named ethnic groups plus "not stated" and "other nationalities" for every
settlement, rural district, district and region (KATO codes, census-date division: 14 oblasts and
the cities of Nur-Sultan, Almaty and Shymkent).

Units (city detail, Dec 2026): the 218 level-2 rows (districts and city administrations) with
their own counts; Nur-Sultan, Almaty and Shymkent are one unit each (their level-2 rows are city
districts without settlements). No open district polygons with KATO codes exist (geoBoundaries
ADM2 is OSM 2017, before the 2018-2021 reforms, without most city administrations), so the units
are built from the settlements: each level-4 settlement is located with GeoNames (name inside its
region, nearest to its district's other settlements), and every populated WorldPop cell of a
region takes the nearest located settlement of that region, by distance minus a radius that
grows with the settlement's population (towns claim their built-up area). A cell's unit is its
settlement's district; its fine label is the settlement, and the settlement x group counts place
each district's people (pipeline.build.refine_fine): Russian towns, Uzbek and Uyghur villages,
Kazakh auls in the same district. Region boundaries: geoBoundaries KAZ ADM1 (OSM 2017; Shymkent
inside South Kazakhstan, the census-date Turkestan oblast).
"""
from __future__ import annotations

import re
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "kaz"
XLSX = RAW / "kaz_ethnos_settlements_2021.xlsx"
GEONAMES = RAW / "fine" / "geonames_KZ.zip"
ISO3 = "KAZ"
SOURCE_ID = "KAZ"
YEAR = 2021
# KATO region code (first two digits) -> geoBoundaries ADM1 shapeISO
REGION = {"11": "KZ-AKM", "15": "KZ-AKT", "19": "KZ-ALM", "23": "KZ-ATY", "27": "KZ-ZAP",
          "31": "KZ-ZHA", "35": "KZ-KAR", "39": "KZ-KUS", "43": "KZ-KZY", "47": "KZ-MAN",
          "55": "KZ-PAV", "59": "KZ-SEV", "61": "KZ-YUZ", "63": "KZ-VOS", "71": "KZ-AST",
          "75": "KZ-ALA", "79": "KZ-YUZ"}  # 79 = Shymkent city, inside South Kazakhstan in 2017 boundaries
CITY_REGIONS = {"71": "Нур-Султан", "75": "Алматы", "79": "Шымкент"}   # one unit each
R_KM = 0.6           # settlement radius = R_KM * sqrt(population / 1000) km, at most R_MAX
R_MAX = 20.0
URBAN_CELL = 25.0    # people per 100 m cell (2,500 per km², as pipeline.model_tier4.URBAN_PER_CELL)
URBAN_REACH = 2.0    # built-up cells: a town's radius counts double
MAX_KM_FROM_DISTRICT = 150.0
FUZZY_KM, FUZZY_RATIO = 60.0, 0.8   # second pass: similar name near the district's other settlements
ALIASES = {"байконыр": "байконур",   # census spelling vs GeoNames
           "косшы": "тайтобе"}       # Kosshy town (2021) = former Taitobe


def read_rows() -> tuple[pd.DataFrame, list[str]]:
    """All rows of table 2.1: lvl, kato (9 digits), name, total and the 43 group columns."""
    ws = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)["2.1"]
    rows = list(ws.iter_rows(values_only=True))
    hdr = [str(c).strip() for c in rows[3][4:47]]
    if hdr[-2:] != ["Не указавшие", "Другие национальности"]:
        raise ValueError(f"unexpected header {hdr[-3:]}")
    out = []
    for r in rows[5:]:
        if r[0] not in (0, 1, 2, 3, 4):
            continue
        vals = [0 if v in (None, "-", "x") else int(v) for v in r[4:47]]
        if sum(vals) != int(r[3]):
            raise ValueError(f"{r[2]}: groups {sum(vals)} vs total {r[3]}")
        out.append([int(r[0]), str(r[1]).zfill(9), str(r[2]).strip(), int(r[3])] + vals)
    return pd.DataFrame(out, columns=["lvl", "kato", "name", "total"] + hdr), hdr


def check_sums(t: pd.DataFrame, hdr: list[str]) -> None:
    nat = t[t.lvl == 0][hdr].iloc[0]
    for lvl in (1, 2):
        s = t[t.lvl == lvl][hdr].sum()
        if (s != nat).any():
            raise ValueError(f"level {lvl} rows do not add up to the national row")


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


# ---------------------------------------------------------------- settlements and units

def _norm(x: str) -> str:
    x = str(x).lower().replace("ё", "е").strip()
    x = re.sub(r"\s+(с|п|г)\.$", "", x)
    x = re.sub(r"^(с\.а\.|с\.о\.|г\.а\.|г\.|с\.|п\.|пос\.|ст\.|уч\.|рзд\.|отг\.|кр\.|отд\.|ост\.|аул)\s*", "", x)
    x = re.sub(r"^(им\.|имени)\s*", "", x)
    return re.sub(r"[^а-яәғқңөұүһіa-z0-9]", "", x)


def geonames() -> pd.DataFrame:
    """GeoNames populated places (feature class P) with every name and alternate name normalised."""
    with zipfile.ZipFile(GEONAMES) as z:
        g = pd.read_csv(z.open("KZ.txt"), sep="\t", header=None, dtype=str, quoting=3,
                        names="id name ascii alt lat lon fcl fcode cc cc2 a1 a2 a3 a4 pop elev dem tz mod".split())
    g = g[g.fcl == "P"]
    rows = []
    for r in g.itertuples(index=False):
        for n in {r.name, *(str(r.alt).split(",") if isinstance(r.alt, str) else [])}:
            k = _norm(n)
            if k:
                rows.append((k, r.id, float(r.lon), float(r.lat)))
    return pd.DataFrame(rows, columns=["key", "gid", "lon", "lat"]).drop_duplicates(["key", "gid"])


def _km(lon1, lat1, lon2, lat2):
    k = np.cos(np.radians((np.asarray(lat1) + np.asarray(lat2)) / 2))
    return 111.2 * np.hypot((np.asarray(lon1) - np.asarray(lon2)) * k, np.asarray(lat1) - np.asarray(lat2))


def locate(t: pd.DataFrame, adm1: gpd.GeoDataFrame) -> tuple[pd.DataFrame, dict]:
    """Points for the settlements (level 4) and the city administrations' towns.

    Candidates: GeoNames places with the settlement's name inside its region (ADM1, 10 km buffer).
    Each district's anchor is the median of its settlements that have exactly one candidate; every
    settlement takes its candidate nearest the anchor, within MAX_KM_FROM_DISTRICT."""
    g = geonames()
    gp = gpd.GeoDataFrame(g, geometry=gpd.points_from_xy(g.lon, g.lat), crs=4326)
    reg = adm1[["unit_id", "geometry"]].to_crs(3857)
    reg["geometry"] = reg.buffer(10_000)
    inreg = gpd.sjoin(gp.to_crs(3857), reg, predicate="within")[["key", "gid", "lon", "lat", "unit_id"]]
    s = t[(t.lvl == 4) & ~t.kato.str[:2].isin(list(CITY_REGIONS))].copy()
    s["district"] = s.kato.str[:4]
    s["region"] = s.kato.str[:2].map(REGION)
    # rows that are districts of a city (Aktobe, Karaganda) take the city's name
    l2 = t[t.lvl == 2].set_index(t[t.lvl == 2].kato.str[:4]).name
    city = s.name.str.contains("район")
    s.loc[city, "name"] = s.loc[city, "district"].map(l2).str.replace("Г.А.", "", regex=False)
    s["key"] = s.name.map(_norm).map(lambda k: ALIASES.get(k, k))
    cand = s[["kato", "key", "region", "district"]].merge(inreg, left_on=["key", "region"], right_on=["key", "unit_id"])
    n = cand.groupby("kato").gid.nunique()
    uniq = cand[cand.kato.isin(n.index[n == 1])].drop_duplicates("kato")
    anchor = uniq.groupby("district")[["lon", "lat"]].median()
    # districts without a unique match: their largest settlement's first candidate
    for d in set(cand.district) - set(anchor.index):
        big = s[(s.district == d) & s.kato.isin(cand.kato)].sort_values("total").kato.iloc[-1]
        anchor.loc[d] = cand[cand.kato == big][["lon", "lat"]].iloc[0].to_numpy()
    cand = cand.join(anchor.rename(columns={"lon": "alon", "lat": "alat"}), on="district")
    cand["d"] = _km(cand.lon, cand.lat, cand.alon, cand.alat)
    best = cand[cand.d <= MAX_KM_FROM_DISTRICT].sort_values("d").drop_duplicates("kato").set_index("kato")
    s = s.join(best[["lon", "lat"]], on="kato")
    exact = int(s.lon.notna().sum())
    # second pass: names that differ slightly (Kazakh vs Russian spelling, endings), near the district
    from difflib import SequenceMatcher
    places = inreg.drop_duplicates(["gid", "key"])
    for i in s.index[s.lon.isna()]:
        d = s.at[i, "district"]
        if d not in anchor.index:
            continue
        c = places[places.unit_id == s.at[i, "region"]]
        c = c[_km(c.lon, c.lat, anchor.at[d, "lon"], anchor.at[d, "lat"]) <= FUZZY_KM]
        key = s.at[i, "key"]
        c = c[(c.key.str[:1] == key[:1]) & ((c.key.str.len() - len(key)).abs() <= 4)]
        if not len(c):
            continue
        rat = c.key.map(lambda k: SequenceMatcher(None, key, k).ratio())
        if rat.max() >= FUZZY_RATIO:
            j = rat.idxmax()
            s.loc[i, ["lon", "lat"]] = [c.at[j, "lon"], c.at[j, "lat"]]
    info = {"settlements": int(len(s)), "located_exact_name": exact, "located": int(s.lon.notna().sum()),
            "located_pop_share": round(float(s.total[s.lon.notna()].sum() / s.total.sum()), 4)}
    return s, info


def cell_labels(cells, adm1: gpd.GeoDataFrame, pts: pd.DataFrame, city_units: dict) -> np.ndarray:
    """Settlement index (row of `pts`) + 1 for every populated cell: the nearest located settlement
    of the cell's region by distance minus radius; cells of Nur-Sultan and Almaty take their city
    unit (negative labels -1, -2 ...). Returns int32 labels (0 = none)."""
    from scipy.spatial import cKDTree
    from pipeline import cells as C
    a = adm1.reset_index(drop=True)
    rlab = C.rasterize_labels(cells, a.geometry, np.arange(1, len(a) + 1, dtype=np.uint32))
    rlab, _ = C.fill_unlabelled(cells, rlab, max_km=50.0)
    x, y = cells.xy()
    out = np.zeros(len(cells.pop), dtype=np.int32)
    r = np.minimum(R_KM * np.sqrt(pts.total.to_numpy() / 1000.0), R_MAX)
    for i, reg in enumerate(a.unit_id, start=1):
        m = np.flatnonzero(rlab == i)
        if not len(m):
            continue
        if reg in city_units:
            out[m] = city_units[reg]
            continue
        sel = np.flatnonzero(pts.region.to_numpy() == reg)
        k = np.cos(np.radians(float(np.mean(y[m]))))
        P = np.column_stack([pts.lon.to_numpy()[sel] * k, pts.lat.to_numpy()[sel]]) * 111.2
        tree = cKDTree(P)
        Q = np.column_stack([x[m] * k, y[m]]) * 111.2
        kk = min(12, len(sel))
        d, j = tree.query(Q, k=kk)
        d, j = d.reshape(len(m), kk), j.reshape(len(m), kk)
        big = np.flatnonzero(r[sel] >= 2.0)                      # towns: always compared
        if len(big):
            tb = cKDTree(P[big])
            kb = min(4, len(big))
            db, jb = tb.query(Q, k=kb)
            d = np.hstack([d, db.reshape(len(m), kb)])
            j = np.hstack([j, big[jb.reshape(len(m), kb)]])
        rr = r[sel][j]
        urban = cells.pop[m] >= URBAN_CELL                         # built-up cells: towns reach further
        rr = np.where(urban[:, None] & (rr >= 2.0), rr * URBAN_REACH, rr)
        eff = d - rr
        out[m] = sel[j[np.arange(len(m)), eff.argmin(1)]] + 1
    return out


def run():
    from pipeline import cells as C
    from pipeline.build import AdapterResult
    t, hdr = read_rows()
    check_sums(t, hdr)
    xw = crosswalk()
    adm1 = gpd.read_file(RAW / "geoBoundaries-KAZ-ADM1.geojson").rename(columns={"shapeISO": "unit_id", "shapeName": "name"})
    adm1["geometry"] = adm1.geometry.make_valid()
    s, info = locate(t, adm1)
    # units: level-2 rows; the three cities as one unit each
    l2 = t[t.lvl == 2].copy()
    l2["unit_id"] = np.where(l2.kato.str[:2].isin(list(CITY_REGIONS)), l2.kato.str[:2] + "0000000", l2.kato.str[:4] + "00000")
    l2["uname"] = np.where(l2.kato.str[:2].isin(list(CITY_REGIONS)), l2.kato.str[:2].map(CITY_REGIONS), l2.name)
    units = l2.groupby("unit_id").agg(name=("uname", "first"), source_pop=("total", "sum")).reset_index()
    units["label"] = np.arange(1, len(units) + 1, dtype=np.uint32)
    lab_of = dict(zip(units.unit_id, units.label))
    pts = s[s.lon.notna()].reset_index(drop=True)
    pts["unit_id"] = pts.district + "00000"
    # Shymkent: one point (the city); Nur-Sultan and Almaty: their ADM1 polygons
    g = geonames()
    shym = g[g.key == _norm("Шымкент")].iloc[0]
    pts = pd.concat([pts, pd.DataFrame([{"kato": "790000000", "name": "Шымкент", "total": int(units.set_index("unit_id").at["790000000", "source_pop"]),
                                         "lon": shym.lon, "lat": shym.lat, "region": "KZ-YUZ", "unit_id": "790000000"}])], ignore_index=True)
    missing = sorted(set(units.unit_id) - set(pts.unit_id) - {"710000000", "750000000"})
    if missing:
        raise ValueError(f"districts without any located settlement: {missing}")
    cells = C.load_cells(ISO3)
    sl = cell_labels(cells, adm1, pts, {"KZ-AST": -int(lab_of["710000000"]), "KZ-ALA": -int(lab_of["750000000"])})
    pts_unit = np.concatenate([[0], pts.unit_id.map(lab_of).to_numpy()]).astype(np.uint32)
    labels = np.where(sl < 0, -sl, pts_unit[np.clip(sl, 0, None)]).astype(np.uint32)
    fine = np.clip(sl, 0, None).astype(np.uint32)              # settlement + 1; 0 in Nur-Sultan / Almaty
    # counts by unit, weights by settlement
    long = l2.melt(id_vars=["unit_id"], value_vars=hdr, var_name="source_code", value_name="n")
    long = long.groupby(["unit_id", "source_code"], as_index=False).n.sum()
    m = long[long.n > 0].merge(xw, on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk lacks {sorted(m[m.group_id.isna()].source_code.unique())}")
    m["count"] = m.n * m.share
    counts = m[["unit_id", "group_id", "count", "basis", "confidence"]].copy()
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    w = pts.iloc[:-1].reset_index().melt(id_vars=["index"], value_vars=hdr, var_name="source_code", value_name="n")
    w = w[w.n > 0].merge(xw[["source_code", "group_id", "share"]], on="source_code")
    fine_counts = (w.assign(sub=w["index"] + 1, count=w.n * w.share).groupby(["sub", "group_id"], as_index=False)["count"].sum())
    owned = np.bincount(labels, minlength=len(units) + 1)[1:] > 0
    info.update(units=int(len(units)), units_without_cells=units.unit_id[~owned].tolist(),
                settlements_without_cells=int((np.bincount(fine, minlength=len(pts) + 1)[1:] == 0).sum()))
    # D-014: the grid scales each region, the census split between its districts is kept (the
    # settlement-based district areas match the census populations only roughly, median ratio 0.97)
    label_units = units[["label", "unit_id", "name", "source_pop"]].assign(admin_level=2, rescale_group=units.unit_id.str[:2].map(REGION))
    meta = {
        "sources": ["BNS Kazakhstan, Census 2021 collection 'population by ethnic group, settlement and age', table 2.1",
                    "GeoNames KZ dump (settlement points, CC BY 4.0)", "geoBoundaries KAZ ADM1 (OSM 2017)"],
        "unit_level": "district / city administration (218 level-2 rows; Nur-Sultan, Almaty, Shymkent one unit each)",
        "fine_level": "settlement (level-4 rows located with GeoNames; cells take the nearest settlement of their region)",
        "placement": "within-district by settlement counts (refine_fine); rescale group = region (D-014)", "source_total": int(t[t.lvl == 0].total.iloc[0]),
        "settlements": info,
    }
    return AdapterResult(counts=counts, labels=labels, label_units=label_units, meta=meta,
                         fine_labels=fine, fine_counts=fine_counts)
