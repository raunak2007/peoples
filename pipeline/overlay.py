"""Cited overlays for groups that censuses miss or old maps misplace (owner audit 3; D-038).

Runs after `resolve`, before dots are placed, on the counts table (one row per unit label and leaf).
Each overlay moves people between groups inside a unit; unit totals never change.

1. Jews (taxonomy/overlays/jewish_countries.csv, jewish_regions.csv). Most censuses do not count
   Jews as an ethnic group, and the 1960s homeland map places Jewish communities that have since
   left (Iran, Iraq, Central Asia). Every country's Jewish total is set to DellaPergola's 2024
   core Jewish population (zero for countries he does not list), split into Ashkenazi, Sephardi,
   Mizrahi and other Jewish groups by the cited country shares.
   Where: where the data already count between half and twice the target, their distribution is
   kept and scaled. Otherwise the cited metro, city and region shares place them (cells within a radius
   of each place, weighted by population), and the rest goes to urban cells across the country.
   Who they replace: people of European and Middle Eastern groups, and vague answers, in the same
   unit (the census put Jews there); failing those, everyone in the unit. People removed because
   a country's count was too high go back to the unit's other groups.
2. White Latin Americans (latam_selfid.csv, latam_white_origin.csv). Where a census has no white
   category (Mexico, Chile, Colombia …), white people are inside "mestizo" or "no ethnic group".
   If the country's European total is below its cited self-identified white share, the gap is
   taken from mestizo, mixed and vague answers in proportion, unit by unit, and given the cited
   European origin mix (Spanish where no mix is cited). Never lowers a census count.
3. European minorities elsewhere (european_minorities.csv): raises the European total to the cited
   figure, in urban cells, taking from all groups in proportion. Never lowers a census count.

Moved people are recorded as basis `modelled`, confidence `low`, source `overlay:<name>`.
"""
from __future__ import annotations

import csv
import math
from functools import lru_cache

import numpy as np
import pandas as pd

from .paths import ROOT
from .taxonomy import load_groups, macro_groups

OV = ROOT / "taxonomy" / "overlays"
URBAN_CELL = 15.0          # people per 100 m cell (1,500 per km²): urban for spreading
RURAL_WEIGHT = 0.1
PEOPLE_PER_DOT_MIN = 100
POST_CENSUS_ORIGINS = {"UKR", "VEN", "HKG"}
POST_CENSUS_SKIP = {"RUS", "BLR", "KAZ", "UKR", "VEN"}
RADIUS_KM = {"city": 20.0, "metro": 45.0, "admin1": 160.0}
MAX_UNIT_SHARE = 0.95      # an overlay group may take at most this share of a unit (Hasidic tracts reach 90%+)


# ---------------------------------------------------------------- inputs

def _rows(name: str) -> list[dict]:
    p = OV / name
    if not p.exists():
        return []
    with p.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _f(x) -> float | None:
    try:
        return float(x) if str(x).strip() != "" else None
    except ValueError:
        return None


def _mix(spec: str) -> dict[str, float]:
    out = {}
    for part in (spec or "").split("|"):
        if ":" in part:
            g, w = part.split(":", 1)
            if _f(w):
                out[g.strip()] = float(w)
    return out


@lru_cache(maxsize=1)
def _tax():
    raw, _ = load_groups()
    kids: dict[str, list[str]] = {}
    for n in raw:
        if n["parent"]:
            kids.setdefault(n["parent"], []).append(n["id"])
    def leaves(x):
        return [x] if x not in kids else [l for k in kids[x] for l in leaves(k)]
    _, macro_of = macro_groups(raw)
    return set(leaves("mena.jewish")) | set(leaves("eeu.ashkenazi_jewish")), macro_of


@lru_cache(maxsize=1)
def jewish_targets() -> dict[str, dict[str, float]]:
    """iso3 -> {leaf: people}."""
    out = {}
    for r in _rows("jewish_countries.csv"):
        t = _f(r["core_jewish_pop"])
        if t is None:
            continue
        mix = {"mena.ashkenazi": _f(r["ashkenazi_share"]) or 0, "mena.sephardi": _f(r["sephardi_share"]) or 0,
               "mena.mizrahi": _f(r["mizrahi_share"]) or 0}
        other = _f(r["other_share"]) or 0
        om = _mix(r["other_group_ids"])
        if other and om:
            s = sum(om.values())
            for g, w in om.items():
                mix[g] = mix.get(g, 0) + other * w / s
        elif other:
            mix["mena.ashkenazi"] += other
        s = sum(mix.values()) or 1
        out[r["iso3"].upper()] = {g: t * w / s for g, w in mix.items() if w > 0}
    return out


