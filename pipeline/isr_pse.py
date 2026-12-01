"""Israel and Palestine at neighbourhood level (owner request; D-043).

Data (sources/ISR/neighbourhoods, sources/PSE/neighbourhoods, data/raw/isr_pse; see their READMEs):
- CBS Census 2022 statistical areas (3,281 units with polygons): population by religion
  (fitted to locality totals), Bedouin flag, foreigners, scaled to 2025 locality populations.
- West Bank: CBS settlements (2025), OCHA Palestinian communities (2017 census × governorate
  growth to 2026), East Jerusalem from the CBS areas that fall in the Palestine grid.
- Gaza 2026: Site Management Cluster / IOM site list (1,718 sites, Aug 2026), non-site remainder
  spread west of the Yellow Line (UNRWA, May 2026); nobody east of the line.

Two things are built from the same units:
- `surface(iso3, cells)`: the population grid adjusted so each unit holds its counted population
  (WorldPop puts 0.37M where CBS counts 1.03M Israelis in the West Bank, and 0.8M people in the
  now-empty zone of Gaza).
- `units(iso3)`: unit polygons and their group counts, used by sources/ISR and sources/PSE adapters.
"""
from __future__ import annotations

import math
from functools import lru_cache

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import MultiPoint, Point, box
from shapely.ops import unary_union

from .paths import RAW, ROOT

NB_ISR = ROOT / "sources" / "ISR" / "neighbourhoods"
NB_PSE = ROOT / "sources" / "PSE" / "neighbourhoods"
DER = RAW / "isr_pse" / "derived"
DENSITY_PER_KM2 = 6000.0       # for areas whose polygon is a stub: circle sized to the population
NEGEV_DISPERSED = 69_810       # CBS census 2022: Southern District population outside localities
# "Others" (non-Arab Christians and people with no religion classified): mostly former-Soviet
# immigrants and their families (CBS 2024; split as in european_minorities.csv).
FSU = {"eeu.ukrainian": .472, "eeu.russian": .394, "eeu.belarusian": .082, "eeu.moldovan": .031, "eeu.latvian": .011, "eeu.lithuanian": .010}


def available() -> bool:
    return (NB_ISR / "areas.csv").exists() and (DER / "isr_census2022_units.geojson").exists()


def _circle(lon: float, lat: float, pop: float):
    """A round stand-in polygon for a settlement or area whose real polygon is missing."""
    r_km = max(0.3, math.sqrt(max(pop, 1.0) / DENSITY_PER_KM2 / math.pi))
    return Point(lon, lat).buffer(r_km / 111.0, resolution=12)


@lru_cache(maxsize=1)
def _areas() -> gpd.GeoDataFrame:
    a = pd.read_csv(NB_ISR / "areas.csv", dtype={"unit_id": str})
    g = gpd.read_file(DER / "isr_census2022_units.geojson")
    g["unit_id"] = g["unit_id"].astype(str)
    a = a.merge(g, on="unit_id", how="left")
    a = gpd.GeoDataFrame(a, geometry="geometry", crs=4326)
    pop = a["population_2025_est"].fillna(a["population_2022"]).astype(float)
    a["pop"] = pop
    # census rows with no polygon or point: take settlement coordinates where known; drop the
    # "outside localities" rows (the Negev dispersion is its own unit)
    st = pd.read_csv(NB_PSE / "settlements.csv")
    st = st.dropna(subset=["census2022_unit_ids"])
    pt = {}
    for r in st.itertuples():
        for k in str(r.census2022_unit_ids).split("|"):
            pt[k.strip()] = (r.lon, r.lat)
    miss = a["lon"].isna() | a["lat"].isna()
    a.loc[miss, "lon"] = [pt.get(k, (np.nan, np.nan))[0] for k in a.loc[miss, "unit_id"]]
    a.loc[miss, "lat"] = [pt.get(k, (np.nan, np.nan))[1] for k in a.loc[miss, "unit_id"]]
    a = a[~a["name_en"].fillna("").str.contains("outside localities", case=False)]
    a = a[~((a["geometry"].isna() | a["geometry"].apply(lambda g: g is None or g.is_empty)) & (a["lon"].isna() | a["lat"].isna()))].copy()
    # areas in neither grid: West Bank ones belong to Palestine
    from shapely import contains_xy
    adm1 = gpd.read_file(RAW / "isr_pse" / "hdx" / "codab_pse_admin_boundaries.geojson" / "pse_admin1.geojson").to_crs(4326)
    wb = unary_union(adm1[adm1["adm1_name"].str.contains("West Bank", case=False)].geometry)
    nn = a["grid_iso3"] == "none"
    a.loc[nn & contains_xy(wb, a["lon"].fillna(0).to_numpy(), a["lat"].fillna(0).to_numpy()), "grid_iso3"] = "PSE"
    stub = a["geometry"].isna() | a.get("polygon_is_stub", False).fillna(False).astype(bool)
    stub |= a["geometry"].apply(lambda g: g is None or g.is_empty)
    a.loc[stub, "geometry"] = [_circle(x, y, p) for x, y, p in zip(a.loc[stub, "lon"], a.loc[stub, "lat"], a.loc[stub, "pop"])]
    return a


