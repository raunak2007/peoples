"""Nepal: National Population and Housing Census 2021, caste/ethnicity and mother tongue by local level.

Source: the NSO census results API (censusapi.cbs.gov.np, read by censusresults.nsonepal.gov.np),
which gives the ten largest castes/ethnicities and mother tongues of every district and every one of
the 753 local levels (palikas), with exact counts. The Nepal Statistical Year Book 2023 (NSO) gives
all 142 castes/ethnicities (Table 1.5) and 124 mother tongues (Table 1.6) by province.

Completing the top-10 lists (per dimension):
1. District: the district's own remainder (total - top 10) is shared out by IPF over the categories
   outside its top 10, with the province's leftover counts (province table - districts' top-10
   counts) as column margins.
2. Local level: each category's district count minus what the local levels list in their top 10 is
   the district pool. Pools go to the local levels' remainders by IPF; a category can only fill a
   remainder of a local level that does not list it.
3. The local levels sum to 0.8% less than the districts (239,098 people, 83% men): institutional
   households (barracks, police, hostels, monasteries), which the NSO counts at district level
   only. That gap is a row of the IPF in step 2 and is then added to the district's local levels in
   proportion to their population (the grid rescales each unit anyway).

Castes/ethnicities -> leaves (`crosswalk.csv`, as in `national_targets.csv`): ethnic groups to their
leaf; hill castes and hill Dalits to `sas.nepali`, except as many as the local level has
Doteli-cluster speakers (Doteli, Baitadeli, Achhami, Bajhangi, Bajureli, Darchuleli, Dadeldhuri) who
go to `sas.doteli`; the 60 Madhesi castes, Musalman and other Tarai groups without an ethnic leaf are
split by the local level's own Tarai mother tongues (Maithili, Bhojpuri, Bajjika, Avadhi, Urdu +
Musalman, Magahi, Hindi, Angika; district mix where the local level has none).

Units: geoBoundaries NPL ADM3 (Open Knowledge Nepal 2020, 777 = 753 local levels + parks and
lakes), matched by name within the district. Rescale group = district (D-014).
"""
from __future__ import annotations

import difflib
import gzip
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "npl"
SOURCE_ID = "NPL_NPHC2021"
YEAR = 2021
SUFFIX = re.compile(r"\b(gaunpalika|rural municipality|sub-?metropolit[i]?an city|metropolit[i]?an city|municipality|mun)\b", re.I)
# API local-level name -> geoBoundaries name (palikas renamed after the 2020 boundaries, or spelt
# too differently for difflib); searched anywhere in the country, nearest to the district.
ALIAS: dict[str, str] = {
    "Diprung Chuichumma Gaunpalika": "Diprung", "Barahachhetra Municipality": "Barah",
    "Limchunbung Gaunpalika": "Sunkoshi", "Rajgadh Gaunpalika": "Belhi Chapena",
    "Aamachhodingmo Gaunpalika": "Parbati Kunda", "Narpa Bhumi Gaunpalika": "Narphu",
    "Manang Ngisyang Gaunpalika": "Neshyang", "Lo Ghekar Damodarkunda Gaunpalika": "Dalome",
    "Pokhara Metropolitian City": "Pokhara Lekhnath", "Pariwartan Gaunpalika": "Duikholi",
    "Sunil Smriti Gaunpalika": "Sukidaha", "Gangadev Gaunpalika": "Suwarnabati",
    "Ruruchhetra Gaunpalika": "Ruru", "Mugumakarmarog Gaunpalika": "Mugum Karmarong",
    "Bheri Malika Municipality": "Bheri", "Nalgad Municipality": "Tribeni Nalagad",
    "Aathabisakot Municipality": "Aathbiskot", "Kumakh Gaunpalika": "Kumakhmalika",
    "Siddha Kumakh Gaunpalika": "Dhorchaur", "Jagannath Gaunpalika": "Kanda",
    "Khaptad Chhededaha Gaunpalika": "Chhededaha", "Khaptad Chhanna Gaunpalika": "Khaptadchhanna",
    "Byas Gaunpalika": "Byas", "Sayal Gaunpalika": "Sayal", "Bogatan Phudsil Gaunpalika": "Bogtan",
    "Janaki Gaunpalika": "Janki", "Dodhara Chandani Municipality": "Mahakali",
    "Tarakeshwor Gaunpalika": "Tarkeshwar",   # Nuwakot; geoBoundaries' "Tarakeshwor" is Kathmandu's
}
# Local levels without a polygon of their own: merged with a neighbour of the same district
# (Bajhang's Bungal polygon includes Saipal).
MERGE = {(70, "Saipal Gaunpalika"): "Bungal Municipality"}


