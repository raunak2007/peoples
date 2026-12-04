"""Pakistan: 7th Population and Housing Census 2023, Table 11 (mother tongue) by tehsil.

Language is the basis. Table 11 gives 15 mother tongues plus "Others" for every district and its
tehsils / talukas / sub-divisions / sub-tehsils (the finest unit; called "tehsil" here) in the
four provinces and Islamabad. Azad Jammu & Kashmir and Gilgit-Baltistan have no Table 11 and are
left out: their grid cells within 5 km of a tehsil join that tehsil, the rest take the national mix
(the pipeline's "rest" unit; build stats `rest_pop`).

Boundaries: OCHA COD-AB for Pakistan (adm3, valid from 2022-09-09), which predates some 2023
tehsil changes. Census tehsils are matched to COD tehsils by normalised name within the province
(aliases below, fuzzy matching only inside the census district's COD districts). A district's
unmatched census tehsils become one unit covering the district's unmatched COD tehsils; where no
COD tehsil is left over, the whole census district becomes one unit.
"""
from __future__ import annotations

import difflib
import re
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "pak"
SOURCE_ID = "PAK"
YEAR = 2023
LANGS = ["URDU", "PUNJABI", "SINDHI", "PUSHTO", "BALOCHI", "KASHMIRI", "SARAIKI", "HINDKO", "BRAHVI", "SHINA",
         "BALTI", "MEWATI", "KALASHA", "KOHISTANI", "OTHERS"]
FILES = {"table_11_kp_districts.xlsx": "Khyber Pakhtunkhwa", "table_11_punjab_districts.xlsx": "Punjab",
         "table_11_sindh_districts.xlsx": "Sindh", "table_11_balochistan_districts.xlsx": "Balochistan",
         "table_11_islamabad.xlsx": "Islamabad"}
PROV_CODE = {"Khyber Pakhtunkhwa": "KP", "Punjab": "PB", "Sindh": "SD", "Balochistan": "BA", "Islamabad": "IS"}
OVERFULL = 1.3
PROVINCE_ROWS = {"KHYBER PAKHTUNKHWA", "PUNJAB", "SINDH", "BALOCHISTAN", "ISLAMABAD CAPITAL TERRITORY"}
DISTRICT_HEADINGS = {"MALAKAND PROTECTED AREA"}   # a district-level block without the "DISTRICT" suffix
# Census name (normalised; "DISTRICT:NAME" scopes it to one district) -> COD adm3 name (normalised),
# for renamings the fuzzy match misses.
ALIAS = {
    "KHARBAJAUR": "KHAR", "DERAISMAILKHAN": "DIKHAN", "BATTAIRA": "BATTERAKOLAI", "BANKANDRANOLIA": "BANKAD",
    "GHARIKAPOORA": "GARHIKAPURA", "AMBARUTMANKHEL": "AMBAR", "ORAKZAI:CENTRAL": "CENTRALORAKZAI",
    "ORAKZAI:LOWER": "LOWERORAKZAI", "ORAKZAI:UPPER": "UPPERORAKZAI", "GOLARCHISFRAHU": "SHAHEEDFAZILRAHU", "SEHWAN": "SEHWANSHARIF", "MIRWAH": "THARIMEERWAH",
    "TURBAT": "KECHTURBAT", "BULAIDA": "BULEDA", "SONMIANIWINDER": "SONMIANI", "BORI": "LORALAI",
    "QUETTA:CITY": "QUETTACITY", "QUETTA:SADDAR": "QUETTASADDAR", "CHAMANSADDAR": "CHAMAN",
    "JHANG:HAZARI": "ATHARAHAZARI", "KHUSHAB:NOWSHERA": "NAUSHERA", "MANGOCHAR": "KHALIQABAD", "KOHESULEMAN": "DGKHANTRIBALAREA",
    "DEEXCLUDEDAREARAJANPUR": "RAJANPURTRIBALAREA", "LAYYAH": "LEIAH",
}


# Karachi (7 census districts, 30 sub-divisions). Neither COD-AB nor geoBoundaries has the 2023
# sub-divisions; geoBoundaries PAK ADM3 (Pathways Data 2017, ODbL) has the 18 former towns and 6
# cantonments, which hold the sub-divisions as below (by name and location; grid/census ratios
# 0.67-1.48 relative to Karachi's, except Civil Lines vs Clifton Cantonment, 2.5).
KARACHI_DISTRICTS = {"KARACHI CENTRAL DISTRICT", "KARACHI EAST DISTRICT", "KARACHI SOUTH DISTRICT", "KARACHI WEST DISTRICT",
                     "KEAMARI DISTRICT", "KORANGI DISTRICT", "MALIR DISTRICT"}