def _area_counts(a: pd.DataFrame) -> list[tuple[str, str, float]]:
    """(unit_id, group_id, people) for CBS areas: religion shares × 2025 population."""
    out = []
    cols = ["jews", "muslims", "christians_arab", "christians_other", "druze", "other_religion"]
    for r in a.itertuples():
        v = {k: float(getattr(r, k) or 0) for k in cols}
        tot = sum(v.values())
        if tot <= 0 or r.pop <= 0:
            continue
        f = r.pop / tot
        fr = float(r.foreign_pct or 0) / 100.0 if not pd.isna(r.foreign_pct) else 0.0
        keep = 1 - min(fr, 0.9)
        if bool(r.bedouin_flag):
            parts = {"mena.jewish_unspecified": v["jews"], "mena.bedouin_israel": v["muslims"], "mena.palestinian": v["christians_arab"], "mena.druze": v["druze"]}
        else:
            parts = {"mena.jewish_unspecified": v["jews"], "mena.palestinian": v["muslims"] + v["christians_arab"], "mena.druze": v["druze"]}
        for g, n in parts.items():
            if n > 0:
                out.append((r.unit_id, g, n * f * keep))
        oth = (v["christians_other"] + v["other_religion"]) * f * keep
        for g, w in FSU.items():
            out.append((r.unit_id, g, oth * w))
        if fr > 0:
            out.append((r.unit_id, "unk.foreign_unspecified", r.pop * min(fr, 0.9)))
    return out


def _gaza() -> tuple[gpd.GeoDataFrame, object, pd.DataFrame]:
    adm2 = gpd.read_file(RAW / "isr_pse" / "hdx" / "codab_pse_admin_boundaries.geojson" / "pse_admin2.geojson").to_crs(4326)
    gz = pd.read_csv(NB_PSE / "gaza_2026.csv")
    gov = adm2[adm2["adm2_pcode"].isin(gz["adm2_pcode"])].merge(gz[["adm2_pcode", "area", "population_2026_est", "non_site_population_est"]], on="adm2_pcode")
    yl = unary_union(gpd.read_file(RAW / "isr_pse" / "gaza" / "unrwa_Yellow_line_updateMay2026.geojson").to_crs(4326).geometry)
    sites = pd.read_csv(NB_PSE / "gaza_sites_2026.csv")
    sites = sites[sites["population"].fillna(0) > 0]
    return gov, yl, sites


