"""Czechia: Census 2021 (SLDB 2021, ČSÚ), open dataset sldb2021_narodnost.csv: usual residents
by nationality ("<nationality> celkem") for every municipality (obec, 6,254 units).

Nationality was voluntary and up to two could be given. The open dataset publishes, per
nationality, everyone who gave it alone or with another ("celkem"), and the total population;
it does not publish non-response or the number of dual answers. Per municipality:
  not stated = population - sum of nationality answers   (if >= 0)
so every resident appears once: a person with two nationalities contributes one answer to each
and one fewer person is counted as not stated (dual answers are ~2-4% nationally). Where the
answers exceed the population (rare, small municipalities), they are scaled to the population and
not stated is 0 (brief section 5, total-response counts).

Boundaries: ČÚZK RÚIAN state extract (OBCE_P), matched exactly on the municipality code.
Municipalities average ~13 km², so they are used directly with the district (okres, LAU1) as
rescale_group (D-014).
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "cze"
ISO3 = "CZE"
SOURCE_ID = "CZE"
YEAR = 2021
NOT_STATED = "neuvedeno (population minus answers)"


def read_table() -> tuple[pd.DataFrame, pd.Series]:
    d = pd.read_csv(RAW / "sldb2021_narodnost.csv", dtype={"uzemi_kod": str, "uzemi_cis": str, "narodnost_kod": str})
    d = d[d.uzemi_cis == "43"]
    pop = d[d.narodnost_kod.isna()].set_index("uzemi_kod")["hodnota"]
    a = d[d.narodnost_kod.notna()][["uzemi_kod", "narodnost_txt", "hodnota"]]
    a = a[a.hodnota > 0].rename(columns={"uzemi_kod": "unit_id", "narodnost_txt": "source_code", "hodnota": "n"})
    s = a.groupby("unit_id").n.sum().reindex(pop.index, fill_value=0)
    over = s > pop
    f = np.where(over, pop / s.where(s > 0, 1), 1.0)
    a["n"] = a.n * a.unit_id.map(pd.Series(f, index=pop.index))
    ns = (pop - s).clip(lower=0)
    rest = pd.DataFrame({"unit_id": ns.index, "source_code": NOT_STATED, "n": ns.values})
    t = pd.concat([a, rest[rest.n > 0]], ignore_index=True)
    t.attrs["units_scaled_down"] = int(over.sum())
    return t, pop


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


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
    o = gpd.read_file(RAW / "cuzk" / "1" / "OBCE_P.shp")[["KOD", "NAZEV", "LAU1_KOD", "geometry"]]
    o["unit_id"] = o.KOD.astype(str)
    missing = sorted(set(pop.index) - set(o.unit_id))
    if missing:
        raise ValueError(f"municipalities without boundary: {missing}")
    extra = sorted(set(o.unit_id) - set(pop.index))
    o = o[o.unit_id.isin(pop.index)].copy()
    o["name"] = o.NAZEV
    o["admin_level"] = 3
    o["source_pop"] = o.unit_id.map(pop)
    o["rescale_group"] = o.LAU1_KOD
    units = o[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]].to_crs(4326)
    return AdapterResult(counts=counts, units=units, meta={
        "sources": ["ČSÚ SLDB 2021 open data sldb2021_narodnost.csv"], "unit_level": "municipality (obec, 6,254)",
        "boundaries": "ČÚZK RÚIAN OBCE_P (current), matched on code", "source_total": int(pop.sum()),
        "boundary_only_units": extra, "units_scaled_down": t.attrs["units_scaled_down"],
        "not_stated": "population minus nationality answers (dual answers reduce it)"})