def key(s: str) -> str:
    return re.sub(r"[^a-z]", "", str(s).lower())


def lname(s: str) -> str:
    return key(SUFFIX.sub("", s))


# ------------------------------------------------------------------ readers

def read_api() -> dict:
    """{ep: {"dist": {d: (prov, total, {cat: n})}, "loc": {(d, m): (total, {cat: n})}}}"""
    out: dict = {}
    with gzip.open(RAW / "fine" / "nphc2021_api_caste_mt_religion_local.jsonl.gz", "rt") as f:
        for line in f:
            r = json.loads(line)
            if r["ep"] == "religion":
                continue
            d = r["resp"]["data"]
            s = d["countSeries"][0]
            top = {key(c): float(v) for c, v in zip(d["categories"], s["data"])}
            e = out.setdefault(r["ep"], {"dist": {}, "loc": {}})
            if r["municipality"] is None:
                e["dist"][int(r["district"])] = (int(r["province"]), float(s["total"]), top)
            else:
                e["loc"][(int(r["district"]), int(r["municipality"]))] = (float(s["total"]), top)
    return out


def read_province_table(first: str, last: str) -> pd.DataFrame:
    """Year book table (rows: categories, columns: Nepal + 7 provinces), keyed by normalised name."""
    lines = (RAW / "yb" / "yb.txt").read_text().split("\n")
    i0 = next(i for i, l in enumerate(lines) if first in l)
    i1 = next(i for i, l in enumerate(lines) if last in l)
    rows = []
    for l in lines[i0:i1]:
        m = re.match(r"^\s*(\d+)\s+(.+?)\s+((?:[\d-]+\s+){7}[\d-]+)\s*$", l)
        if m:
            rows.append([m.group(2).strip()] + [0 if x == "-" else int(x) for x in m.group(3).split()])
    t = pd.DataFrame(rows, columns=["name", "nepal", 1, 2, 3, 4, 5, 6, 7])
    t["key"] = t.name.map(key)
    if t.nepal.sum() != 29164578:
        raise ValueError(f"{first}: rows sum to {t.nepal.sum()}")
    return t.set_index("key")


# API names that differ from the year book's (normalised)
API_KEY = {"magardhut": "magar", "signlanguage": "signlang"}


# ------------------------------------------------------------------ completion of top-10 lists

def ipf(seed: np.ndarray, rows: np.ndarray, cols: np.ndarray, it: int = 300) -> np.ndarray:
    """Fit seed to row and column margins; ends on the columns, so category totals are exact and a
    row the seed cannot fill exactly (too few categories allowed) is off instead."""
    x = seed.astype(float).copy()
    cols = cols * (rows.sum() / cols.sum()) if cols.sum() > 0 else cols
    # rows the seed cannot fill at all (every pool category is in their top 10): any category
    bad = (x.sum(1) <= 0) & (rows > 0)
    x[bad] = 1.0
    for _ in range(it):
        rs = x.sum(1)
        x *= np.where(rs > 0, rows / np.where(rs > 0, rs, 1), 0)[:, None]
        cs = x.sum(0)
        x *= np.where(cs > 0, cols / np.where(cs > 0, cs, 1), 0)[None, :]
    return x