KARACHI = [
    (["GULBERG"], ["GULBERG TOWN"]), (["NORTH NAZIMABAD"], ["N.NAZIMABAD TOWN"]), (["NEW KARACHI"], ["NEW KARACHI TOWN"]),
    (["LIAQUATABAD", "NAZIMABAD"], ["LIAQATABAD TOWN"]), (["GULSHAN-E-IQBAL"], ["GULSHAN E IQBAL TOWN"]),
    (["FEROZABAD", "JAMSHED QUARTERS"], ["JAMSHED TOWN", "KARACHI CANTONMENT"]), (["AIRPORT"], ["FAISAL CANTONMENT", "MALIR CANTONMENT"]),
    (["GULZAR-E-HIJRI", "GADAP", "MURAD MEMON", "SHAH MUREED"], ["GADAP TOWN"]), (["ORANGI", "MOMINABAD"], ["ORANGI TOWN"]),
    (["SITE", "MANGHOPIR"], ["SITE TOWN"]), (["BALDIA"], ["BALDIA TOWN"]), (["KEAMARI", "MAURIPUR"], ["KIAMARI TOWN", "MANORA CANTONMENT"]),
    (["LYARI", "GARDEN", "ARAM BAGH", "SADDAR"], ["LYARI TOWN", "SADDAR TOWN"]), (["CIVIL LINES"], ["CLIFTON CANTONMENT"]),
    (["KORANGI"], ["KORANGI TOWN", "KORANGI CREEK CANTONMENT"]), (["LANDHI"], ["LANDHI TOWN"]), (["SHAH FAISAL"], ["SHAH FAISAL TOWN"]),
    (["MODEL COLONY"], ["MALIR"]), (["IBRAHIM HYDRI", "BIN QASIM"], ["BIN QASIM TOWN"]),
]


# Hyderabad: COD-AB's Latifabad polygon holds 63k grid people for 801k census people; the 2017
# talukas of geoBoundaries hold Hyderabad City + Hyderabad (1.29M census, 1.26M grid) and Latifabad +
# Qasimabad (1.14M census, 1.30M grid).
HYDERABAD = [(["HYDERABAD CITY", "HYDERABAD"], ["HYDERABAD"]), (["LATIFABAD", "QASIMABAD"], ["LATIFABAD", "QASIMABAD"])]
GB_DISTRICTS = {"KARACHI": (KARACHI_DISTRICTS, KARACHI, " SUB-DIVISION"),
                "HYDERABAD": ({"HYDERABAD DISTRICT"}, HYDERABAD, " TALUKA")}


def gb_units(t: pd.DataFrame, name: str) -> tuple[gpd.GeoDataFrame, pd.DataFrame]:
    """Census sub-divisions of Karachi (or Hyderabad's talukas) on geoBoundaries' 2017 polygons."""
    dists, table, suffix = GB_DISTRICTS[name]
    g = gpd.read_file(RAW / "gb" / "geoBoundaries-PAK-ADM3.geojson").to_crs(4326)
    T = t[(t.kind == "T") & t.district.isin(dists)].copy()
    T["subd"] = T.area.str.replace(suffix, "", regex=False).str.strip()
    T["unit_id"] = None
    rows = []
    for subs, towns in table:
        uid = f"SD-{name}-" + "+".join(norm(x) for x in subs)
        hit = T.subd.isin(subs)
        if hit.sum() != len(subs):
            raise ValueError(f"{name}: census lacks {set(subs) - set(T.subd)}")
        T.loc[hit, "unit_id"] = uid
        poly = g[g.shapeName.isin(towns)]
        if len(poly) != len(towns):
            raise ValueError(f"{name}: geoBoundaries lacks {set(towns) - set(poly.shapeName)}")
        rows += [(uid, geom) for geom in poly.geometry]
    if T.unit_id.isna().any():
        raise ValueError(f"{name}: sub-divisions without a unit: {T[T.unit_id.isna()].subd.tolist()}")
    u = gpd.GeoDataFrame(pd.DataFrame(rows, columns=["unit_id", "geometry"]), geometry="geometry", crs=4326)
    u["geometry"] = u.geometry.make_valid()
    return u.dissolve(by="unit_id").reset_index()[["unit_id", "geometry"]], T.drop(columns="subd")


