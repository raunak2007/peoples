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

import pandas as pd

from .paths import ROOT
from .taxonomy import load_groups, macro_groups

NON_ANSWERS = {"unk.no_response", "unk.refused", "unk.not_asked", "unk.not_enumerated", "unk.unspecified",
               "unk.unclassifiable_response", "unk.other_unspecified", "unk.national_identity_only",
               "unk.religious_answer", "unk.other"}
CONTINENT = {"unk.african_unspecified": {"african"},
             "unk.asian_unspecified": {"south_asian", "east_asian", "southeast_asian", "central_asian"},
             "unk.black_unspecified": {"african"}}
FOREIGN = "unk.foreign_unspecified"


@lru_cache(maxsize=1)
def national_origin() -> dict[str, str]:
    """leaf id -> origin ISO3 for national-origin leaves (taxonomy/national_origin.csv)."""
    with (ROOT / "taxonomy" / "national_origin.csv").open() as f:
        return {r["group_id"]: r["origin_iso3"] for r in csv.DictReader(f)}


@lru_cache(maxsize=1)
def _macro() -> dict[str, str]:
    raw, _ = load_groups()
    return macro_groups(raw)[1]


def _spread(rows: pd.DataFrame, shares: pd.DataFrame, fallback: pd.Series | None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Spread `rows` (label, count) over per-label `shares` (label, group_id, w; w sums to 1 per label).

    Labels without shares use `fallback` (group_id -> w). Returns (new rows, rows left unresolved).
    """
    tot = rows.groupby("label", as_index=False)["count"].sum()
    have = tot[tot.label.isin(shares.label)]
    out = have.merge(shares, on="label")
    out["count"] = out["count"] * out["w"]
    rest = tot[~tot.label.isin(shares.label)]
    if fallback is not None and len(fallback) and len(rest):
        fb = pd.DataFrame({"group_id": fallback.index, "w": fallback.to_numpy()})
        extra = rest.assign(_k=1).merge(fb.assign(_k=1), on="_k").drop(columns="_k")
        extra["count"] = extra["count"] * extra["w"]
        out = pd.concat([out, extra], ignore_index=True)
        rest = rest.iloc[0:0]
    return out[["label", "group_id", "count"]], rest


def _shares(c: pd.DataFrame, keep) -> tuple[pd.DataFrame, pd.Series]:
    s = c[c.group_id.map(keep)]
    if not len(s):
        return pd.DataFrame(columns=["label", "group_id", "w"]), pd.Series(dtype=float)
    per = s.groupby(["label", "group_id"], as_index=False)["count"].sum()
    per["w"] = per["count"] / per.groupby("label")["count"].transform("sum")
    nat = s.groupby("group_id")["count"].sum()
    return per[["label", "group_id", "w"]], nat / nat.sum()


def resolve(iso3: str, c: pd.DataFrame, leaves: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    from .migrants import migrant_groups
    from .origin import origin_mix
    info: dict[str, float] = {}
    iso3 = iso3.upper()
    macro = _macro()
    meta_cols = ["basis", "confidence", "source_id", "year"]
    new_parts = []

    def take(mask) -> pd.DataFrame:
        nonlocal c
        rows = c[mask]
        c = c[~mask]
        return rows

    # 1. national-origin answers abroad
    nat = national_origin()
    for leaf, origin in nat.items():
        if origin == iso3 or leaf not in set(c.group_id):
            continue
        mix = origin_mix(origin, destination=iso3)
        if not mix:
            continue
        rows = take(c.group_id == leaf)
        info[f"origin:{leaf}"] = float(rows["count"].sum())
        mix_s = pd.Series(mix)
        mix_s = mix_s[[g in leaves.index and leaves.at[g, "leaf"] for g in mix_s.index]]
        add, _ = _spread(rows[["label", "count"]], pd.DataFrame(columns=["label", "group_id", "w"]), mix_s / mix_s.sum())
        new_parts.append(add)

    # 2. foreign, origin not stated
    mig_total, mig = migrant_groups(iso3)
    mig_s = pd.Series(mig, dtype=float)
    if len(mig_s):
        mig_s = mig_s[[g in leaves.index and leaves.at[g, "leaf"] for g in mig_s.index]]
        mig_s = mig_s / mig_s.sum()
    if FOREIGN in set(c.group_id) and len(mig_s):
        rows = take(c.group_id == FOREIGN)
        info["foreign"] = float(rows["count"].sum())
        add, _ = _spread(rows[["label", "count"]], pd.DataFrame(columns=["label", "group_id", "w"]), mig_s)
        new_parts.append(add)

    # 3. continent-only answers
    for leaf, macros in CONTINENT.items():
        if leaf not in set(c.group_id):
            continue
        rows = take(c.group_id == leaf)
        per, nat_s = _shares(c, lambda g, m=macros: macro.get(g) in m)
        if not len(nat_s) and len(mig_s):
            nat_s = mig_s[[macro.get(g) in macros for g in mig_s.index]]
            nat_s = nat_s / nat_s.sum() if nat_s.sum() > 0 else nat_s.iloc[0:0]
        add, rest = _spread(rows[["label", "count"]], per, nat_s if len(nat_s) else None)
        info[f"continent:{leaf}"] = float(rows["count"].sum() - rest["count"].sum())
        new_parts.append(add)
        if len(rest):
            new_parts.append(rest.assign(group_id=leaf)[["label", "group_id", "count"]])

    # 4. non-answers
    na = c.group_id.isin(NON_ANSWERS)
    if na.any():
        rows = take(na)
        per, nat_s = _shares(c, lambda g: not g.startswith("unk."))
        add, rest = _spread(rows[["label", "count"]], per, nat_s if len(nat_s) else None)
        info["non_answers"] = float(rows["count"].sum() - rest["count"].sum())
        new_parts.append(add)
        if len(rest):
            new_parts.append(rows[rows.label.isin(rest.label)][["label", "group_id", "count"]])

    if new_parts:
        add = pd.concat(new_parts, ignore_index=True)
        add = add[add["count"] > 0]
        add["unit_id"] = add["label"].astype(str)
        add["basis"] = "modelled"; add["confidence"] = "low"; add["source_id"] = "resolve"; add["year"] = None
        c = pd.concat([c, add[c.columns]], ignore_index=True)
        c = c.groupby(["label", "group_id"], as_index=False).agg(
            unit_id=("unit_id", "first"), count=("count", "sum"),
            **{k: (k, "first") for k in meta_cols})
    info = {k: round(v) for k, v in info.items() if v}
    return c, info
