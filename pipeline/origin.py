"""Birthplace/citizenship proxy (brief section 5): people known only by origin country get that
country's ethnic mix, taken from the origin country's own build (data/stats/<ISO3>.json).
Selective emigration is corrected by taxonomy/diaspora_overrides.csv rows
(destination_iso3, origin_iso3, group_id, share, source_citation, note); shares for one
(destination, origin) pair replace the origin mix entirely and must sum to 1.

    origin_mix("TUR", destination="DEU") -> {"iac.turkish_people": 0.8, "iac.kurd": 0.17, ...}
"""
from __future__ import annotations

import json
from functools import lru_cache

import pandas as pd

from .paths import ROOT, STATS

MIN_SHARE = 0.002   # drop groups below 0.2% of the origin country; renormalise


@lru_cache(maxsize=None)
def _stats(iso3: str) -> dict[str, float] | None:
    f = STATS / f"{iso3.upper()}.json"
    if not f.exists():
        return None
    return json.loads(f.read_text())["people"]


@lru_cache(maxsize=1)
def _overrides() -> pd.DataFrame:
    p = ROOT / "taxonomy" / "diaspora_overrides.csv"
    d = pd.read_csv(p, dtype=str, keep_default_na=False)
    if len(d):
        d["share"] = d["share"].astype(float)
    return d


@lru_cache(maxsize=1)
def _leaves() -> frozenset:
    from .build import leaf_table
    lt = leaf_table()
    return frozenset(lt.index[lt["leaf"]])


def origin_mix(origin_iso3: str, destination: str | None = None, min_share: float = MIN_SHARE) -> dict[str, float] | None:
    o = origin_iso3.upper()
    ov = _overrides()
    if destination is not None and len(ov):
        rows = ov[(ov.destination_iso3 == destination.upper()) & (ov.origin_iso3 == o)]
        if len(rows):
            mix = rows.groupby("group_id")["share"].sum()
            return (mix / mix.sum()).to_dict()
    people = _stats(o)
    if not people:
        return None
    ok = _leaves()
    # Only current leaves: a country built before a taxonomy change can name a group that has
    # since become a branch, which would break every country that takes its migrant mix.
    people = {g: v for g, v in people.items() if g in ok}
    tot = sum(people.values()) or 1
    mix = {g: v / tot for g, v in people.items() if v / tot >= min_share and not g.startswith("unk.")}
    s = sum(mix.values())
    return {g: v / s for g, v in mix.items()} if s else None