def cod_grid(cod: gpd.GeoDataFrame) -> dict:
    """Grid population (2025) inside each COD adm3 polygon (read-only use of the grid)."""
    import numpy as np
    from pipeline import cells as C
    cells = C.load_cells("PAK")
    c = cod.reset_index(drop=True)
    lab = C.rasterize_labels(cells, c.geometry, np.arange(1, len(c) + 1, dtype=np.uint32))
    grid = np.bincount(lab, weights=cells.pop.astype(float), minlength=len(c) + 1)[1:]
    return dict(zip(c.adm3_pcode, grid))


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def norm(s: str) -> str:
    s = s.upper()
    s = re.sub(r"\b(DISTRICT|TEHSIL|TALUKA|SUB-DIVISION|SUB-TEHSIL|SUB DIVISION)\b", "", s)
    s = re.sub(r"[^A-Z]", "", s)
    return s


def tok(s: str) -> frozenset:
    return frozenset(w for w in re.split(r"[^A-Z]+", s.upper()) if w and w not in ("DISTRICT", "TEHSIL"))


def read_table11() -> pd.DataFrame:
    """Rows: prov, district, area, kind (D/T), TOTAL and the 15 mother tongues (all sexes, all localities)."""
    out = []
    for f, prov in FILES.items():
        d = pd.read_excel(RAW / "t11" / f, header=None)
        area = loc = dist = None
        for r in d.itertuples(index=False):
            a = str(r[0]).strip()
            if a in ("ALL LOCALITIES", "RURAL", "URBAN"):
                loc = a
                continue
            if a == "ALL SEXES":
                if loc == "ALL LOCALITIES" and area and area not in PROVINCE_ROWS:
                    vals = [0 if str(x).strip() in ("-", "nan") else int(float(x)) for x in r[1:17]]
                    out.append([prov, dist, area, "D" if area == dist else "T"] + vals)
                continue
            if a in ("MALE", "FEMALE", "TRANSGENDER", "nan", "AREA / SEX", "1") or a.startswith("TABLE"):
                continue
            area = a
            if a.endswith(" DISTRICT") or a in DISTRICT_HEADINGS:
                dist = a
    t = pd.DataFrame(out, columns=["prov", "district", "area", "kind", "TOTAL"] + LANGS)
    bad = t[t.kind == "D"].set_index("district").TOTAL - t[t.kind == "T"].groupby("district").TOTAL.sum()
    if (bad.abs() > 0).any():
        raise ValueError(f"tehsils do not sum to districts: {bad[bad != 0].to_dict()}")
    return t


def read_cod() -> gpd.GeoDataFrame:
    p = "/vsizip/" + str(RAW / "cod" / "pak_admin_boundaries.gdb.zip") + "/pak_admin_boundaries.gdb"
    g = gpd.read_file(p, layer="pak_admin3")[["adm1_name", "adm2_name", "adm2_pcode", "adm3_name", "adm3_pcode", "geometry"]]
    g["n3"] = g.adm3_name.map(lambda x: norm(re.sub(r"\s+Town$", "", x)))
    g["n2"] = g.adm2_name.map(norm)
    return g.to_crs(4326)