def units(iso3: str) -> tuple[gpd.GeoDataFrame, pd.DataFrame]:
    """Unit polygons (in burn order: later overwrite earlier) and counts (unit_id, group_id, count)."""
    a = _areas()
    rows: list[tuple[str, str, float]] = []
    if iso3 == "ISR":
        u = a[a["grid_iso3"].isin(["ISR", "none"])].copy()
        u["name"] = u["name_en"]
        rows += _area_counts(u)
        # Negev Bedouin outside localities: the Beersheba subdistrict minus locality areas
        neg = _negev_outside(u)
        if neg is not None:
            u = pd.concat([gpd.GeoDataFrame({"unit_id": ["negev_dispersed"], "name": ["Negev, outside localities"], "pop": [NEGEV_DISPERSED]},
                                            geometry=[neg], crs=4326), u], ignore_index=True)
            rows.append(("negev_dispersed", "mena.bedouin_israel", float(NEGEV_DISPERSED)))
        out = gpd.GeoDataFrame(u[["unit_id", "name", "pop", "geometry"]], crs=4326)
    else:
        parts = []
        # 1. West Bank Palestinian communities: Voronoi cells around OCHA points, clipped to the West Bank
        adm1 = gpd.read_file(RAW / "isr_pse" / "hdx" / "codab_pse_admin_boundaries.geojson" / "pse_admin1.geojson").to_crs(4326)
        wb_poly = unary_union(adm1[adm1["adm1_name"].str.contains("West Bank", case=False)].geometry)
        loc = pd.read_csv(NB_PSE / "localities_pse.csv")
        loc = loc[(loc["region"] == "West Bank") & (loc["east_jerusalem"] == 0) & (loc["population_2026_est"].fillna(0) > 0)].reset_index(drop=True)
        from shapely.ops import voronoi_diagram
        vor = voronoi_diagram(MultiPoint(list(zip(loc.lon, loc.lat))), envelope=wb_poly.envelope.buffer(0.1))
        cells_v = gpd.GeoDataFrame(geometry=list(vor.geoms), crs=4326)
        pts = gpd.GeoDataFrame({"i": range(len(loc))}, geometry=gpd.points_from_xy(loc.lon, loc.lat), crs=4326)
        j = gpd.sjoin(cells_v, pts, predicate="contains").drop_duplicates("i")
        wb = gpd.GeoDataFrame({"unit_id": ["wb_" + str(loc.at[i, "pcode"]) for i in j["i"]], "name": [loc.at[i, "name"] for i in j["i"]],
                               "pop": [float(loc.at[i, "population_2026_est"]) for i in j["i"]]},
                              geometry=[g.intersection(wb_poly) for g in j.geometry], crs=4326)
        parts.append(wb)
        rows += [(r.unit_id, "mena.palestinian", r.pop) for r in wb.itertuples()]
        # 2. Gaza governorates west of the Yellow Line
        gov, yl, _ = _gaza()
        gz = gpd.GeoDataFrame({"unit_id": "gz_" + gov["adm2_pcode"], "name": gov["area"], "pop": gov["population_2026_est"].astype(float)},
                              geometry=[g.difference(yl) for g in gov.geometry], crs=4326)
        parts.append(gz)
        rows += [(r.unit_id, "mena.palestinian", r.pop) for r in gz.itertuples()]
        # 3. CBS areas in the Palestine grid: East Jerusalem neighbourhoods and settlements (last: they win)
        e = a[a["grid_iso3"] == "PSE"].copy()
        e["name"] = e["name_en"]
        rows += _area_counts(e)
        parts.append(gpd.GeoDataFrame(e[["unit_id", "name", "pop", "geometry"]], crs=4326))
        # 4. settlements not among the census areas (founded or recognised since 2022)
        s = pd.read_csv(NB_PSE / "settlements.csv")
        s = s[s["census2022_unit_ids"].isna() & (s["population"].fillna(0) > 0)]
        if len(s):
            sg = gpd.GeoDataFrame({"unit_id": "st_" + s["locality_code"].astype(str), "name": s["name"], "pop": s["population"].astype(float)},
                                  geometry=[_circle(x, y, p) for x, y, p in zip(s.lon, s.lat, s.population)], crs=4326)
            parts.append(sg)
            rows += [(r.unit_id, "mena.jewish_unspecified", r.pop) for r in sg.itertuples()]
        out = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), crs=4326)
    counts = pd.DataFrame(rows, columns=["unit_id", "group_id", "count"])
    counts = counts[counts["count"] > 0]
    return out.reset_index(drop=True), counts


def _negev_outside(u: gpd.GeoDataFrame):
    try:
        from .overlay import _adm1
        r = _adm1("ISR")
        south = r[r["shapeName"].str.contains("South", case=False)]
        if not len(south):
            return None
        poly = unary_union(south.geometry).intersection(box(34.2, 29.4, 35.5, 31.45))
        return poly.difference(unary_union(u[u["geometry"].intersects(poly)].geometry.buffer(0.002)))
    except Exception:
        return None