def complete(api: dict, prov: pd.DataFrame) -> tuple[dict, dict]:
    """Full category vectors per local level: {(d, m): {cat: n}}, plus diagnostics."""
    dist, loc = api["dist"], api["loc"]
    for t in [v[2] for v in dist.values()] + [v[1] for v in loc.values()]:
        for c in list(t):
            k = API_KEY.get(c, c)
            if k != c:
                t[k] = t.pop(c)
    unknown = {c for v in dist.values() for c in v[2]} | {c for v in loc.values() for c in v[1]}
    unknown -= set(prov.index)
    if unknown:
        raise ValueError(f"API categories not in the year book table: {sorted(unknown)}")
    cats = list(prov.index)
    ci = {c: i for i, c in enumerate(cats)}
    info = {"gap": 0.0}
    full_d: dict[int, np.ndarray] = {}
    for p in range(1, 8):
        ds = sorted(d for d, v in dist.items() if v[0] == p)
        left = prov[p].to_numpy(dtype=float).copy()
        seed = np.ones((len(ds), len(cats)))
        rows = np.zeros(len(ds))
        top = np.zeros((len(ds), len(cats)))
        lb = np.zeros((len(ds), len(cats)))     # what the district's local levels list in their top 10
        for i, d in enumerate(ds):
            _, T, t = dist[d]
            for (dd, m), (_, tl) in loc.items():
                if dd == d:
                    for c, n in tl.items():
                        lb[i, ci[c]] += n
            for c, n in t.items():
                top[i, ci[c]] = n
                seed[i, ci[c]] = 0
                lb[i, ci[c]] = 0
            rows[i] = T - sum(t.values()) - lb[i].sum()
        info.setdefault("district_rows_below_local_tops", int((rows < 0).sum()))
        rows = np.clip(rows, 0, None)
        left = np.clip(left - top.sum(0) - lb.sum(0), 0, None)
        x = ipf(seed, rows, left)
        for i, d in enumerate(ds):
            full_d[d] = top[i] + lb[i] + x[i]
    out: dict = {}
    by_d: dict[int, list] = defaultdict(list)
    for (d, m) in loc:
        by_d[d].append(m)
    for d, ms in by_d.items():
        ms = sorted(ms)
        T_l = np.array([loc[(d, m)][0] for m in ms])
        top = np.zeros((len(ms), len(cats)))
        seed = np.ones((len(ms) + 1, len(cats)))
        for i, m in enumerate(ms):
            for c, n in loc[(d, m)][1].items():
                top[i, ci[c]] = n
                seed[i, ci[c]] = 0
        gap = max(dist[d][1] - T_l.sum(), 0.0)
        info["gap"] += gap
        rows = np.append(T_l - top.sum(1), gap)
        pool = np.clip(full_d[d] - top.sum(0), 0, None)
        x = ipf(seed, rows, pool)
        v = top + x[:-1] + np.outer(T_l / T_l.sum(), x[-1])
        for i, m in enumerate(ms):
            out[(d, m)] = v[i]
    return out, cats, info


# ------------------------------------------------------------------ units

