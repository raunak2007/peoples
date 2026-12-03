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

City parts (city detail audit, "A-lite"): the same file also has uzemi_cis 44, the 142 městské
části / obvody of Prague (57), Brno (29), Ostrava (23), Plzeň (10), Opava (9), Pardubice (8),
Ústí nad Labem (4) and Liberec (2). Their rows replace the eight city rows (they sum exactly to
them), with the same not-stated rule per part, and the city's okres as rescale_group. Polygons:
RÚIAN layer MestskyObvodMestskaCast (ags.cuzk.gov.cz ArcGIS REST, layer 8), matched on code.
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
MOMC_FILE = RAW / "city" / "momc_ruian.geojson"


def momc() -> "gpd.GeoDataFrame":
    g = gpd.read_file(MOMC_FILE)
    g["kod"] = g.kod.astype(str)
    g["obec"] = g.obec.astype(str)
    return g


def read_table() -> tuple[pd.DataFrame, pd.Series]:
    d = pd.read_csv(RAW / "sldb2021_narodnost.csv", dtype={"uzemi_kod": str, "uzemi_cis": str, "narodnost_kod": str})
    parts = momc()
    split = set(parts.obec)
    d = d[((d.uzemi_cis == "43") & ~d.uzemi_kod.isin(split)) | ((d.uzemi_cis == "44") & d.uzemi_kod.isin(set(parts.kod)))].copy()
    d.loc[d.uzemi_cis == "44", "uzemi_kod"] = "M" + d.loc[d.uzemi_cis == "44", "uzemi_kod"]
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
    parts = momc()
    lau1 = o.set_index("unit_id").LAU1_KOD
    extra = sorted(set(o.unit_id) - set(pop.index) - set(parts.obec))
    o = o[o.unit_id.isin(pop.index)].copy()
    o["name"] = o.NAZEV
    o["admin_level"] = 3
    o["rescale_group"] = o.LAU1_KOD
    o = o.to_crs(4326)
    parts["unit_id"] = "M" + parts.kod
    parts["name"] = parts.nazev
    parts["admin_level"] = 4
    parts["rescale_group"] = parts.obec.map(lau1)
    cols = ["unit_id", "name", "admin_level", "rescale_group", "geometry"]
    units = gpd.GeoDataFrame(pd.concat([o[cols], parts.to_crs(4326)[cols]], ignore_index=True), geometry="geometry", crs=4326)
    missing = sorted(set(pop.index) - set(units.unit_id))
    if missing:
        raise ValueError(f"units without boundary: {missing}")
    units["source_pop"] = units.unit_id.map(pop)
    units = units[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]]
    return AdapterResult(counts=counts, units=units, meta={
        "sources": ["ČSÚ SLDB 2021 open data sldb2021_narodnost.csv"],
        "unit_level": "municipality (obec, 6,246) + city part (městská část / obvod, 142, in 8 cities)",
        "boundaries": "ČÚZK RÚIAN OBCE_P (current) and MOMC (ArcGIS layer 8), matched on code", "source_total": int(pop.sum()),
        "boundary_only_units": extra, "units_scaled_down": t.attrs["units_scaled_down"],
        "not_stated": "population minus nationality answers (dual answers reduce it)"})