@lru_cache(maxsize=1)
def jewish_places() -> dict[str, list[tuple[float, float, float | None, float]]]:
    """iso3 -> [(lon, lat, share or None, radius km)]."""
    out: dict[str, list] = {}
    for r in _rows("jewish_regions.csv"):
        lon, lat = _f(r["lon"]), _f(r["lat"])
        if lon is None or lat is None:
            continue
        out.setdefault(r["iso3"].upper(), []).append((lon, lat, _f(r["share_of_country"]), RADIUS_KM.get(r["place_type"].strip(), 45.0)))
    return out


FINE_SCALE = {"USA": 6_300_000 / 7_731_850}


@lru_cache(maxsize=1)
def jewish_places_fine() -> dict[str, list[tuple[float, float, float, float]]]:
    """iso3 -> [(lon, lat, people, radius km)] from community studies (jewish_places_fine.csv)."""
    out: dict[str, list] = {}
    for r in _rows("jewish_places_fine.csv"):
        lon, lat, n, rad = _f(r.get("lon")), _f(r.get("lat")), _f(r.get("people")), _f(r.get("radius_km"))
        if None not in (lon, lat, n) and n > 0:
            out.setdefault(r["iso3"].upper(), []).append((lon, lat, n, rad or 3.0))
    return out


def _km(lon1, lat1, lon2, lat2) -> float:
    return math.hypot((lon1 - lon2) * math.cos(math.radians((lat1 + lat2) / 2)) * 111.32, (lat1 - lat2) * 110.57)


def jewish_place_list(iso3: str, T: float) -> list[tuple[float, float, float | None, float]]:
    """Coarse metro/region shares plus fine neighbourhood counts. A neighbourhood's people are
    taken out of the coarse place whose circle contains it, so nobody is placed twice."""
    coarse = [list(p) for p in jewish_places().get(iso3, [])]
    fine = []
    # US community studies count a broader "Jewish community" (incl. partly Jewish) than the
    # core population the national total uses: scale by core / community (6.30M / 7.73M).
    scale = FINE_SCALE.get(iso3, 1.0)
    for lon, lat, n, rad in jewish_places_fine().get(iso3, []):
        share = min(n * scale / T, 1.0) if T > 0 else 0.0
        fine.append((lon, lat, share, rad))
        for p in coarse:
            if p[2] and _km(lon, lat, p[0], p[1]) <= p[3]:
                p[2] = max(0.0, p[2] - share)
                break
    return fine + [tuple(p) for p in coarse]


# ---------------------------------------------------------------- spatial helpers

def _mask(c: pd.DataFrame, pred) -> np.ndarray:
    """Row mask from a test on group ids, evaluated once per distinct group (tables run to tens of millions of rows)."""
    g = c["group_id"]
    if not isinstance(g.dtype, pd.CategoricalDtype):
        g = g.astype("category")
    cats = np.array([bool(pred(str(x))) for x in g.cat.categories] + [False])
    return cats[g.cat.codes.to_numpy()]      # code -1 (missing) maps to the trailing False


def _urban_by_label(cells, lab: np.ndarray, chunk: int = 20_000_000) -> pd.Series:
    """Sum over each label's cells of pop (urban cells) or pop × RURAL_WEIGHT (rural), in chunks."""
    nlab = int(lab.max()) + 1 if len(lab) else 1
    acc = np.zeros(nlab)
    for i in range(0, len(lab), chunk):
        p = cells.pop[i:i + chunk].astype(np.float64)
        acc += np.bincount(lab[i:i + chunk], weights=np.where(p >= URBAN_CELL, p, p * RURAL_WEIGHT), minlength=nlab)
    s = pd.Series(acc)
    return s[s > 0]