def _add_missing_cells(cells, u, lab, Cells):
    """Units with people but no populated grid cell (new settlements, neighbourhoods WorldPop
    missed): add the raster cells whose centres fall in the unit (at least its centre cell)."""
    n = np.bincount(lab, minlength=len(u) + 1)[1:]
    miss = np.flatnonzero((n == 0) & (u["pop"].to_numpy(dtype=float) > 0))
    if not len(miss):
        return cells
    from shapely import contains_xy
    W, t = cells.shape[1], cells.transform
    new = []
    for i in miss:
        g = u.geometry.iloc[i]
        x0, y0, x1, y1 = g.bounds
        c0, c1 = int((x0 - t.c) / t.a), int((x1 - t.c) / t.a) + 1
        r0, r1 = int((y1 - t.f) / t.e), int((y0 - t.f) / t.e) + 1
        cc, rr = np.meshgrid(np.arange(c0, c1 + 1), np.arange(r0, r1 + 1))
        cc, rr = cc.ravel(), rr.ravel()
        inside = contains_xy(g, t.c + (cc + 0.5) * t.a, t.f + (rr + 0.5) * t.e)
        cc, rr = cc[inside], rr[inside]
        if not len(cc):
            p = g.representative_point()
            cc, rr = np.array([int((p.x - t.c) / t.a)]), np.array([int((p.y - t.f) / t.e)])
        ok = (rr >= 0) & (rr < cells.shape[0]) & (cc >= 0) & (cc < W)
        new.append(rr[ok].astype(np.int64) * W + cc[ok])
    add = np.unique(np.concatenate(new))
    add = add[~np.isin(add, cells.idx)]
    idx = np.concatenate([cells.idx, add])
    pop = np.concatenate([cells.pop, np.ones(len(add), dtype=np.float32)])
    o = np.argsort(idx, kind="stable")
    return Cells(idx[o], pop[o], cells.shape, cells.transform)


def surface(iso3: str, cells, rasterize_labels, fill_unlabelled, Cells):
    """Population grid adjusted to the units' counted populations (and Gaza's 2026 layout).
    Returns new Cells (cells may be added where units had none)."""
    u, _ = units(iso3)
    lab = rasterize_labels(cells, u.geometry, np.arange(1, len(u) + 1, dtype=np.uint32))
    cells = _add_missing_cells(cells, u, lab, Cells)
    lab = rasterize_labels(cells, u.geometry, np.arange(1, len(u) + 1, dtype=np.uint32))
    pop = cells.pop.astype(np.float64).copy()
    W, t = cells.shape[1], cells.transform
    lon = t.c + (cells.idx % W + 0.5) * t.a
    lat = t.f + (cells.idx // W + 0.5) * t.e
    if iso3 == "PSE":
        gov, yl, sites = _gaza()
        from shapely import contains_xy
        in_gaza = (lon < 34.6) & (lat < 31.65)
        idx_g = np.flatnonzero(in_gaza)
        behind = np.zeros(len(pop), dtype=bool)
        behind[idx_g] = contains_xy(yl, lon[idx_g], lat[idx_g])
        pop[behind] = 0.0
        # non-site people spread over the remaining Gaza cells; site people within 300 m of each site
        gz_units = {i + 1 for i, uid in enumerate(u["unit_id"]) if str(uid).startswith("gz_")}
        in_gz = np.isin(lab, list(gz_units)) & ~behind
        nonsite = float(gov["non_site_population_est"].sum())
        base = pop * in_gz
        newpop = base / base.sum() * nonsite if base.sum() > 0 else base
        gi = np.flatnonzero(in_gz)
        from scipy.spatial import cKDTree
        tree = cKDTree(np.c_[lon[gi] * 95.0, lat[gi] * 111.0])
        for s in sites.itertuples():
            near = tree.query_ball_point([s.lon * 95.0, s.lat * 111.0], r=0.3)
            if not near:
                d, k = tree.query([s.lon * 95.0, s.lat * 111.0])
                if d > 1.5:
                    continue
                near = [k]
            newpop[gi[near]] += s.population / len(near)
        pop[in_gaza] = 0.0
        pop[gi] = newpop[gi]
    # every unit scaled to its counted population (Gaza units keep the site layout just built)
    have = np.bincount(lab, weights=pop, minlength=len(u) + 1)
    want = np.r_[0.0, u["pop"].to_numpy(dtype=float)]
    factor = np.where(have > 0, want / np.where(have > 0, have, 1), 1.0)
    factor[0] = 1.0
    return Cells(cells.idx, (pop * factor[lab]).astype(np.float32), cells.shape, cells.transform)
