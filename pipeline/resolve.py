"""Resolve vague answers before dots are placed (owner request after the second audit; D-033).

Runs on the rescaled counts (one row per unit label and leaf), inside each source unit:

1. National-origin answers outside their country ("Indian, unspecified" in the US or UK,
   "Nigerian, ethnic group not stated" in Ireland …) take the origin country's ethnic mix from
   this project's own build of that country (`pipeline.origin`, with cited diaspora overrides).
2. "Foreign, origin not stated" takes the UN DESA 2024 migrant composition of the country.
3. Continent-only answers ("African, origin not stated", "Asian, origin not stated",
   "Black, origin not stated") take the unit's stated composition within that continent's
   top-level groups; failing that, the country's; failing that, the migrants'.
4. Non-answers ("not stated", "refused", "other, not specified", national-identity-only or
   religious answers) take the unit's stated composition; failing that, the country's.

Every move is recorded in the build stats. Basis and confidence of resolved rows: `modelled`, `low`.
"""
from __future__ import annotations

import csv
from functools import lru_cache

import numpy as np
import pandas as pd

from .paths import ROOT
from .taxonomy import load_groups, macro_groups

NON_ANSWERS = {"unk.no_response", "unk.refused", "unk.not_asked", "unk.not_enumerated", "unk.unspecified",
               "unk.unclassifiable_response", "unk.other_unspecified", "unk.national_identity_only",
               "unk.religious_answer", "unk.other"}
# "Black, origin not stated" in the Americas (US: 15M with no write-in) -> the unit's
# African-descended groups of the Americas (afd.*), else the country's, else African American.
AMERICAS_BLACK = "afd.unspecified"
CONTINENT = {"unk.african_unspecified": {"african"},
             "unk.asian_unspecified": {"south_asian", "east_asian", "southeast_asian", "central_asian"},
             "unk.black_unspecified": {"african"}}
FOREIGN = "unk.foreign_unspecified"
# Small territories whose vague continent answers find no group of that continent at home, in the
# country or among UN DESA migrants: use the sovereign country's built composition.
SOVEREIGN = {"JEY": "GBR", "GGY": "GBR", "IMN": "GBR", "GIB": "GBR", "FLK": "GBR", "BMU": "GBR",
             "ALA": "FIN", "FRO": "DNK", "GRL": "DNK", "SJM": "NOR"}


def _sovereign_mix(iso3: str, keep) -> pd.Series:
    import json
    f = ROOT / "data" / "stats" / f"{iso3}.json"
    if not f.exists():
        return pd.Series(dtype=float)
    p = pd.Series(json.loads(f.read_text()).get("people", {}), dtype=float)
    p = p[[bool(keep(g)) for g in p.index]]
    return p / p.sum() if p.sum() > 0 else p.iloc[0:0]
# UK "Mixed White and Asian" (no East/South split in the census; D-046): split in each area by its
# Asian groups weighted by how often each partners with White people (ONS 2021 couples table
# CT21_0297: White-Asian couples per person, Chinese 0.103, Other Asian 0.098, Indian 0.037,
# Pakistani 0.013, Bangladeshi 0.010), calibrated to the England and Wales split in
# taxonomy/proposed/multiracial_research.md.
WHITE_ASIAN = "mix.white_asian_gbr"
WA_RATE = {"east_asian": 0.103, "south_asian": 0.0234, "southeast_asian": 0.0977, "iranian_caucasian": 0.0977,
           "central_asian": 0.0977}
WA_LEAF = {"east_asian": "mix.white_east_asian", "south_asian": "mix.white_south_asian",
           "southeast_asian": "mix.white_southeast_asian", "iranian_caucasian": "mix.white_mena", "central_asian": "mix.white_mena"}
WA_NATIONAL = {"mix.white_south_asian": 0.375, "mix.white_east_asian": 0.299, "mix.white_southeast_asian": 0.249, "mix.white_mena": 0.077}
ARAB_VAGUE = "mena.arab_unspecified"
ARAB_CLUSTERS = ("mena.arab_mashriq", "mena.arab_peninsula", "mena.arab_maghreb", "mena.nile_valley")
GENERIC_EUROPEAN = {"nwe.english": 0.5, "nwe.irish": 0.15, "nwe.scottish": 0.15, "nwe.german_people": 0.2}