def _place_weights(cells, lab, places, factor: np.ndarray | None = None) -> pd.Series:
    """Label weights summing to 1: cited place shares over the cells near each place (by population),
    the rest over urban cells. Only the band of rows around each place is scanned (cells.idx is
    sorted row-major), so memory stays small even for the US grid (212 M cells)."""
    W = cells.shape[1]
    t = cells.transform
    nlab = int(lab.max()) + 1 if len(lab) else 1
    acc = np.zeros(nlab)

    def near(plon, plat, rkm):
        rc, cc = (plat - t.f) / t.e, (plon - t.c) / t.a
        dr = rkm / (110.57 * abs(t.e)); dc = rkm / (111.32 * max(0.05, math.cos(math.radians(plat))) * abs(t.a))
        r0, r1 = max(0, int(math.floor(rc - dr))), int(math.ceil(rc + dr))
        lo, hi = np.searchsorted(cells.idx, [r0 * W, (r1 + 1) * W])
        sub = cells.idx[lo:hi]
        rows, cols = sub // W, sub % W
        m = ((rows - rc) / dr) ** 2 + ((cols - cc) / dc) ** 2 <= 1.0
        return lo, hi, m

    used = 0.0
    unknown = []
    for plon, plat, share, rkm in places:
        if not share:
            unknown.append((plon, plat, rkm))
            continue
        lo, hi, m = near(plon, plat, rkm)
        v = np.bincount(lab[lo:hi][m], weights=cells.pop[lo:hi][m].astype(np.float64), minlength=nlab)
        if factor is not None:
            v = v * factor
        if v.sum() <= 0:
            continue
        acc += share * v / v.sum()
        used += share
    rest = max(0.0, 1.0 - used)
    if unknown and rest > 0:            # named places without a share: half the remainder, by population
        sub = np.zeros(nlab)
        for plon, plat, rkm in unknown:
            lo, hi, m = near(plon, plat, min(rkm, 25.0))
            sub += np.bincount(lab[lo:hi][m], weights=cells.pop[lo:hi][m].astype(np.float64), minlength=nlab)
        if factor is not None:
            sub = sub * factor
        if sub.sum() > 0:
            acc += rest * 0.5 * sub / sub.sum()
            rest *= 0.5
    if rest > 0:
        u = _urban_by_label(cells, lab)
        if factor is not None:
            u = u * factor[u.index.to_numpy()]
        if u.sum() > 0:
            acc[u.index.to_numpy()] += rest * u.to_numpy() / u.sum()
    w = pd.Series(acc)
    w = w[w > 0]
    return w / w.sum() if w.sum() > 0 else w


def _cap(want: pd.Series, room: pd.Series) -> pd.Series:
    """Cap per-label wants at `room`, moving the excess to labels with room left (two passes)."""
    want = want.reindex(room.index, fill_value=0.0)
    total = want.sum()
    for _ in range(4):
        over = (want - room).clip(lower=0)
        if over.sum() < 1:
            break
        want = want - over
        free = (room - want).clip(lower=0)
        if free.sum() <= 0:
            break
        want = want + over.sum() * free / free.sum()
    return want * (total / want.sum()) if want.sum() > total else want


# ---------------------------------------------------------------- moving people

def _take(c: pd.DataFrame, amount: pd.Series, donor_mask: np.ndarray) -> tuple[pd.DataFrame, pd.Series]:
    """Remove `amount` (per label) from donor rows in proportion. Returns (table, amount not found)."""
    lab = c["label"].to_numpy()
    cnt = c["count"].to_numpy(dtype=float).copy()
    dsum = pd.Series(np.where(donor_mask, cnt, 0.0)).groupby(lab).sum()
    amt = amount.reindex(dsum.index, fill_value=0.0)
    f = (amt / dsum.where(dsum > 0)).fillna(0).clip(upper=1.0)
    fr = pd.Series(lab).map(f).fillna(0).to_numpy()
    cnt = np.where(donor_mask, cnt * (1 - fr), cnt)
    got = (dsum * f).reindex(amount.index, fill_value=0.0)
    c = c.assign(count=cnt)
    return c, (amount - got).clip(lower=0)


def _add(c: pd.DataFrame, per_label: pd.Series, mix: dict[str, float], source: str) -> pd.DataFrame:
    s = sum(mix.values())
    parts = []
    for g, w in mix.items():
        v = per_label * (w / s)
        v = v[v > 0]
        if len(v):
            parts.append(pd.DataFrame({"label": v.index.to_numpy(), "group_id": g, "count": v.to_numpy()}))
    if not parts:
        return c
    return _add_rows(c, pd.concat(parts, ignore_index=True), source)


