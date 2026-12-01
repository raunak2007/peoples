"""Moldova: Population and Housing Census 2024 (RPL2024, National Bureau of Statistics), annex
"Caracteristici etno-culturale", table 5.6 "Populația după etnie pe orașe (municipii) și sate
(comune)": usual residents by ethnicity for every raion/municipality and settlement.

Units: the 35 first-level units that were enumerated (municipalities Chișinău and Bălți, 32
raions, ATU Găgăuzia; mean ~70,000 people, ~35 km across), used directly. Settlement rows exist
but no open settlement polygons with CUATM codes were found. Boundaries: geoBoundaries MDA ADM1
(UNHCR/OCHA 2020), matched by name.

Not enumerated: the left bank of the Dniester (Transnistria) and Bender, and a few villages
controlled by the Transnistrian authorities (table footnote 1). Their polygons are kept without
counts, so the pipeline gives them the enumerated national mix (basis modelled, low confidence):
see NOTES.md. Moldovans and Romanians are kept apart as self-identified (brief section 5).
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import geopandas as gpd
import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "mda"
XLSX = RAW / "Anexa_Caracteristici_Etnoculturale_RPL2024.xlsx"
ISO3 = "MDA"
SOURCE_ID = "MDA"
YEAR = 2024
CATS = ["Moldoveni", "Români", "Ucraineni", "Ruși", "Găgăuzi", "Bulgari", "Romi/Țigani", "Alte etnii", "Nu au declarat etnia"]
NOT_ENUMERATED = ["Transnistria", "Bender"]


def norm(s: str) -> str:
    s = re.sub(r"^(Raionul|Mun\.|UTA)\s+", "", str(s).strip())
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return {"gagauzia": "gagauzia"}.get(s, re.sub(r"[^a-z]", "", s))


def read_table() -> tuple[pd.DataFrame, pd.Series]:
    ws = openpyxl.load_workbook(XLSX, read_only=True)[" 5.6"]
    out, pop, names = [], {}, {}
    total = None
    for r in list(ws.iter_rows(values_only=True))[9:]:
        name = str(r[2] or "").strip()
        if name == "Total":
            total = int(r[3])
        if not re.match(r"^(Raionul |Mun\. |UTA )", name):
            continue
        vals = [0 if v in (None, "-") else int(v) for v in r[4:13]]
        if sum(vals) != int(r[3]):
            raise ValueError(f"{name}: groups {sum(vals)} vs total {r[3]}")
        uid = norm(name)
        names[uid] = name
        pop[uid] = int(r[3])
        out += [(uid, c, v) for c, v in zip(CATS, vals) if v > 0]
    pop = pd.Series(pop)
    if len(pop) != 35 or pop.sum() != total:
        raise ValueError(f"{len(pop)} units summing to {pop.sum()} vs {total}")
    t = pd.DataFrame(out, columns=["unit_id", "source_code", "n"])
    t.attrs["names"] = names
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
    g = gpd.read_file(RAW / "geoBoundaries-MDA-ADM1.geojson")
    g["unit_id"] = g.shapeName.map(norm)
    g["geometry"] = g.geometry.make_valid()
    miss = sorted(set(pop.index) - set(g.unit_id))
    extra = sorted(set(g.unit_id) - set(pop.index))
    if miss or sorted(extra) != sorted(norm(n) for n in NOT_ENUMERATED):
        raise ValueError(f"census units without boundary {miss}; boundary-only {extra}")
    g["name"] = [t.attrs["names"].get(u, n + " (not enumerated)") for u, n in zip(g.unit_id, g.shapeName)]
    g["admin_level"] = 1
    g["source_pop"] = g.unit_id.map(pop).fillna(0)
    units = g[["unit_id", "name", "admin_level", "source_pop", "geometry"]].to_crs(4326)
    return AdapterResult(counts=counts, units=units, meta={
        "sources": ["NBS Moldova RPL2024, Caracteristici etno-culturale, table 5.6"],
        "unit_level": "raion / municipality / ATU (35 enumerated)", "boundaries": "geoBoundaries MDA ADM1 (UNHCR/OCHA 2020)",
        "source_total": int(pop.sum()),
        "not_enumerated": "Transnistria and Bender: no census counts; pipeline national-mix fallback (modelled, low)"})
