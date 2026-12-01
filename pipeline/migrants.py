"""International migrant stock (UN DESA 2024 revision, origin x destination), used to add immigrant
groups to modelled countries and to resolve "foreign, origin not stated" answers (D-034).

Source: UN DESA Population Division, International Migrant Stock 2024, republished as a table by
Our World in Data (catalog.ourworldindata.org/garden/un/2025-03-12/migrant_stock), because un.org
is not reachable from the build machine.
"""
from __future__ import annotations

from collections import defaultdict
from functools import lru_cache

import geopandas as gpd
import pyarrow.feather as feather

from .origin import origin_mix
from .paths import RAW

MANUAL = {"Bonaire Sint Eustatius and Saba": "BES", "Cote d'Ivoire": "CIV", "Curacao": "CUW",
          "Democratic Republic of Congo": "COD", "French Guiana": "GUF", "Guadeloupe": "GLP", "Martinique": "MTQ",
          "Mayotte": "MYT", "Micronesia (country)": "FSM", "Reunion": "REU", "Tokelau": "TKL"}


@lru_cache(maxsize=1)
def _name_to_iso() -> dict[str, str]:
    ne = gpd.read_file(RAW / "ne" / "ne_10m_admin_0_countries" / "ne_10m_admin_0_countries.shp")
    iso = ne["ISO_A3"].where(ne["ISO_A3"] != "-99", ne["ADM0_A3"])
    m: dict[str, str] = {}
    for col in ["NAME", "NAME_LONG", "ADMIN", "FORMAL_EN", "NAME_EN", "NAME_SORT", "BRK_NAME", "GEOUNIT", "SOVEREIGNT"]:
        for n, i in zip(ne[col], iso):
            if isinstance(n, str):
                m.setdefault(n, i)
    m.update(MANUAL)
    return {k: v.replace("SDS", "SSD").replace("KOS", "XKX") for k, v in m.items()}


@lru_cache(maxsize=1)
def stock() -> dict[str, dict[str, float]]:
    """destination ISO3 -> {origin ISO3: migrants (2024)}; regional aggregates dropped."""
    t = feather.read_table(RAW / "migrant_stock" / "migrant_stock_dest_origin.feather").to_pandas()
    t = t[t.year == 2024]
    n2i = _name_to_iso()
    out: dict[str, dict[str, float]] = defaultdict(dict)
    for d, o, v in zip(t.country_destination, t.country_origin, t.migrants_all_sexes):
        if d in n2i and o in n2i and v and n2i[d] != n2i[o]:
            out[n2i[d]][n2i[o]] = float(v)
    return dict(out)


def migrant_groups(dest: str) -> tuple[float, dict[str, float]]:
    """(total migrants with a known origin mix, {leaf: people}) for a destination country."""
    total, comp = 0.0, defaultdict(float)
    for o, v in stock().get(dest.upper(), {}).items():
        mix = origin_mix(o, destination=dest)
        if not mix:
            continue
        total += v
        for g, s in mix.items():
            comp[g] += v * s
    return total, dict(comp)