def match_units(t: pd.DataFrame, cod: gpd.GeoDataFrame, grid: dict | None = None) -> tuple[gpd.GeoDataFrame, pd.DataFrame, dict]:
    """Census tehsils -> unit_id and polygons. Returns units, tehsil->unit table, diagnostics."""
    T = t[t.kind == "T"].copy()
    T["nd"] = T.district.map(norm)
    T["n"] = [ALIAS.get(f"{d}:{n}", ALIAS.get(n, n)) for d, n in zip(T.nd, T.area.map(norm))]
    T["pcode"] = None
    T["how"] = None
    # 1. exact names within the province (district breaks ties)
    for i, r in T.iterrows():
        c = cod[(cod.adm1_name == r.prov) & (cod.n3 == r.n)]
        if len(c) > 1:
            c2 = c[c.n2.map(lambda x: x in r.nd or r.nd in x)]
            c = c2 if len(c2) else c
        if len(c) == 1:
            T.at[i, "pcode"], T.at[i, "how"] = c.adm3_pcode.iloc[0], "exact"
    # A COD tehsil matched by census tehsils of several districts stays with the district of the same name.
    p2n2 = dict(zip(cod.adm3_pcode, cod.n2))
    for pc, g in T[T.pcode.notna()].groupby("pcode"):
        if g.district.nunique() > 1:
            keep = g[[tok(d) <= tok(p2n2[pc]) or tok(p2n2[pc]) <= tok(d) for d in g.district]]
            drop = g.index.difference(keep.index) if len(keep) else g.index[1:]
            T.loc[drop, ["pcode", "how"]] = None
    # COD districts linked to each census district: by exact tehsil matches and by name.
    link: dict[str, set] = {}
    p2d = dict(zip(cod.adm3_pcode, cod.adm2_pcode))
    for r in T[T.pcode.notna()].itertuples():
        link.setdefault(r.district, set()).add(p2d[r.pcode])
    for d, prov in T[["district", "prov"]].drop_duplicates().itertuples(index=False):
        names = cod[cod.adm1_name == prov].drop_duplicates("adm2_pcode")
        nd = norm(d)
        hit = names[(names.n2 == nd) | names.n2.map(lambda x: len(x) > 3 and (x in nd or nd in x))
                    | names.adm2_name.map(lambda x: tok(x) == tok(d))]
        if len(hit) == 0:
            m = difflib.get_close_matches(nd, names.n2.tolist(), n=1, cutoff=0.8)
            hit = names[names.n2.isin(m)]
        link.setdefault(d, set()).update(hit.adm2_pcode)
    # 2. fuzzy names inside the linked COD districts
    used = set(T.pcode.dropna())
    for i, r in T[T.pcode.isna()].iterrows():
        cand = cod[cod.adm2_pcode.isin(link.get(r.district, set())) & ~cod.adm3_pcode.isin(used)]
        m = difflib.get_close_matches(r.n, cand.n3.tolist(), n=1, cutoff=0.75)
        if m:
            pc = cand[cand.n3 == m[0]].adm3_pcode.iloc[0]
            T.at[i, "pcode"], T.at[i, "how"] = pc, "fuzzy"
            used.add(pc)
    # 2b. districts still without any link (renamed new districts): fuzzy over the whole province.
    for i, r in T[T.pcode.isna()].iterrows():
        if link.get(r.district):
            continue
        cand = cod[(cod.adm1_name == r.prov) & ~cod.adm3_pcode.isin(used)]
        m = difflib.get_close_matches(r.n, cand.n3.tolist(), n=1, cutoff=0.85)
        if m:
            pc = cand[cand.n3 == m[0]].adm3_pcode.iloc[0]
            T.at[i, "pcode"], T.at[i, "how"] = pc, "fuzzy"
            used.add(pc)
    for r in T[T.pcode.notna()].itertuples():
        link.setdefault(r.district, set()).add(p2d[r.pcode])
    # 3. units
    prefix = T.prov.map(PROV_CODE)
    T["unit_id"] = None
    geoms = {}
    claimed = set()
    for pc, g in T[T.pcode.notna()].groupby("pcode"):
        uid = prefix[g.index[0]] + "-" + "+".join(sorted(set(g.nd))) + "-" + "+".join(sorted(g.n))
        T.loc[g.index, "unit_id"] = uid
        geoms[uid] = [pc]
        claimed.add(pc)
    info = {"tehsils": len(T), "matched_exact": int((T.how == "exact").sum()), "matched_fuzzy": int((T.how == "fuzzy").sum())}
    rest_units, district_units = [], []
    for d, g in T[T.unit_id.isna()].groupby("district"):
        left = cod[cod.adm2_pcode.isin(link.get(d, set())) & ~cod.adm3_pcode.isin(claimed)]
        dn = norm(d)
        pfx = prefix[g.index[0]]
        if len(left):
            uid = f"{pfx}-{dn}-REST"
            T.loc[g.index, "unit_id"] = uid
            geoms[uid] = list(left.adm3_pcode)
            claimed.update(left.adm3_pcode)
            rest_units.append(d)
        else:
            # No COD polygon left: the unmatched tehsils most likely lie in the district's matched
            # polygons that hold far more grid people than their own census tehsils ("over-full",
            # relative grid/census ratio > OVERFULL). They form one unit with those; only when no
            # polygon is over-full does the whole census district become one unit.
            sib = T[T.district == d]
            over = []
            if grid is not None:
                mu = sib[sib.unit_id.notna()].groupby("unit_id").TOTAL.sum()
                if len(mu) >= 2:   # a single matched unit is the whole district anyway
                    gu = pd.Series({u: sum(grid.get(p, 0.0) for p in geoms[u]) for u in mu.index})
                    r = gu.sum() / sib.TOTAL.sum()
                    over = [u for u in mu.index if gu[u] / mu[u] / r > OVERFULL]
                    if len(over) == len(mu):
                        over = []
            if over:
                uid = f"{pfx}-{dn}-REST"
                pcs = [p for u in over for p in geoms.pop(u)]
                T.loc[g.index, "unit_id"] = uid
                T.loc[sib.index[sib.unit_id.isin(over)], "unit_id"] = uid
                geoms[uid] = pcs
                rest_units.append(d)
                info.setdefault("rest_units_from_overfull", []).append(d)
                continue
            # Whole census district as one unit (its matched tehsils are merged into it).
            uid = f"{pfx}-{dn}-ALL"
            pcs = set(sib.pcode.dropna())
            for u in set(sib.unit_id.dropna()):
                pcs.update(geoms.pop(u, []))
            T.loc[sib.index, "unit_id"] = uid
            if not pcs:
                pcs = set(cod[cod.adm2_pcode.isin(link.get(d, set()))].adm3_pcode)
            geoms[uid] = sorted(pcs)
            district_units.append(d)
    # Polygons claimed by two units (a COD tehsil split between census districts) go to the first.
    seen = {}
    for uid, pcs in list(geoms.items()):
        geoms[uid] = [p for p in pcs if seen.setdefault(p, uid) == uid]
    # COD tehsils in the four provinces that no census tehsil claimed (e.g. Rakhni, merged into Barkhan
    # tehsil in 2023) join the nearest unit of a census district linked to their COD district.
    d2u = T.groupby("district").unit_id.agg(set).to_dict()
    gmap = cod.set_index("adm3_pcode").geometry.to_crs(3857)
    added = []
    for r in cod[~cod.adm3_pcode.isin(seen) & cod.adm1_name.isin(PROV_CODE)].itertuples():
        cands = {u for d, ps in link.items() if r.adm2_pcode in ps for u in d2u.get(d, ())}
        if not cands:
            continue
        g0 = gmap[r.adm3_pcode]
        best = min(sorted(cands), key=lambda u: min(g0.distance(gmap[p]) for p in geoms[u]))
        geoms[best].append(r.adm3_pcode)
        seen[r.adm3_pcode] = best
        added.append(f"{r.adm2_name}/{r.adm3_name} -> {best}")
    info["cod_tehsils_added_to_neighbour"] = added
    info["district_rest_units"] = rest_units
    info["whole_district_units"] = district_units
    info["pop_in_rest_or_district_units"] = int(T[T.unit_id.str.endswith(("-REST", "-ALL"))].TOTAL.sum())
    rows = [(uid, p) for uid, pcs in geoms.items() for p in pcs]
    gp = pd.DataFrame(rows, columns=["unit_id", "adm3_pcode"]).merge(cod[["adm3_pcode", "geometry"]], on="adm3_pcode")
    units = gpd.GeoDataFrame(gp, geometry="geometry", crs=4326)
    units["geometry"] = units.geometry.make_valid()
    units = units.dissolve(by="unit_id").reset_index()[["unit_id", "geometry"]]
    no_geom = sorted(set(T.unit_id) - set(units.unit_id))
    if no_geom:
        raise ValueError(f"units without polygons: {no_geom}")
    unclaimed = cod[~cod.adm3_pcode.isin({p for pcs in geoms.values() for p in pcs})]
    info["cod_tehsils_unused"] = sorted(f"{a}/{b}/{c}" for a, b, c in zip(unclaimed.adm1_name, unclaimed.adm2_name, unclaimed.adm3_name))
    return units, T, info