def _add_rows(c: pd.DataFrame, add: pd.DataFrame, source: str) -> pd.DataFrame:
    """Append (label, group_id, count) rows as modelled, low-confidence rows from `source`."""
    add = add.assign(unit_id=add["label"].astype(str), basis="modelled", confidence="low", source_id=source, year=None)
    cols = c.columns
    for k in ("unit_id", "group_id", "basis", "confidence", "source_id"):
        if k in cols and isinstance(c[k].dtype, pd.CategoricalDtype):
            vals = pd.Index(pd.unique(add[k].astype(str)))
            c[k] = c[k].cat.add_categories(vals.difference(c[k].cat.categories))
            add[k] = pd.Categorical(add[k].astype(str), categories=c[k].cat.categories)
    return pd.concat([c, add[cols]], ignore_index=True)


def _give_back(c: pd.DataFrame, amount: pd.Series, mask_other: np.ndarray) -> pd.DataFrame:
    """Add `amount` per label to the label's `mask_other` rows in proportion."""
    lab = c["label"].to_numpy()
    cnt = c["count"].to_numpy(dtype=float)
    osum = pd.Series(np.where(mask_other, cnt, 0.0)).groupby(lab).sum()
    f = (amount.reindex(osum.index, fill_value=0.0) / osum.where(osum > 0)).fillna(0)
    fr = pd.Series(lab).map(f).fillna(0).to_numpy()
    return c.assign(count=np.where(mask_other, cnt * (1 + fr), cnt))


# ---------------------------------------------------------------- overlays

def jewish(iso3: str, c: pd.DataFrame, lab: np.ndarray, cells, info: dict) -> pd.DataFrame:
    jl, macro_of = _tax()
    target = jewish_targets().get(iso3, {})
    T = sum(target.values())
    is_j = _mask(c, lambda g: g in jl)
    J = pd.Series(np.where(is_j, c["count"].to_numpy(dtype=float), 0.0)).groupby(c["label"].to_numpy()).sum()
    J0 = float(J.sum())
    if T < 1 and J0 < 1:
        return c
    unit_tot = c.groupby("label")["count"].sum()
    # where Jews should be
    if T >= 1:
        if 0.5 * T <= J0 <= 2 * T:      # a count of the same people: keep where it puts them
            want = J[J > 0] * (T / J0)
            how = "census distribution scaled"
        else:
            # Within each place, Jews go where the census found people of European or non-Arab
            # Middle Eastern background, weighted by the square of that share, so a metro's
            # Jewish population is not spread evenly through all its neighbourhoods (owner, audit 4).
            from .resolve import _arab_leaves
            arabs = _arab_leaves()
            eu = _mask(c, lambda g: (macro_of.get(g) in ("european", "mena") and g not in arabs) or g in jl)
            labs_c = c["label"].to_numpy()
            tot_l = pd.Series(c["count"].to_numpy(dtype=float)).groupby(labs_c).sum()
            eu_l = pd.Series(np.where(eu, c["count"].to_numpy(dtype=float), 0.0)).groupby(labs_c).sum()
            frac = (eu_l / tot_l).fillna(0.0).clip(0, 1)
            factor = np.zeros(int(max(lab.max() if len(lab) else 0, frac.index.max() if len(frac) else 0)) + 1)
            factor[frac.index.to_numpy()] = frac.to_numpy() ** 2
            places = jewish_place_list(iso3, T)
            want = _place_weights(cells, lab, places, factor) * T
            how = ("neighbourhoods + " if jewish_places_fine().get(iso3) else "") + ("cited places + urban spread" if places else "urban spread")
        room = unit_tot if how == "census distribution scaled" else np.maximum(unit_tot * MAX_UNIT_SHARE, J.reindex(unit_tot.index, fill_value=0.0))
        want = _cap(want, pd.Series(room, index=unit_tot.index))
    else:
        want = pd.Series(dtype=float)
        how = "removed (no core Jewish population listed)"
    want = want.reindex(unit_tot.index, fill_value=0.0)
    cur = J.reindex(unit_tot.index, fill_value=0.0)
    # take out all current Jewish rows; the surplus returns to the unit's other groups
    c = c[~is_j].reset_index(drop=True)
    surplus = (cur - want).clip(lower=0)
    if surplus.sum() > 0:
        c = _give_back(c, surplus, np.ones(len(c), dtype=bool))
    need = (want - cur).clip(lower=0)
    from .resolve import _arab_leaves
    arabs = _arab_leaves()      # Jews are not drawn from Arab groups first (Israel's mixed cities)
    donor = _mask(c, lambda g: (macro_of.get(g) in ("european", "mena") and g not in arabs) or g.startswith("unk."))
    c, short = _take(c, need, donor)
    if short.sum() > 1:
        c, short = _take(c, short, np.ones(len(c), dtype=bool))
    placed = want - short
    c = _add(c, placed[placed > 0], target, "overlay:jewish") if T >= 1 else c
    info["overlay_jewish"] = {"target": round(T), "census_before": round(J0), "placed": round(float(placed.sum())), "where": how}
    return c


