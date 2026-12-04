"""Slovenia: national targets placed by municipality with SURS foreign-born counts (city detail,
Dec 2026). Before: national targets only (Tier 4 homeland model).

Slovenia has not counted ethnicity since 2002. The national totals stay those of
`national_targets.csv` (census 2002 ethnicity for Slovenian citizens + 2025 foreign citizens by
country). What is new is where they live: SiStat 05E4030S (register-based census 2021) counts
residents whose first residence was abroad (foreign-born immigrants) in each of the 212
municipalities by origin: former Yugoslavia, EU, other Europe, other countries.

Method: IPF of municipality x group. Rows: municipal population (GISCO LAU 2024, from SURS
1 Jan 2024). Columns: the national targets. Seed (where each group can live):
- Serbs, Bosniaks, Croats, Albanians, Macedonians, Muslims, Montenegrins, Yugoslavs: immigrants
  from former Yugoslavia (Jesenice, Velenje, Ljubljana's Fužine ...);
- Bulgarians, Romanians, Slovaks, Germans: EU-born; Ukrainians, Russians, Turks, English: other
  European; Han: other countries;
- Slovenes, Roma, no answer, other: municipal population minus the foreign-born;
- Hungarians: the native-born of the five bilingual Prekmurje municipalities (Lendava, Dobrovnik,
  Hodoš, Moravske Toplice, Šalovci; 2% elsewhere); Italians: the native-born of the four bilingual
  coastal municipalities (Koper, Izola, Piran, Ankaran) plus the EU-born everywhere.
Units: the 212 municipalities. Dots inside a municipality follow the WorldPop grid.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "svn" / "fine"
TABLE = RAW / "sistat_05E4030S_foreignborn_municipalities.csv"
LAU = ROOT / "data" / "raw" / "nor" / "LAU_RG_01M_2024_4326.gpkg"
ISO3 = "SVN"
SOURCE_ID = "SVN"
YEAR = 2021
EXYU = {"eeu.serb", "eeu.bosniak", "eeu.croat", "seu.albanian_people", "eeu.macedonian", "eeu.muslim_nationality",
        "eeu.montenegrin", "eeu.yugoslav"}
EU = {"eeu.bulgarian", "eeu.romanian", "eeu.slovak", "nwe.german_people"}
OEUR = {"eeu.ukrainian", "eeu.russian", "iac.turkish", "nwe.english"}
OTHER = {"eas.han.unspecified"}
HU_MUNI = {"lendava", "dobrovnik", "hodos", "moravske toplice", "salovci"}
IT_MUNI = {"koper", "izola", "piran", "ankaran"}


def norm(s: str) -> str:
    s = str(s).split("/")[0]
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]+", " ", s).strip()


def read_table() -> pd.DataFrame:
    d = pd.read_csv(TABLE, encoding="windows-1250", na_values=["-"])
    d = d.rename(columns={"MUNICIPALITIES": "name", "2021 First residence - TOTAL": "FB", "2021 Countries of former Yugoslavia": "YU",
                          "2021 EU countries": "EU", "2021 Other European countries": "OE", "2021 Other countries": "OT"})
    d = d[["name", "FB", "YU", "EU", "OE", "OT"]].fillna(0)
    nat = d[d.name == "SLOVENIA"].iloc[0]
    d = d[d.name != "SLOVENIA"].copy()
    if abs(d.FB.sum() - nat.FB) > 1:
        raise ValueError("municipalities do not sum to Slovenia")
    d["key"] = d.name.map(norm)
    return d


def ipf(seed: np.ndarray, rows: np.ndarray, cols: np.ndarray, iters: int = 500) -> np.ndarray:
    A = seed.copy()
    for _ in range(iters):
        A *= (cols / np.maximum(A.sum(axis=0), 1e-12))[None, :]
        A *= (rows / np.maximum(A.sum(axis=1), 1e-12))[:, None]
    return A


def run():
    from pipeline.build import AdapterResult
    d = read_table()
    g = gpd.read_file(LAU, where="CNTR_CODE='SI'")[["GISCO_ID", "LAU_NAME", "POP_2024", "geometry"]]
    g["geometry"] = g.geometry.make_valid()
    g["key"] = g.LAU_NAME.map(norm)
    m = g.merge(d, on="key", how="left")
    if m.FB.isna().any() or len(m) != 212:
        raise ValueError(f"unmatched municipalities: {m[m.FB.isna()].LAU_NAME.tolist()}")
    t = pd.read_csv(HERE / "national_targets.csv").groupby("group_id")["share"].sum()
    groups = list(t.index)
    pop = m.POP_2024.to_numpy(float)
    native = np.clip(pop - m.FB.to_numpy(float), 0, None)
    S = np.zeros((len(m), len(groups)))
    for j, gr in enumerate(groups):
        if gr in EXYU:
            S[:, j] = m.YU
        elif gr in EU:
            S[:, j] = m.EU
        elif gr in OEUR:
            S[:, j] = m.OE
        elif gr in OTHER:
            S[:, j] = m.OT
        elif gr == "eeu.hungarian_people":
            S[:, j] = native * np.where(m.key.isin(HU_MUNI), 1.0, 0.02)
        elif gr == "seu.italian_people":
            S[:, j] = native * m.key.isin(IT_MUNI) + m.EU
        else:                                   # Slovenes, Roma, no answer, other
            S[:, j] = native
    S += 1e-6 * pop[:, None]                    # any group can occur anywhere
    X = ipf(S, pop, t.to_numpy() / t.sum() * pop.sum())
    counts = pd.DataFrame(X, index=m.GISCO_ID, columns=groups).reset_index().melt(
        id_vars="GISCO_ID", var_name="group_id", value_name="count").rename(columns={"GISCO_ID": "unit_id"})
    counts = counts[counts["count"] > 1e-3]
    counts["basis"] = "modelled"
    counts["confidence"] = "medium"
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    units = gpd.GeoDataFrame({"unit_id": m.GISCO_ID, "name": m.LAU_NAME, "admin_level": 2, "source_pop": m.POP_2024},
                             geometry=m.geometry, crs=4326)
    meta = {"sources": ["national_targets.csv (census 2002 ethnicity + SiStat 05E1008S 2025 citizenship)",
                        "SiStat 05E4030S: immigrants (first residence abroad) by origin group and municipality, 2021",
                        "GISCO LAU 2024 (municipal polygons and 2024 population)"],
            "unit_level": "municipality (212)", "method": "IPF of national targets over municipalities, seeded by foreign-born origin groups",
            "ipf_col_err": float(np.abs(X.sum(axis=0) - t.to_numpy() / t.sum() * pop.sum()).max())}
    return AdapterResult(counts=counts, units=units, meta=meta)