def merge_mismatched(units: gpd.GeoDataFrame, T: pd.DataFrame, info: dict, lo: float = 0.5, hi: float = 2.0):
    """Merge a census district into one unit when its 2022 tehsil polygons clearly do not hold the
    2023 tehsils: some unit's grid/census ratio, relative to the district's own ratio, is outside
    [lo, hi] (Karachi's sub-divisions vs COD towns, Hyderabad, Kohistan …). Read-only use of the grid."""
    import numpy as np
    from pipeline import cells as C
    cells = C.load_cells("PAK")
    u = units.reset_index(drop=True)
    lab = C.rasterize_labels(cells, u.geometry, np.arange(1, len(u) + 1, dtype=np.uint32))
    grid = np.bincount(lab, weights=cells.pop.astype(float), minlength=len(u) + 1)[1:]
    u["grid"] = grid
    u["census"] = u.unit_id.map(T.groupby("unit_id").TOTAL.sum())
    dist = T.groupby("unit_id").district.agg(lambda s: tuple(sorted(set(s))))
    u["dist"] = u.unit_id.map(dist)
    tot = u.groupby("dist")[["grid", "census"]].transform("sum")
    u["rel"] = (u.grid / u.census) / (tot.grid / tot.census)
    bad = sorted({d for d, r in zip(u.dist, u.rel) if not (lo <= r <= hi)})
    merged = []
    for ds in bad:
        sel = u.dist == ds
        if sel.sum() < 2:
            continue
        uid = T.loc[T.district.isin(ds), "unit_id"].iloc[0].split("-")[0] + "-" + "+".join(norm(d) for d in ds) + "-ALL"
        T.loc[T.unit_id.isin(set(u.loc[sel, "unit_id"])), "unit_id"] = uid
        merged.append(" + ".join(ds))
    if merged:
        m = dict(zip(u.unit_id, u.unit_id))
        for ds in bad:
            sel = u.dist == ds
            if sel.sum() >= 2:
                newid = T.loc[T.district.isin(ds), "unit_id"].iloc[0]
                for x in u.loc[sel, "unit_id"]:
                    m[x] = newid
        units = units.assign(unit_id=units.unit_id.map(m)).dissolve(by="unit_id").reset_index()[["unit_id", "geometry"]]
    info["districts_merged_for_polygon_mismatch"] = merged
    info["pop_in_rest_or_district_units"] = int(T[T.unit_id.str.endswith(("-REST", "-ALL"))].TOTAL.sum())
    return units, T