@lru_cache(maxsize=1)
def latam() -> dict[str, tuple[float, dict[str, float]]]:
    origins: dict[str, dict[str, float]] = {}
    for r in _rows("latam_white_origin.csv"):
        w = _f(r["share_of_white"])
        if w:
            origins.setdefault(r["iso3"].upper(), {})[r["group_id"].strip()] = w
    out = {}
    for r in _rows("latam_selfid.csv"):
        w = _f(r["white_share"])
        if w:
            iso = r["iso3"].upper()
            out[iso] = (w, origins.get(iso) or {"seu.spanish": 1.0})
    return out


@lru_cache(maxsize=1)
def european_minorities() -> dict[str, tuple[float, dict[str, float]]]:
    out = {}
    for r in _rows("european_minorities.csv"):
        n = _f(r["european_pop"])
        if n:
            out[r["iso3"].upper()] = (n, _mix(r["main_origins"]) or {"nwe.european_unspecified": 1.0})
    return out


def _european_total(c: pd.DataFrame, macro_of) -> float:
    return float(c["count"].to_numpy()[_mask(c, lambda g: macro_of.get(g) == "european")].sum())


def white_latam(iso3: str, c: pd.DataFrame, info: dict) -> pd.DataFrame:
    if iso3 not in latam():
        return c
    share, mix = latam()[iso3]
    _, macro_of = _tax()
    E0 = _european_total(c, macro_of)
    W = share * float(c["count"].sum())
    if E0 >= W - 1:
        return c
    donor = _mask(c, lambda g: macro_of.get(g) == "mixed" or g.startswith("unk."))
    lab = c["label"].to_numpy()
    dl = pd.Series(np.where(donor, c["count"].to_numpy(dtype=float), 0.0)).groupby(lab).sum()
    if dl.sum() <= 0:
        return c
    want = dl * min(0.9, (W - E0) / dl.sum())
    c, short = _take(c, want, donor)
    placed = want - short
    c = _add(c, placed[placed > 0], mix, "overlay:white_latam")
    info["overlay_white_latam"] = {"target": round(W), "census_before": round(E0), "added": round(float(placed.sum()))}
    return c


def european_minority(iso3: str, c: pd.DataFrame, lab: np.ndarray, cells, info: dict) -> pd.DataFrame:
    if iso3 not in european_minorities():
        return c
    n, mix = european_minorities()[iso3]
    _, macro_of = _tax()
    E0 = _european_total(c, macro_of)
    if E0 >= n - 1:
        return c
    unit_tot = c.groupby("label")["count"].sum()
    want = _urban_by_label(cells, lab)
    want = _cap(want / want.sum() * (n - E0), unit_tot * 0.3)
    donor = _mask(c, lambda g: macro_of.get(g) != "european")
    c, short = _take(c, want, donor)
    placed = want - short
    c = _add(c, placed[placed > 0], mix, "overlay:european_minority")
    info["overlay_european"] = {"target": round(n), "census_before": round(E0), "added": round(float(placed.sum()))}
    return c


@lru_cache(maxsize=1)
def second_gen_table() -> dict[str, list[tuple[str, float]]]:
    out: dict[str, list] = {}
    for r in _rows("second_generation.csv"):
        n = _f(r.get("people"))
        note = (r.get("note") or "").upper()
        # Rows for checking only: the source already counts the second generation.
        if "ALREADY_IN_SOURCE" in note or "SAME_AS_SOURCE" in note:
            continue
        if n and r.get("origin_iso3"):
            out.setdefault(r["iso3"].upper(), []).append((r["origin_iso3"].upper(), n))
    return out