@lru_cache(maxsize=1)
def settler_rules() -> dict[str, dict]:
    """Settler national identities -> ancestry (taxonomy/settler_identity.csv; owner audit 4)."""
    out = {}
    with (ROOT / "taxonomy" / "settler_identity.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            mix = {}
            for part in (r["mix"] or "").split("|"):
                if ":" in part:
                    g, w = part.split(":")
                    mix[g] = float(w)
            out[r["group_id"]] = {"method": r["method"], "mix": mix, "target": r["mix"] if r["method"] in ("latam_split", "split_keep") else None}
    return out


@lru_cache(maxsize=1)
def _arab_leaves() -> frozenset:
    raw, _ = load_groups()
    kids: dict[str, list[str]] = {}
    for n in raw:
        if n["parent"]:
            kids.setdefault(n["parent"], []).append(n["id"])
    def leaves(x):
        return [x] if x not in kids else [l for k in kids[x] for l in leaves(k)]
    return frozenset(l for cl in ARAB_CLUSTERS for l in leaves(cl)) - {ARAB_VAGUE}


@lru_cache(maxsize=1)
def _latam_selfid() -> dict[str, tuple[float, float]]:
    p = ROOT / "taxonomy" / "overlays" / "latam_selfid.csv"
    out = {}
    if p.exists():
        with p.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                try:
                    out[r["iso3"].upper()] = (float(r["white_share"]), float(r["mestizo_share"] or 0))
                except ValueError:
                    pass
    return out


@lru_cache(maxsize=1)
def national_origin() -> dict[str, str]:
    """leaf id -> origin ISO3 for national-origin leaves (taxonomy/national_origin.csv)."""
    with (ROOT / "taxonomy" / "national_origin.csv").open() as f:
        return {r["group_id"]: r["origin_iso3"] for r in csv.DictReader(f)}


@lru_cache(maxsize=1)
@lru_cache(maxsize=1)
def _romani() -> frozenset:
    raw, _ = load_groups()
    kids: dict = {}
    for n in raw:
        kids.setdefault(n["parent"], []).append(n["id"])
    out, todo = set(), ["eeu.romani"]
    while todo:
        x = todo.pop()
        out.add(x)
        todo += kids.get(x, [])
    return frozenset(out)


def _macro() -> dict[str, str]:
    raw, _ = load_groups()
    return macro_groups(raw)[1]


def _mem(tag: str) -> None:
    import os
    if os.environ.get("WORLDDOTS_MEMDEBUG"):
        rss = int(open("/proc/self/status").read().split("VmRSS:")[1].split()[0]) / 1e6
        print(f"resolve {tag}: {rss:.2f} GB", flush=True)


def _trim(s: pd.Series, cum: float = 0.995, cap: int = 40) -> pd.Series:
    """Keep the largest groups of a mix (up to `cum` of its weight, at most `cap`), renormalised.

    Spreading every unit over an origin's full mix (hundreds of leaves) multiplies the table by
    hundreds and ran out of memory for Australia's 60,000 SA1s; the dropped tail is under 0.5%.
    """
    s = s[s > 0].sort_values(ascending=False)
    if not len(s):
        return s
    k = int((s.cumsum() / s.sum()).searchsorted(cum)) + 1
    s = s.iloc[: min(k, cap)]
    return s / s.sum()


def _spread(rows: pd.DataFrame, shares: pd.DataFrame, fallback: pd.Series | None,
            tag: str = "") -> tuple[pd.DataFrame, pd.DataFrame]:
    """Spread `rows` (label, count) over per-label `shares` (label, group_id, w; w sums to 1 per label).

    Labels without shares use `fallback` (group_id -> w). Returns (new rows, rows left unresolved).

    Whole dots, not fractions: each label's count is first rounded to dots of PEOPLE_PER_DOT
    (random rounding), then every dot draws its group from the label's mix. This equals spreading
    fractions in expectation, but Australia's fractional spread made 28 million rows of a few
    people each and nearly exhausted memory. Deterministic: seeded by country and `tag`.
    """
    from .build import PEOPLE_PER_DOT, _seed
    rng = np.random.default_rng(_seed("resolve", _ISO[0], tag))
    tot = rows.groupby("label", as_index=False)["count"].sum()
    x = tot["count"].to_numpy() / PEOPLE_PER_DOT
    k = (np.floor(x) + (rng.random(len(x)) < x - np.floor(x))).astype(np.int64)
    tot = tot.assign(k=k)
    out = []
    has = tot.label.isin(shares.label)
    have, rest = tot[has & (tot.k > 0)], tot[~has]
    if len(have):
        sh = shares[shares.label.isin(have.label)].sort_values(["label", "group_id"])
        labs = sh.label.to_numpy()
        starts = np.r_[0, np.flatnonzero(labs[1:] != labs[:-1]) + 1]
        rank = np.zeros(len(sh), dtype=np.int64); rank[starts] = 1; rank = np.cumsum(rank) - 1
        w = sh.w.to_numpy(dtype=float)
        cs = np.cumsum(w)
        lens = np.diff(np.r_[starts, len(w)])
        cw = cs - np.repeat(np.r_[0.0, cs[starts[1:] - 1]], lens)    # cumulative weight within label
        key = rank + np.minimum(cw, 1.0)
        key[np.r_[starts[1:] - 1, len(w) - 1]] = rank[np.r_[starts[1:] - 1, len(w) - 1]] + 1.0  # last of each label closes at 1
        lab_rank = {l: i for i, l in enumerate(labs[starts])}
        d_lab = np.repeat(have.label.to_numpy(), have.k.to_numpy())
        d_rank = np.array([lab_rank[l] for l in have.label], dtype=np.int64)
        target = np.repeat(d_rank, have.k.to_numpy()) + rng.random(len(d_lab)) * (1 - 1e-12)
        pos = np.searchsorted(key, target, side="right")
        out.append(pd.DataFrame({"label": d_lab, "group_id": sh.group_id.to_numpy()[pos]}))
    if fallback is not None and len(fallback) and len(rest):
        fb = _trim(fallback)
        r = rest[rest.k > 0]
        n = int(r.k.sum())
        out.append(pd.DataFrame({"label": np.repeat(r.label.to_numpy(), r.k.to_numpy()),
                                 "group_id": rng.choice(fb.index.to_numpy(), size=n, p=fb.to_numpy())}))
        rest = rest.iloc[0:0]
    if out:
        d = pd.concat(out, ignore_index=True)
        d = d.groupby(["label", "group_id"], as_index=False).size().rename(columns={"size": "count"})
        d["count"] = d["count"].astype(float) * PEOPLE_PER_DOT
    else:
        d = pd.DataFrame(columns=["label", "group_id", "count"])
    return d[["label", "group_id", "count"]], rest[["label", "count"]]


_ISO = [""]


def _shares(c: pd.DataFrame, keep) -> tuple[pd.DataFrame, pd.Series]:
    groups = pd.Series(c.group_id.unique())
    ok = set(groups[groups.map(keep).astype(bool)])
    s = c.loc[c.group_id.isin(ok), ["label", "group_id", "count"]]
    if not len(s):
        return pd.DataFrame(columns=["label", "group_id", "w"]), pd.Series(dtype=float)
    per = s.groupby(["label", "group_id"], as_index=False, observed=True)["count"].sum()
    per["w"] = per["count"] / per.groupby("label")["count"].transform("sum")
    nat = s.groupby("group_id", observed=True)["count"].sum()
    return per[["label", "group_id", "w"]], nat / nat.sum()


def resolve(iso3: str, c: pd.DataFrame, leaves: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Large tables (Australia: 15 million unit-group rows) are split once, never copied per group."""
    from .migrants import migrant_groups
    from .origin import origin_mix
    info: dict[str, float] = {}
    iso3 = iso3.upper()
    _ISO[0] = iso3
    macro = _macro()
    new_parts = []
    # Text columns as categories: Australia's 15 million rows otherwise need ~4 GB per copy.
    TEXT = [k for k in ("unit_id", "group_id", "basis", "confidence", "source_id") if k in c.columns]
    c = c.astype({k: "category" for k in TEXT})
    present = set(c.group_id.unique())
    is_leaf = lambda g: g in leaves.index and bool(leaves.at[g, "leaf"])

    nat = {leaf: o for leaf, o in national_origin().items() if o != iso3 and leaf in present}
    mixes = {}
    for leaf, origin in nat.items():
        mix = origin_mix(origin, destination=iso3)
        if mix:
            mix_s = pd.Series(mix)
            mix_s = mix_s[[is_leaf(g) for g in mix_s.index]]
            if mix_s.sum() > 0:
                mixes[leaf] = mix_s / mix_s.sum()
    mig_total, mig = migrant_groups(iso3)
    mig_s = pd.Series(mig, dtype=float)
    if len(mig_s):
        mig_s = mig_s[[is_leaf(g) for g in mig_s.index]]
        mig_s = mig_s / mig_s.sum()
    cont = {k: v for k, v in CONTINENT.items() if k in present}
    settlers = {k: v for k, v in settler_rules().items() if k in present}
    arab = ARAB_VAGUE in present
    am_black = AMERICAS_BLACK in present
    wa = WHITE_ASIAN in present
    moving = ({WHITE_ASIAN} if wa else set()) | ({AMERICAS_BLACK} if am_black else set()) | (set(mixes) | set(cont) | (present & NON_ANSWERS) | ({FOREIGN} if FOREIGN in present and len(mig_s) else set())
              | set(settlers) | ({ARAB_VAGUE} if arab else set()))
    if not moving:
        return c, {}
    m = c.group_id.isin(moving).to_numpy()
    moved = c.loc[m, ["label", "group_id", "count"]]
    c = c.loc[~m]
    _mem("split")
    by_group = dict(tuple(moved.groupby("group_id", observed=True)))
    empty = pd.DataFrame(columns=["label", "group_id", "w"])

    # 1. national-origin answers abroad
    for leaf, mix_s in mixes.items():
        rows = by_group[leaf]
        info[f"origin:{leaf}"] = float(rows["count"].sum())
        add, _ = _spread(rows[["label", "count"]], empty, mix_s, leaf)
        new_parts.append(add.groupby(["label", "group_id"], as_index=False)["count"].sum())

    _mem("origin")
    # 2. foreign, origin not stated
    if FOREIGN in by_group and len(mig_s):
        rows = by_group[FOREIGN]
        info["foreign"] = float(rows["count"].sum())
        add, _ = _spread(rows[["label", "count"]], empty, mig_s, "foreign")
        new_parts.append(add)

    _mem("foreign")
    # 3. continent-only answers
    for leaf, macros in cont.items():
        rows = by_group[leaf]
        # "African, origin not stated" means Africa, not the Americas' African-descended groups
        # (afd.*: African American, Afro-Caribbean, Afro-Brazilian …) that share its top-level
        # group (audit 3, S5). "Black, origin not stated" can be either, so it keeps them.
        afr_only = leaf == "unk.african_unspecified"
        # Romani, Dom and Lom are South Asian by origin (owner) but are not what "Asian, not stated" means.
        keep = lambda g, ms=macros, a=afr_only: (macro.get(str(g)) in ms and not (a and str(g).startswith("afd."))
                                               and str(g) not in _romani())
        # Weights include the national-origin answers already resolved in step 1 (Nigerian,
        # Ghanaian …), which are no longer in `c` (audit 5: UK Somali inflation).
        base = c[["label", "group_id", "count"]]
        if new_parts:
            base = pd.concat([base.astype({"group_id": str}), *[x.astype({"group_id": str}) for x in new_parts]], ignore_index=True)
        per, nat_s = _shares(base, keep)
        if not len(nat_s) and len(mig_s):
            nat_s = mig_s[[keep(g) for g in mig_s.index]]
            nat_s = nat_s / nat_s.sum() if nat_s.sum() > 0 else nat_s.iloc[0:0]
        if not len(nat_s) and iso3 in SOVEREIGN:      # e.g. Jersey's "African": the UK's African groups
            nat_s = _sovereign_mix(SOVEREIGN[iso3], keep)
        add, rest = _spread(rows[["label", "count"]], per, nat_s if len(nat_s) else None, leaf)
        info[f"continent:{leaf}"] = float(rows["count"].sum() - rest["count"].sum())
        new_parts.append(add)
        if len(rest):
            new_parts.append(rest.assign(group_id=leaf)[["label", "group_id", "count"]])

    _mem("continent")
    # 3b. settler national identities ("American", "Canadian", "White, no origin reported" …) -> ancestry
    settler_ids = set(settler_rules())
    for leaf, rule in settlers.items():
        rows = by_group[leaf]
        m = rule["method"]
        if m == "fixed":
            add, rest = _spread(rows[["label", "count"]], empty, pd.Series(rule["mix"]), leaf)
        elif m == "unit_european":
            per, nat_s = _shares(c, lambda g: macro.get(g) == "european" and g not in settler_ids)
            add, rest = _spread(rows[["label", "count"]], per, nat_s if len(nat_s) else pd.Series(GENERIC_EUROPEAN), leaf)
        elif m == "split_keep" and iso3 in _latam_selfid():
            # white share stays in this (White <nationality>) group, the rest goes to the mestizo group
            w, mz = _latam_selfid()[iso3]
            fw = w / (w + mz) if w + mz > 0 else 1.0
            add = pd.concat([rows[["label", "count"]].assign(group_id=leaf, count=rows["count"] * fw),
                             rows[["label", "count"]].assign(group_id=rule["target"], count=rows["count"] * (1 - fw))], ignore_index=True)[["label", "group_id", "count"]]
            rest = rows.iloc[0:0][["label", "count"]]
        else:
            add, rest = rows[["label", "count"]].assign(group_id=leaf)[["label", "group_id", "count"]], rows.iloc[0:0][["label", "count"]]
        info[f"settler:{leaf}"] = float(rows["count"].sum() - rest["count"].sum())
        new_parts.append(add)

    # 3e. UK "Mixed White and Asian" -> White and East / South / Southeast Asian, White and Middle Eastern
    if wa:
        rows = by_group[WHITE_ASIAN]
        base = c[["label", "group_id", "count"]]
        if new_parts:          # include the national-origin answers resolved above (Indian, Pakistani …)
            base = pd.concat([base.astype({"group_id": str}), *[x.astype({"group_id": str}) for x in new_parts]], ignore_index=True)
        mac = base.group_id.astype(str).map(macro)
        leaf_of = mac.map(WA_LEAF)
        ok = leaf_of.notna().to_numpy()
        pool = pd.DataFrame({"label": base.label.to_numpy()[ok], "group_id": leaf_of.to_numpy()[ok],
                             "n": base["count"].to_numpy(dtype=float)[ok] * mac.map(WA_RATE).to_numpy(dtype=float)[ok]})
        pool = pool.groupby(["label", "group_id"], as_index=False).n.sum()
        need = rows.groupby("label")["count"].sum()
        target = pd.Series(WA_NATIONAL)
        k = pd.Series(1.0, index=target.index)
        for _ in range(20):    # calibrate the rates so the national split matches the cited one
            wt = pool.assign(w=pool.n * pool.group_id.map(k).to_numpy())
            wt["w"] = wt.w / wt.groupby("label").w.transform("sum")
            got = (wt.w * wt.label.map(need).fillna(0.0).to_numpy()).groupby(wt.group_id).sum()
            got = got.reindex(target.index, fill_value=0.0)
            if got.sum() <= 0:
                break
            k = k * (target / (got / got.sum())).clip(0.2, 5.0)
        wt = wt[wt.w > 0][["label", "group_id", "w"]]
        add, rest = _spread(rows[["label", "count"]], wt, pd.Series(WA_NATIONAL), "white_asian")
        info["white_asian"] = float(rows["count"].sum() - rest["count"].sum())
        new_parts.append(add)

    # 3d. "Black, origin not stated (Americas)"
    if am_black:
        rows = by_group[AMERICAS_BLACK]
        per, nat_s = _shares(c, lambda g: str(g).startswith("afd.") and str(g) != AMERICAS_BLACK)
        add, rest = _spread(rows[["label", "count"]], per, nat_s if len(nat_s) else pd.Series({"afd.african_american": 1.0}), "am_black")
        info["americas_black"] = float(rows["count"].sum() - rest["count"].sum())
        new_parts.append(add)

    # 3c. "Arab, origin not stated": the country's Arab immigrants by origin (UN DESA 2024);
    # failing that, the unit's or the country's stated Arab groups.
    if arab:
        rows = by_group[ARAB_VAGUE]
        al = _arab_leaves()
        mix_a = mig_s[[g in al for g in mig_s.index]] if len(mig_s) else pd.Series(dtype=float)
        if len(mix_a) and mix_a.sum() > 0:
            add, rest = _spread(rows[["label", "count"]], empty, mix_a / mix_a.sum(), "arab")
        else:
            per, nat_s = _shares(c, lambda g: g in al)
            add, rest = _spread(rows[["label", "count"]], per, nat_s if len(nat_s) else None, "arab")
        info["arab_unspecified"] = float(rows["count"].sum() - rest["count"].sum())
        new_parts.append(add)
        if len(rest):
            new_parts.append(rest.assign(group_id=ARAB_VAGUE)[["label", "group_id", "count"]])

    # 4. non-answers
    na = [g for g in by_group if g in NON_ANSWERS]
    if na:
        rows = pd.concat([by_group[g] for g in na], ignore_index=True)
        per, nat_s = _shares(c, lambda g: not str(g).startswith("unk."))
        add, rest = _spread(rows[["label", "count"]], per, nat_s if len(nat_s) else None, "non_answers")
        info["non_answers"] = float(rows["count"].sum() - rest["count"].sum())
        new_parts.append(add)
        if len(rest):
            new_parts.append(rows[rows.label.isin(rest.label)][["label", "group_id", "count"]])

    _mem("nonans")
    if new_parts:
        add = pd.concat(new_parts, ignore_index=True)
        add = add[add["count"] > 0].groupby(["label", "group_id"], as_index=False)["count"].sum()
        # Add onto existing (label, group) rows where there are some, else append new rows.
        c = c.reset_index(drop=True)
        gcode = {g: i for i, g in enumerate(leaves.index)}
        def key(df):
            code = df["group_id"].map(gcode).to_numpy(dtype=np.int64)
            return pd.Index(df["label"].to_numpy(dtype=np.int64) * 1_000_000 + code)
        key_c, key_a = key(c), key(add)
        _mem("keys")
        if key_c.is_unique:
            pos = key_c.get_indexer(key_a)
            hit = pos >= 0
            cnt = c["count"].to_numpy(dtype=float).copy()
            np.add.at(cnt, pos[hit], add["count"].to_numpy()[hit])
            c["count"] = cnt
            add = add[~hit]
        add = add.assign(unit_id=add["label"].astype(str), basis="modelled", confidence="low", source_id="resolve", year=None)
        for k in TEXT:          # same categories on both sides so concat keeps them categorical
            vals = pd.Index(pd.unique(add[k].astype(str)))
            c[k] = c[k].cat.add_categories(vals.difference(c[k].cat.categories))
            add[k] = pd.Categorical(add[k].astype(str), categories=c[k].cat.categories)
        c = pd.concat([c, add[c.columns]], ignore_index=True)
    info = {k: round(v) for k, v in info.items() if v}
    return c, info