def read_units(api_loc: list[tuple[int, int]]) -> tuple[gpd.GeoDataFrame, dict, dict]:
    """geoBoundaries ADM3 polygons matched to API local levels: returns polygons and {(d, m): shapeID}."""
    names = {(int(r["district"]), int(r["value"])): r["label"]
             for r in json.loads((RAW / "fine" / "nphc2021_locations.json").read_text())["municipalities"]}
    g = gpd.read_file(RAW / "bound" / "geoBoundaries-NPL-ADM3.geojson").to_crs(4326)
    g["k"] = g.shapeName.map(lname)
    rp = g.representative_point()
    g["x"], g["y"] = rp.x, rp.y
    uniq = g.k.value_counts()
    match: dict = {}
    # 1. names unique in the country locate each district (the ADM2 layer does not nest cleanly)
    anchor: dict[int, list] = defaultdict(list)
    for (d, m) in api_loc:
        k = lname(ALIAS.get(names[(d, m)], names[(d, m)]))
        if uniq.get(k, 0) == 1:
            anchor[d].append(g.index[g.k == k][0])
    info = {"fuzzy": {}, "unmatched": []}
    used: set = set()
    for d in sorted({d for d, _ in api_loc}):
        # candidates: polygons whose point lies within 0.15 deg of the hull of the district's anchors
        hull = g.loc[anchor[d]].unary_union.convex_hull.buffer(0.15)
        cand = g[rp.within(hull)]
        ms = sorted(m for dd, m in api_loc if dd == d and (d, names[(d, m)]) not in MERGE)
        pend = []
        for m in ms:
            k = lname(ALIAS.get(names[(d, m)], names[(d, m)]))
            hit = (g if names[(d, m)] in ALIAS else cand)
            hit = hit[(hit.k == k) & ~hit.shapeID.isin(used)]
            if len(hit) > 1:   # duplicate names: the one nearest the district's anchors
                cx, cy = g.loc[anchor[d], "x"].mean(), g.loc[anchor[d], "y"].mean()
                hit = hit.iloc[np.argsort((hit.x - cx) ** 2 + (hit.y - cy) ** 2).to_numpy()]
            if len(hit) >= 1:
                match[(d, m)] = hit.shapeID.iloc[0]
                used.add(hit.shapeID.iloc[0])
            else:
                pend.append(m)
        for m in pend:
            k = lname(names[(d, m)])
            pool = cand[~cand.shapeID.isin(used)]
            c = difflib.get_close_matches(k, list(pool.k), n=1, cutoff=0.7)
            if not c:
                info["unmatched"].append(f"{d}/{names[(d, m)]}")
                continue
            sid = pool[pool.k == c[0]].shapeID.iloc[0]
            match[(d, m)] = sid
            used.add(sid)
            info["fuzzy"][f"{d}/{names[(d, m)]}"] = pool[pool.k == c[0]].shapeName.iloc[0]
    for (d, n), tgt in MERGE.items():
        m = next(m for (dd, m) in api_loc if dd == d and names[(d, m)] == n)
        mt = next(m for (dd, m) in api_loc if dd == d and names[(d, m)] == tgt)
        match[(d, m)] = match[(d, mt)]
        info.setdefault("merged", {})[n] = tgt
    # Polygons no local level claims (parks and reserves, second parts of split palikas, Pandav Gupha
    # in Bajura) join the nearest claimed polygon, so their few inhabitants take a local mix.
    free = g[~g.shapeID.isin(used)]
    info["polygons_joined_to_neighbour"] = sorted(free.shapeName)
    claimed = g[g.shapeID.isin(used)].to_crs(32645)
    near = gpd.sjoin_nearest(free.to_crs(32645)[["shapeID", "geometry"]].assign(geometry=lambda x: x.representative_point()),
                             claimed[["shapeID", "geometry"]], how="left")
    g["unit_sid"] = g.shapeID.map(dict(zip(near.shapeID_left, near.shapeID_right))).fillna(g.shapeID)
    return g, match, names, info


# ------------------------------------------------------------------ run

def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False)


