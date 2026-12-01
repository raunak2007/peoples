"""Hungary: Census 2022 (KSH). Two tables:

1. "Az országgyűlési egyéni választókerületek adatai 2022" (sheet Személy): for each of the 106
   parliamentary constituencies (OEVK), the population and, for residents aged 18+, the number
   belonging to each of the 13 domestic nationalities "based on all questions" (ethnicity, mother
   tongue, language used, cultural affinity). Constituencies are aggregated to the 20 counties
   (19 megye + Budapest; OEVK names start with the county).
2. Table 1.1.6.2 (national): the all-ages number belonging to each nationality on the same
   all-questions basis, Hungarians, and "did not wish to answer / no answer".

Method: each minority's national all-ages total is distributed over counties in proportion to its
18+ counts (adult-to-all-age ratio assumed constant within a nationality). The rest of each
county's population (total minus minorities) is split between Hungarians and "no answer" in the
national proportion (8,438,129 : 1,086,239), basis residual. Hungary's census allows two
nationalities; most minority members also declared Hungarian. A person belonging to a minority is
counted in the minority only (the census does not publish the overlap by area), so Hungarians
are the residual, not the published 8.44 M. Non-domestic nationalities (immigrants) are not
itemised in these tables and fall in the residual.

Counties are ~70 km across, so counts are placed inside each county by GREG homelands
(pipeline.model_tier4.model_regions, D-020). County polygons: geoBoundaries HUN ADM2 districts
(járás, OSM 2017) assigned to geoBoundaries HUN ADM1 counties by representative point; Budapest
= its 23 districts.
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "hun"
OEVK = RAW / "orszaggyulesi_egyeni_valasztokeruletek_adatai_2022.xlsx"
NAT = RAW / "nsz2022-1.1.6-eng.xlsx"
ISO3 = "HUN"
SOURCE_ID = "HUN"
YEAR = 2022
NAT_LABEL = {  # OEVK column -> national table row (1.1.6.2, 2022 block)
    "bolgár": "Bulgarian", "cigány (roma)": "Roma (Romany, Bea)", "görög": "Greek", "horvát": "Croatian",
    "lengyel": "Polish", "német": "German", "örmény": "Armenian", "román": "Romanian", "ruszin": "Ruthenian",
    "szerb": "Serbian", "szlovák": "Slovakian", "szlovén": "Slovenian", "ukrán": "Ukrainian"}


def national() -> dict[str, int]:
    """All-ages 'belong to ethnicity' (last column) from table 1.1.6.2, 2022 block."""
    ws = openpyxl.load_workbook(NAT, read_only=True)["1.1.6.2"]
    out, on = {}, False
    for r in ws.iter_rows(values_only=True):
        if r[0] == 2022:
            on = True
            continue
        if on and r[0] and isinstance(r[5], int):
            out[str(r[0]).strip()] = r[5]
    if out.get("Population") != 9603634:
        raise ValueError("unexpected national table")
    return out


def oevk() -> tuple[pd.DataFrame, pd.Series]:
    ws = openpyxl.load_workbook(OEVK, read_only=True)["Személy"]
    rows = list(ws.iter_rows(values_only=True))
    hdr = rows[3]
    cols = {i: str(h).replace(" nemzetiséghez tartozó", "").replace("cirány", "cigány").strip()
            for i, h in enumerate(hdr) if h and "nemzetiséghez tartozó" in str(h)}
    if sorted(cols.values()) != sorted(NAT_LABEL):
        raise ValueError(f"unexpected nationality columns {sorted(cols.values())}")
    recs, pop = [], {}
    for r in rows[5:]:
        if not r[0] or "OEVK" not in r[0]:
            continue
        county = r[0].rsplit(" ", 2)[0]
        pop[county] = pop.get(county, 0) + int(r[1])
        recs += [(county, cols[i], int(r[i] or 0)) for i in cols]
    adults = pd.DataFrame(recs, columns=["county", "nat", "n"]).groupby(["county", "nat"], as_index=False).n.sum()
    return adults, pd.Series(pop)


def read_table() -> tuple[pd.DataFrame, pd.Series]:
    nat = national()
    adults, pop = oevk()
    if pop.sum() != nat["Population"]:
        raise ValueError(f"OEVK population {pop.sum()} vs national {nat['Population']}")
    adults["all_ages"] = adults.nat.map(lambda k: nat[NAT_LABEL[k]])
    adults["n"] = adults.n / adults.groupby("nat").n.transform("sum") * adults.all_ages
    t = adults[["county", "nat"]].rename(columns={"nat": "source_code"}).assign(n=adults.n)
    rest = pop - t.groupby("county").n.sum()
    hu, na = nat["Hungarian"], nat["Did not wish to answer, no answer"]
    res = pd.concat([pd.DataFrame({"county": rest.index, "source_code": "magyar (residual)", "n": rest.values * hu / (hu + na)}),
                     pd.DataFrame({"county": rest.index, "source_code": "nem válaszolt (residual)", "n": rest.values * na / (hu + na)})])
    t = pd.concat([t, res], ignore_index=True).rename(columns={"county": "unit_id"})
    return t[t.n > 0], pop


def counties() -> gpd.GeoDataFrame:
    a = gpd.read_file(RAW / "geoBoundaries-HUN-ADM1.geojson")[["shapeName", "geometry"]].rename(columns={"shapeName": "county"})
    g = gpd.read_file(RAW / "geoBoundaries-HUN-ADM2.geojson")[["shapeName", "geometry"]]
    g["geometry"] = g.geometry.make_valid()
    rp = gpd.GeoDataFrame(geometry=g.geometry.representative_point(), crs=g.crs)
    j = gpd.sjoin(rp, a, how="left", predicate="within")
    g["unit_id"] = j["county"].groupby(level=0).first().reindex(g.index)
    g.loc[g.shapeName.str.endswith("kerület"), "unit_id"] = "Budapest"
    if g.unit_id.isna().any():
        raise ValueError(f"districts without county: {g[g.unit_id.isna()].shapeName.tolist()}")
    return g.dissolve(by="unit_id", as_index=False)[["unit_id", "geometry"]]


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def run():
    from pipeline.model_tier4 import model_regions
    t, pop = read_table()
    m = t.merge(crosswalk(), on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk lacks {sorted(m[m.group_id.isna()].source_code.unique())}")
    m["count"] = m.n * m.share
    counts = m[["unit_id", "group_id", "count", "basis", "confidence"]].copy()
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    u = counties()
    miss = sorted(set(pop.index) ^ set(u.unit_id))
    if miss:
        raise ValueError(f"counties without a match: {miss}")
    u["name"] = u.unit_id
    u["admin_level"] = 1
    u["source_pop"] = u.unit_id.map(pop)
    res = model_regions(ISO3, u[["unit_id", "name", "admin_level", "source_pop", "geometry"]].to_crs(4326), counts)
    res.meta.update({
        "sources": ["KSH Census 2022: constituency (OEVK) data, sheet Személy; table 1.1.6.2"],
        "unit_level": "county (19 + Budapest), from 106 constituencies",
        "placement": "within-county by GREG homelands (D-020)",
        "boundaries": "geoBoundaries HUN ADM2 (OSM 2017) dissolved to counties", "source_total": int(pop.sum()),
        "method": "minority 18+ counts by county scaled to national all-age totals; Hungarian and no-answer split the residual in national proportion",
    })
    return res