def run():
    from pipeline.build import AdapterResult
    xw = crosswalk()
    t = read_table11()
    cod = read_cod()
    gbu = [gb_units(t, n) for n in GB_DISTRICTS]
    gb_d = set().union(*(d for d, _, _ in GB_DISTRICTS.values()))
    rest_t = t[~t.district.isin(gb_d)]
    cod_nk = cod[~cod.adm2_name.str.contains("Karachi") & (cod.adm2_name != "Hyderabad")]
    units, T, info = match_units(rest_t, cod_nk, cod_grid(cod_nk))
    units, T = merge_mismatched(units, T, info)
    units = pd.concat([units] + [u for u, _ in gbu], ignore_index=True)
    T = pd.concat([T] + [x for _, x in gbu], ignore_index=True)
    info["geoboundaries_units"] = {n: len(u) for n, (u, _) in zip(GB_DISTRICTS, gbu)}
    info["pop_in_rest_or_district_units"] = int(T[T.unit_id.str.endswith(("-REST", "-ALL"))].TOTAL.sum())
    long = T[["unit_id", "prov"] + LANGS].melt(id_vars=["unit_id", "prov"], value_vars=LANGS, var_name="lang", value_name="n")
    long = long[long.n > 0]
    long["source_code"] = [f"MT|{PROV_CODE[p]}|{l}" if f"MT|{PROV_CODE[p]}|{l}" in set(xw.source_code) else f"MT|{l}"
                           for p, l in zip(long.prov, long.lang)]
    counts = long.merge(xw, on="source_code", how="left")
    if counts.group_id.isna().any():
        raise ValueError(f"crosswalk.csv lacks {sorted(counts[counts.group_id.isna()].source_code.unique())}")
    counts["count"] = counts.n * counts.share
    counts = counts.groupby(["unit_id", "group_id"], as_index=False).agg(
        count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    pop = T.groupby("unit_id").TOTAL.sum()
    names = T.groupby("unit_id").area.agg(lambda s: " + ".join(s.str.title()))
    units["name"] = units.unit_id.map(names)
    units["admin_level"] = 3
    units["source_pop"] = units.unit_id.map(pop)
    # No rescale_group: with one, the pipeline drops the grid people of the unlabelled rest (AJK and
    # Gilgit-Baltistan, 5.3M, which the Tier 4 model fills only without rescale groups). Each unit
    # is therefore matched to the grid people inside its polygon, as before.
    meta = {"sources": ["PBS Census 2023 Table 11 (tehsil)", "OCHA COD-AB Pakistan adm3 (2022)",
                        "geoBoundaries PAK ADM3 (Pathways Data 2017; Karachi towns and cantonments, Hyderabad talukas)"],
            "excluded": "Azad Jammu & Kashmir, Gilgit-Baltistan (no Table 11)", **info}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units[["unit_id", "name", "admin_level", "source_pop", "geometry"]], meta=meta)