def second_generation(iso3: str, c: pd.DataFrame, lab: np.ndarray, cells, info: dict) -> pd.DataFrame:
    """Immigrants' children (owner, audit 4). Where the data count only immigrants or foreign
    citizens, each origin's groups are raised to the cited count of people with that migration
    background (first + second generation; taxonomy/overlays/second_generation.csv), each origin
    group's people split by the origin's ethnic mix (pipeline.origin, with diaspora overrides).
    Never lowers a count. New people go where that group already lives (its own distribution
    when present, else where all the listed origins' groups live, else urban cells) and are taken
    from the other groups of the same unit, at most 60% of them. Whole dots, deterministic."""
    rows = list(second_gen_table().get(iso3, []))
    # Census countries also get the large flows that arrived after their census (audit 4, item 3):
    # people born in Ukraine (since 2022), Venezuela and Hong Kong, raised to the UN DESA 2024 stock.
    # Limited to those origins: for other origins, ancestry censuses already count the people under
    # groups that a birthplace comparison cannot match, and adding stock double-counts them.
    if (ROOT / "sources" / iso3 / "adapter.py").exists() and iso3 not in POST_CENSUS_SKIP:
        from .migrants import stock
        have_o = {o: n for o, n in rows}
        for o, n in (stock().get(iso3) or {}).items():
            if o in POST_CENSUS_ORIGINS and n >= PEOPLE_PER_DOT_MIN and n > have_o.get(o, 0):
                have_o[o] = n
        rows = list(have_o.items())
    if not rows:
        return c
    from .origin import origin_mix
    from .build import PEOPLE_PER_DOT, _seed
    target: dict[str, float] = {}
    for origin, n in rows:
        if origin == iso3:
            continue
        mix = origin_mix(origin, destination=iso3) or {}
        for g, w in mix.items():
            target[g] = target.get(g, 0.0) + n * w
    if not target:
        return c
    lab_c = c["label"].to_numpy()
    cnt = c["count"].to_numpy(dtype=float)
    # Groups the country already has at 3x or more their migration-background figure are native
    # here (e.g. French people in Portugal's mix, for France): neither raised nor protected.
    have = pd.Series(cnt).groupby(c["group_id"].astype(str).to_numpy()).sum()
    target = {g: t for g, t in target.items() if have.get(g, 0.0) < 3 * t}
    if not target:
        return c
    tset = set(target)
    is_t = _mask(c, lambda g: g in tset)
    cur_leaf = have.reindex(list(tset), fill_value=0.0)
    need = {g: t - cur_leaf.get(g, 0.0) for g, t in target.items() if t - cur_leaf.get(g, 0.0) >= PEOPLE_PER_DOT / 2}
    if not need:
        return c
    total_need = sum(need.values())
    # where: each big group by its own distribution, the rest by the listed origins' groups together
    pooled = pd.Series(np.where(is_t, cnt, 0.0)).groupby(lab_c).sum()
    pooled = pooled[pooled > 0]
    if pooled.sum() < 1:
        pooled = _urban_by_label(cells, lab)
    rng = np.random.default_rng(_seed("second_gen", iso3))
    donors_l = pd.Series(np.where(~is_t, cnt, 0.0)).groupby(lab_c).sum()
    parts, small = [], {}
    gid_s = c["group_id"].astype(str).to_numpy()
    for g, n in need.items():
        own = cur_leaf.get(g, 0.0)
        if n >= 0.01 * total_need and own >= 0.05 * target[g]:
            m = gid_s == g
            dist = pd.Series(cnt[m]).groupby(lab_c[m]).sum()
            parts.append((g, dist / dist.sum() * n))
        else:
            small[g] = n
    if small:
        parts.append((None, pooled / pooled.sum() * sum(small.values())))
    # cap each unit at 60% of its other groups, scaling that unit's additions down together
    want_l = sum((e for _, e in parts), pd.Series(dtype=float)).groupby(level=0).sum()
    room = (donors_l * 0.6).reindex(want_l.index, fill_value=0.0)
    scale = (room / want_l).clip(upper=1.0).fillna(0.0)
    add_rows = []
    sg, sw = list(small), np.array(list(small.values()), dtype=float)
    for g, e in parts:
        e = e * scale.reindex(e.index, fill_value=0.0)
        x = e.to_numpy() / PEOPLE_PER_DOT
        k = (np.floor(x) + (rng.random(len(x)) < x - np.floor(x))).astype(np.int64)
        labs = np.repeat(e.index.to_numpy(), k)
        if not len(labs):
            continue
        gids = np.full(len(labs), g, dtype=object) if g else rng.choice(np.array(sg, dtype=object), size=len(labs), p=sw / sw.sum())
        add_rows.append(pd.DataFrame({"label": labs, "group_id": gids}))
    if not add_rows:
        return c
    d = pd.concat(add_rows, ignore_index=True).groupby(["label", "group_id"], as_index=False).size()
    d["count"] = d["size"].astype(float) * PEOPLE_PER_DOT
    per_label = d.groupby("label")["count"].sum()
    c, short = _take(c, per_label, ~is_t)
    placed = float(per_label.sum() - short.sum())
    c = _add_rows(c, d[["label", "group_id", "count"]], "overlay:second_generation")
    info["overlay_second_generation"] = {"origins": len(rows), "target": round(sum(target.values())),
                                         "before": round(float(cur_leaf.sum())), "added": round(placed)}
    return c


