"""Poland: National Population and Housing Census 2021 (NSP 2021, GUS), final tables
"Przynależność narodowo-etniczna — dane NSP 2021 dla kraju i jednostek podziału terytorialnego"
(v2 workbook), table 4: population of powiats by national-ethnic identification.

Each person could give two identifications (first and second declaration); the table counts every
identification, so Polish + other + not established exceed the population (nationally by
974,852, mostly Polish+Silesian and Polish+Kashubian). Rows list only identities with at least
10 people in the powiat; "Inna niż polska" (non-Polish, persons) minus the listed identities is
kept as unk.other_unspecified. Per powiat all identifications are scaled so they sum to the
population (brief section 5: only total-response counts published), i.e. dual identities are
split.

Units: 380 powiats (mean ~100,000 people, ~30 km across) used directly. Boundaries:
geoBoundaries POL ADM2 (OSM 2017; names only), assigned to voivodeships by representative point
in geoBoundaries ADM1 and matched on (voivodeship, name). Gmina tables exist (table 5) but the
open gmina polygons carry no TERYT codes and repeat names for urban and rural gminas.
"""
from __future__ import annotations

import re
from pathlib import Path

import geopandas as gpd
import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "pol"
XLSX = RAW / "przynaleznosc_narodowo-etniczna_nsp2021_jpt_v2.xlsx"
ISO3 = "POL"
SOURCE_ID = "POL"
YEAR = 2021
VOIV = {"02": "PL-DS", "04": "PL-KP", "06": "PL-LU", "08": "PL-LB", "10": "PL-LD", "12": "PL-MA", "14": "PL-MZ",
        "16": "PL-OP", "18": "PL-PK", "20": "PL-PD", "22": "PL-PM", "24": "PL-SL", "26": "PL-SK", "28": "PL-WN",
        "30": "PL-WP", "32": "PL-ZP"}
# "<voiv ISO>|<boundary name>" -> powiat code, where OSM 2017 uses English or older names
ALIASES = {"PL-DS|powiat jeleniogórski": "0206",  # renamed karkonoski in 2021
           "PL-KP|Lipno County": "0408", "PL-LD|Kutno County": "1002", "PL-MA|Krakow": "1261",
           "PL-MZ|Grodzisk Mazowiecki County": "1405", "PL-MZ|Siedlce County": "1426", "PL-MZ|Żyrardów County": "1438",
           "PL-SL|Bielsko County": "2402", "PL-SL|Gliwice County": "2405", "PL-SL|Racibórz County": "2411",
           "PL-SL|Tarnowskie Góry County": "2413", "PL-SL|Wodzisław County": "2415", "PL-ZP|Colberg County": "3208"}


def read_table() -> tuple[pd.DataFrame, pd.DataFrame]:
    ws = openpyxl.load_workbook(XLSX, read_only=True)["TABL. 4"]
    recs, names = [], {}
    name = None
    for r in list(ws.iter_rows(values_only=True))[4:]:
        code, lab, v = r[3], r[4], r[5]
        if r[2]:
            name = str(r[2]).strip()
        if not code or not lab or v is None:
            continue
        code = str(code).strip()
        lab = re.sub(r"\s+w tym:$", "", str(lab).strip()).strip()
        names.setdefault(code, name)
        recs.append((code, lab, float(v)))
    d = pd.DataFrame(recs, columns=["unit_id", "label", "n"])
    tot = d[d.label == "Ogółem"].set_index("unit_id").n
    other = d[d.label == "Inna niż polska"].set_index("unit_id").n
    a = d[~d.label.isin(["Ogółem", "Inna niż polska", "w tym europejska"])].copy()
    listed = a[~a.label.isin(["Polska", "Nieustalona"])].groupby("unit_id").n.sum()
    rest = (other - listed.reindex(other.index, fill_value=0)).clip(lower=0)
    a = pd.concat([a, pd.DataFrame({"unit_id": rest.index, "label": "OTHER_UNLISTED", "n": rest.values})], ignore_index=True)
    a = a[a.n > 0]
    a["n"] = a.n * a.unit_id.map(tot / a.groupby("unit_id").n.sum())  # identifications -> persons
    a = a.rename(columns={"label": "source_code"})
    m = pd.DataFrame({"unit_id": tot.index, "pop": tot.values})
    m["name"] = m.unit_id.map(names)
    m["voiv"] = m.unit_id.str[:2].map(VOIV)
    if m["pop"].sum() != 38036118:
        raise ValueError(f"powiats sum to {m['pop'].sum()}")
    return a, m


def norm(s: str) -> str:
    s = str(s).lower().replace("powiat ", "").replace("m. ", "").strip()
    return re.sub(r"[^a-ząćęłńóśźż]", "", s)


def boundaries(m: pd.DataFrame) -> tuple[gpd.GeoDataFrame, list]:
    g = gpd.read_file(RAW / "geoBoundaries-POL-ADM2.geojson")[["shapeName", "geometry"]]
    g["geometry"] = g.geometry.make_valid()
    a = gpd.read_file(RAW / "geoBoundaries-POL-ADM1.geojson")[["shapeISO", "geometry"]]
    rp = gpd.GeoDataFrame(geometry=g.geometry.representative_point(), crs=g.crs)
    j = gpd.sjoin(rp, a, how="left", predicate="within")
    g["voiv"] = j["shapeISO"].groupby(level=0).first().reindex(g.index)
    key = {(v, norm(n)): c for c, n, v in zip(m.unit_id, m.name, m.voiv)}
    g["unit_id"] = [ALIASES.get(f"{v}|{n}", key.get((v, norm(n)))) for v, n in zip(g.voiv, g.shapeName)]
    unmatched = sorted(f"{v}|{n}" for v, n, u in zip(g.voiv, g.shapeName, g.unit_id) if pd.isna(u))
    g = g[g.unit_id.notna()]
    return g.dissolve(by="unit_id", as_index=False)[["unit_id", "geometry"]], unmatched


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def run():
    from pipeline.build import AdapterResult
    t, mu = read_table()
    m = t.merge(crosswalk(), on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk lacks {sorted(m[m.group_id.isna()].source_code.unique())}")
    m["count"] = m.n * m.share
    counts = m[["unit_id", "group_id", "count", "basis", "confidence"]].copy()
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    u, unmatched = boundaries(mu)
    missing = sorted(set(mu.unit_id) - set(u.unit_id))
    if missing or unmatched:
        raise ValueError(f"powiats without boundary {[(c, mu.set_index('unit_id').name[c]) for c in missing]}; unmatched {unmatched}")
    u = u.merge(mu, on="unit_id")
    u["admin_level"] = 2
    u["source_pop"] = u["pop"]
    units = gpd.GeoDataFrame(u[["unit_id", "name", "admin_level", "source_pop", "geometry"]], crs=4326)
    return AdapterResult(counts=counts, units=units, meta={
        "sources": ["GUS NSP 2021, national-ethnic identification, table 4 (powiats)"], "unit_level": "powiat (380)",
        "boundaries": "geoBoundaries POL ADM2 (OSM 2017), matched by voivodeship and name",
        "source_total": int(mu["pop"].sum()), "dual_identities": "identifications scaled to persons per powiat"})