def run():
    from pipeline.build import AdapterResult
    api = read_api()
    t15 = read_province_table("Table 1.5 : Population by Caste/Ethnicity and Province", "Table 1.6 : Population by Mother Tongue")
    t16 = read_province_table("Table 1.6 : Population by Mother Tongue and Province", "Table 1.7 : Area, Population")
    caste, ccats, cinfo = complete(api["caste"], t15)
    mt, mcats, minfo = complete(api["mother-tongue"], t16)
    xw = crosswalk()
    cmap = {key(s.split("|", 1)[1]): (g, b, c) for s, g, b, c in zip(xw.source_code, xw.group_id, xw.basis, xw.confidence) if s.startswith("CASTE|")}
    mmap = {key(s.split("|", 1)[1]): g for s, g in zip(xw.source_code, xw.group_id) if s.startswith("MT|")}
    miss = [c for c in ccats if c not in cmap]
    if miss:
        raise ValueError(f"crosswalk.csv lacks castes {miss}")
    doteli = np.array([mmap.get(c) == "sas.doteli" for c in mcats])
    tarai_leaf = [mmap.get(c) for c in mcats]
    tarai = np.array([g is not None and g != "sas.doteli" for g in tarai_leaf])
    hill = np.array([cmap[c][0] == "POOL_HILL" for c in ccats])
    madh = np.array([cmap[c][0] == "POOL_MADHESI" for c in ccats])
    direct = [(i, cmap[c]) for i, c in enumerate(ccats) if not cmap[c][0].startswith("POOL_")]
    tl = sorted({g for g in tarai_leaf if g and g != "sas.doteli"})
    tl_i = {g: i for i, g in enumerate(tl)}
    T = np.zeros((len(mcats), len(tl)))
    for i, g in enumerate(tarai_leaf):
        if g in tl_i:
            T[i, tl_i[g]] = 1.0
    rows = []
    dist_mix: dict[int, np.ndarray] = defaultdict(lambda: np.zeros(len(tl)))
    for (d, m), v in mt.items():
        dist_mix[d] += v @ T
    nat_mix = sum(dist_mix.values())
    info = {"pop_local_levels": 0.0, "institutional_gap": cinfo["gap"], "madhesi_pool_by_district_mix": 0.0}
    for (d, m), cv in caste.items():
        u = f"{d}_{m}"
        mv = mt[(d, m)]
        for i, (g, b, c) in direct:
            rows.append((u, g, cv[i], b, c))
        H = cv[hill].sum()
        dot = min(H, mv[doteli].sum())
        rows.append((u, "sas.doteli", dot, "language", "medium"))
        rows.append((u, "sas.nepali", H - dot, "self_id", "high"))
        P = cv[madh].sum()
        mix = mv @ T
        if mix.sum() < 1:
            mix = dist_mix[d] if dist_mix[d].sum() > 0 else nat_mix
            info["madhesi_pool_by_district_mix"] += P
        for g, s in zip(tl, mix / mix.sum()):
            rows.append((u, g, P * s, "language", "medium"))
        info["pop_local_levels"] += cv.sum()
    counts = pd.DataFrame(rows, columns=["unit_id", "group_id", "count", "basis", "confidence"])
    counts = counts[counts["count"] > 0]
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR

    g, match, names, uinfo = read_units(list(caste))
    info.update(uinfo)
    unmatched = [k for k in caste if k not in match]
    if unmatched:
        raise ValueError(f"local levels without polygon: {[names[k] for k in unmatched]}")
    sid = {f"{d}_{m}": s for (d, m), s in match.items()}
    counts["unit_id"] = counts.unit_id.map(sid)
    pop = counts.groupby("unit_id")["count"].sum()
    u = g[g.unit_sid.isin(pop.index)][["unit_sid", "geometry"]].dissolve(by="unit_sid").reset_index()
    u = u.rename(columns={"unit_sid": "unit_id"})
    rev = {s: k for k, s in match.items()}
    u["name"] = [names[rev[s]] for s in u.unit_id]
    u["admin_level"] = 3
    u["source_pop"] = u.unit_id.map(pop)
    u["rescale_group"] = [f"D{rev[s][0]:02d}" for s in u.unit_id]
    meta = {"sources": ["NSO Nepal, NPHC 2021, census results API (top-10 caste/ethnicity and mother tongue by local level)",
                        "NSO Nepal, Statistical Year Book 2023, Tables 1.5 and 1.6 (province)",
                        "geoBoundaries NPL ADM3 (Open Knowledge Nepal 2020)"], **info}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=u[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], meta=meta)