def region_split(iso3: str, c: pd.DataFrame, lab: np.ndarray, cells, info: dict) -> pd.DataFrame:
    """Split a national 'unspecified' group by first-level region (taxonomy/overlays/region_split.csv):
    Belgians into Flemish/Walloon by region, Swiss into Swiss German/Romand/Italian/Romansh by canton.
    Each unit is assigned the region containing the population-weighted centre of its cells."""
    rules = [r for r in _rows("region_split.csv") if r["iso3"].upper() == iso3]
    if not rules:
        return c
    import geopandas as gpd
    reg = gpd.read_file(ROOT / "data" / "raw" / iso3.lower() / f"geoBoundaries-{iso3}-ADM1.geojson").to_crs(4326)
    # population-weighted centre of each label's cells
    W, t = cells.shape[1], cells.transform
    rows_, cols_ = cells.idx // W, cells.idx % W
    lon = t.c + (cols_ + 0.5) * t.a; lat = t.f + (rows_ + 0.5) * t.e
    p = cells.pop.astype(np.float64)
    n = int(lab.max()) + 1
    sw = np.bincount(lab, weights=p, minlength=n)
    cx = np.bincount(lab, weights=p * lon, minlength=n) / np.where(sw > 0, sw, 1)
    cy = np.bincount(lab, weights=p * lat, minlength=n) / np.where(sw > 0, sw, 1)
    labels = np.unique(c["label"].to_numpy())
    pts = gpd.GeoDataFrame({"label": labels}, geometry=gpd.points_from_xy(cx[labels], cy[labels]), crs=4326)
    j = gpd.sjoin_nearest(pts.to_crs(3857), reg[["shapeName", "geometry"]].to_crs(3857), how="left").drop_duplicates("label")
    region_of = dict(zip(j["label"], j["shapeName"]))
    moved = 0.0
    for gid in {r["group_id"] for r in rules}:
        mix_of = {}
        for r in rules:
            if r["group_id"] == gid:
                for name in r["region"].split("|"):
                    mix_of[name.strip()] = _mix(r["mix"])
        m = _mask(c, lambda g: g == gid)
        if not m.any():
            continue
        rows = c.loc[m, ["label", "count"]]
        parts = []
        for name, mix in mix_of.items():
            sel = rows[rows["label"].map(region_of) == name]
            if not len(sel):
                continue
            s = sum(mix.values())
            for g, w in mix.items():
                parts.append(pd.DataFrame({"label": sel["label"].to_numpy(), "group_id": g, "count": sel["count"].to_numpy() * w / s}))
        if not parts:
            continue
        add = pd.concat(parts, ignore_index=True)
        done = set(add["label"])
        drop = m & c["label"].isin(done).to_numpy()
        moved += float(c.loc[drop, "count"].sum())
        c = _add_rows(c[~drop].reset_index(drop=True), add, "overlay:region_split")
    if moved:
        info["overlay_region_split"] = round(moved)
    return c


def apply(iso3: str, c: pd.DataFrame, lab: np.ndarray, cells, info: dict) -> pd.DataFrame:
    iso3 = iso3.upper()
    c = region_split(iso3, c, lab, cells, info)
    c = second_generation(iso3, c, lab, cells, info)
    c = jewish(iso3, c, lab, cells, info)
    c = white_latam(iso3, c, info)
    c = european_minority(iso3, c, lab, cells, info)
    return c[c["count"] > 1e-6].reset_index(drop=True)
