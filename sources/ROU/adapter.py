"""Romania: 2021 Population and Housing Census (RPL2021), definitive results, table 2.02.2
"Populatia rezidenta dupa etnie, pe judete, municipii, orase, comune" (INS).

Units: 3,181 UATs (municipalities, towns and communes; Bucharest as one unit). Boundaries are
geoBoundaries ROU ADM2 (ANCPI 2016), whose features carry names only: each feature is put in its
county by its representative point (geoBoundaries ROU ADM1) and matched on (county, name).
Bucharest's six sectors are merged. Counts are rescaled to the grid per county (D-014).

Suppressed cells ('*', small counts) are filled with the row's unexplained remainder (total minus
the published cells), split between the row's suppressed cells in proportion to the categories'
national totals, so every resident appears once. 'Informatie nedisponibila' (13%, mostly people enumerated from administrative records) goes to
unk.no_response.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import geopandas as gpd
import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "rou"
XLSX = RAW / "Tabel-2.02.1-si-Tabel-2.02.2.xlsx"
ISO3 = "ROU"
SOURCE_ID = "ROU"
YEAR = 2021
# geoBoundaries unit id -> census unit id where they differ (after normalisation).
ALIASES = {
    "CLUJ|RISCA": "CLUJ|RASCA",                            # Râșca: spelling in the boundary file
    "DAMBOVITA|POIENARIIBURCHII": "PRAHOVA|POIENARIIBURCHII",  # a detached part of the Prahova commune
}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()
    s = re.sub(r"^(MUNICIPIUL|ORAS|COMUNA)\s+", "", s.strip())
    return re.sub(r"[^A-Z0-9]", "", s)


def _num(v):
    if v in (None, "-", "–"):
        return 0
    if v == "*":
        return None
    return int(v)


def read_table() -> tuple[pd.DataFrame, pd.Series]:
    ws = openpyxl.load_workbook(XLSX, read_only=True)["Tab 2.2.2"]
    rows = list(ws.iter_rows(values_only=True))
    cats = [str(c).strip() for c in rows[3][2:25]]
    out, pops = [], {}
    county = None
    national = None
    for r in rows[6:]:
        a = r[0]
        if a is None or r[1] is None:
            continue
        if not str(a).startswith(" "):
            county = norm(a)
            if county == "ROMANIA":
                national = [int(v) for v in r[2:25]]
            continue
        uid = f"{county}|{norm(a)}"
        total = int(r[1])
        vals = [_num(v) for v in r[2:25]]
        known = sum(v for v in vals if v is not None)
        sup = [i for i, v in enumerate(vals) if v is None]
        rest = total - known
        if rest < 0 or (rest > 0 and not sup):
            raise ValueError(f"{uid}: categories {known} vs total {total}")
        w = sum(national[i] for i in sup)
        for i in sup:
            vals[i] = rest * national[i] / w
        if uid in pops:
            raise ValueError(f"duplicate unit {uid}")
        pops[uid] = total
        out += [(uid, str(a).strip(), cats[i], v) for i, v in enumerate(vals) if v > 0]
    t = pd.DataFrame(out, columns=["unit_id", "label", "source_code", "n"])
    return t, pd.Series(pops)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def boundaries() -> gpd.GeoDataFrame:
    g = gpd.read_file(RAW / "geoBoundaries-ROU-ADM2.geojson")[["shapeName", "geometry"]]
    g["geometry"] = g.geometry.make_valid()
    c = gpd.read_file(RAW / "geoBoundaries-ROU-ADM1.geojson")[["shapeName", "geometry"]].rename(columns={"shapeName": "county"})
    rp = gpd.GeoDataFrame(geometry=g.geometry.representative_point(), crs=g.crs)
    j = gpd.sjoin(rp, c, how="left", predicate="within")
    g["county"] = j["county"].groupby(level=0).first().reindex(g.index)
    g["county"] = g["county"].map(norm)
    g["name"] = g["shapeName"].map(norm)
    g.loc[g.county == "BUCURESTI", "name"] = "BUCURESTI"
    g["unit_id"] = (g["county"] + "|" + g["name"]).replace(ALIASES)
    return g.dissolve(by="unit_id", as_index=False)[["unit_id", "county", "geometry"]]


def run():
    from pipeline.build import AdapterResult
    t, pop = read_table()
    m = t.merge(crosswalk(), on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk lacks {sorted(m[m.group_id.isna()].source_code.unique())}")
    m["count"] = m.n * m.share
    counts = m[["unit_id", "group_id", "count", "basis", "confidence"]].copy()
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    u = boundaries()
    only_tab = sorted(set(pop.index) - set(u.unit_id))
    only_geo = sorted(set(u.unit_id) - set(pop.index))
    if only_tab:
        raise ValueError(f"{len(only_tab)} census units without boundary: {only_tab[:40]}; boundary-only: {only_geo[:40]}")
    u = u[u.unit_id.isin(pop.index)].copy()
    u["name"] = u.unit_id.map(t.drop_duplicates("unit_id").set_index("unit_id").label)
    u["admin_level"] = 2
    u["source_pop"] = u.unit_id.map(pop)
    u["rescale_group"] = u["unit_id"].str.split("|").str[0]
    units = gpd.GeoDataFrame(u[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], crs=4326)
    return AdapterResult(counts=counts, units=units, meta={
        "sources": ["INS RPL2021 table 2.02.2 (ethnicity by UAT)"], "unit_level": "UAT (3,181)",
        "boundaries": "geoBoundaries ROU ADM2 (ANCPI 2016), matched by county and name",
        "source_total": int(pop.sum()), "boundary_only_units": only_geo,
        "not_available": "Informatie nedisponibila -> unk.no_response"})
