"""Colombia: CNPV 2018 ethnic self-recognition by municipality, DANE adjusted figures (June 2021).

Sources (DANE):
- pertenencia-etnica-anexos-junio-2021.xlsx, sheet "Municipios", block "Ajuste FASE I-II-III-IV":
  Indígena, Rrom, Raizal, Palenquero, NMAA (negro, mulato, afrodescendiente, afrocolombiano), Ningún,
  Sin información, for 1,122 municipalities and areas no municipalizadas. The adjusted block corrects
  the 2018 census undercount (DANE judged the raw 30.8% fall in NMAA implausible).
- visor-pueblos-indigenas-06-2021.xlsx, sheet "3": indigenous persons by pueblo by municipality (CNPV 2018).
  The second half of that sheet repeats the first with the pueblo code overwritten as 1; it is dropped.
- MGN 2023 municipal boundaries (DANE geoportal). Mapiripana (ANM, 94663) is now part of Barrancominas (94343).

Method: each municipality's adjusted indigenous total is split by the municipality's 2018 pueblo mix;
"Ningún" goes to Colombian mestizo (brief section 5).
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "col"
SOURCE_ID = "COL"
YEAR = 2018
ADJ = {18: "Indigena", 19: "Rrom", 20: "Raizal", 21: "Palenquero", 22: "NMAA", 23: "Ningun", 24: "SinInfo"}
MERGED = {"94663": "94343"}  # Mapiripana ANM -> Barrancominas (MGN 2023)
ALIASES = {  # visor name (normalised dept|municipality) -> DIVIPOLA
    "ANTIOQUIA|SANPEDRODELOSMILAGROS": "05664", "ARCHIPIELAGODESANANDRESPROVIDENCIAYSANTACATALINA|SANANDRES": "88001",
    "BOLIVAR|CARTAGENADEINDIAS": "13001", "BOYACA|GUICANDELASIERRA": "15332", "CAUCA|LOPEZDEMICAY": "19418",
    "CAUCA|PIENDAMOTUNIA": "19548", "CESAR|MANAUREBALCONDELCESAR": "20443", "CORDOBA|PURISIMADELACONCEPCION": "23586",
    "CORDOBA|SANANDRESDESOTAVENTO": "23670", "MAGDALENA|CERRODESANANTONIO": "47161", "NORTEDESANTANDER|SANJOSEDECUCUTA": "54001",
    "PUTUMAYO|PUERTOLEGUIZAMO": "86573", "TOLIMA|SANSEBASTIANDEMARIQUITA": "73443", "VAUPES|PAPUNAHUA": "97777",
}


def _norm(s) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()
    s = re.sub(r"\(.*?\)", "", s)
    return re.sub(r"[^A-Z]", "", s)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def annex() -> pd.DataFrame:
    a = pd.read_excel(RAW / "pertenencia-etnica-anexos-junio-2021.xlsx", "Municipios", header=None, skiprows=3, dtype={0: str, 2: str})
    a = a[a[2].notna() & (a[2] != "00")].copy()
    a["mpio"] = a[2].str.zfill(5)
    a["key"] = a[1].map(_norm) + "|" + a[3].map(_norm)
    for c in ADJ:
        a[c] = pd.to_numeric(a[c], errors="coerce").fillna(0)
    return a.rename(columns=ADJ)[["mpio", "key", 3, *ADJ.values()]].rename(columns={3: "name"})


def pueblos(a: pd.DataFrame) -> pd.DataFrame:
    d = pd.read_excel(RAW / "visor-pueblos-indigenas-06-2021.xlsx", "3", header=0)
    d.columns = ["dep", "mun", "code", "n"]
    d = d[d.code.notna() & (d.code != 1) & (d.n > 0)].copy()
    d["key"] = d.dep.map(_norm) + "|" + d.mun.map(_norm)
    k2c = dict(zip(a.key, a.mpio)) | ALIASES
    d["mpio"] = d.key.map(k2c)
    if d.mpio.isna().any():
        raise ValueError(f"unmatched visor municipalities: {sorted(d.loc[d.mpio.isna(), 'key'].unique())}")
    d["code"] = d.code.astype(int).astype(str)
    d = d.groupby(["mpio", "code"], as_index=False).n.sum()
    d["share"] = d.n / d.groupby("mpio").n.transform("sum")
    return d


def run():
    from pipeline.build import AdapterResult
    xw = crosswalk()
    a = annex()
    a["mpio"] = a.mpio.replace(MERGED)
    num = list(ADJ.values())
    tot = a.groupby("mpio")[num].sum()
    long = tot.drop(columns="Indigena").reset_index().melt(id_vars="mpio", var_name="cat", value_name="count")
    long["source_code"] = "ETN|" + long.cat
    p = pueblos(a)
    p["mpio"] = p.mpio.replace(MERGED)
    p = p.groupby(["mpio", "code"], as_index=False).n.sum()
    p["share"] = p.n / p.groupby("mpio").n.transform("sum")
    ind = tot["Indigena"].rename("ind").reset_index()
    j = ind[ind.ind > 0].merge(p, on="mpio", how="left")
    j["code"] = j.code.fillna("999")  # indigenous persons in a municipality with no pueblo row
    j["share"] = j.share.fillna(1.0)
    j["count"] = j.ind * j.share
    j["source_code"] = "PUEBLO|" + j.code
    allc = pd.concat([long[["mpio", "source_code", "count"]], j[["mpio", "source_code", "count"]]], ignore_index=True)
    allc = allc[allc["count"] > 0]
    m = allc.merge(xw[["source_code", "group_id", "share", "basis", "confidence"]], on="source_code", how="left")
    missing = m[m.group_id.isna()].source_code.unique()
    if len(missing):
        raise ValueError(f"crosswalk.csv lacks {list(missing)}")
    m["count"] = m["count"] * m["share"]
    m = m.rename(columns={"mpio": "unit_id"})
    m["source_id"] = SOURCE_ID
    m["year"] = YEAR
    counts = m[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]]

    g = gpd.read_file(f"zip://{RAW / 'MGN2023_MPIO_POLITICO.zip'}").to_crs(4326)
    g = g.rename(columns={"mpio_cdpmp": "unit_id", "mpio_cnmbr": "name"})
    g["admin_level"] = 2
    g["source_pop"] = g.unit_id.map(tot.sum(axis=1)).fillna(0)
    units = g[["unit_id", "name", "admin_level", "source_pop", "geometry"]]
    meta = {"sources": ["DANE CNPV 2018 pertenencia étnica, ajuste FASE I-IV (2021)", "DANE visor pueblos indígenas CNPV 2018"],
            "units": int(len(units)), "source_pop": float(tot.to_numpy().sum()),
            "counts_without_polygon": sorted(set(counts.unit_id) - set(units.unit_id)),
            "polygons_without_counts": sorted(set(units.unit_id) - set(counts.unit_id))}
    return AdapterResult(counts=counts, units=units, meta=meta)
