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

Placement inside municipalities (city detail, Dec 2026; docs/reports/city_detail/impl_e.md): the municipal
counts are kept. After resolve and overlays, pipeline.build.refine_fine places each group on the
municipality's census secciones by the full-count CNPV 2018 microdata (persons by self-recognition, pueblo
and birthplace, aggregated to the anonymised MGN unit; DANE microdata catalogue 643, not redistributed):
- urban secciones (29k, median ~900 people) from MGN 2018 anonymised manzana polygons (MGN_ANM_MANZANA);
- rural secciones (MGN_ANM_SECCION_RURAL), so resguardos and Afro-Colombian river communities sit in
  their own part of large rural municipalities.
Each group uses its own category (NARP, raizal, palenquero, Rrom, a pueblo's own code, else all
indigenous; "ningún" for mestizo and the white overlay; born abroad for the Venezuelan groups the
second-generation overlay adds). Units anonymised to clase level (0.26 M persons) carry no polygon and do
not inform placement.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "col"
FINE = RAW / "fine"
SOURCE_ID = "COL"
ISO3 = "COL"
QUANTUM = 25.0   # people per placement chunk for small (municipality, group) rows (pipeline.polyfine.weights)
FCAT = {"ETN|Rrom": "E2", "ETN|Raizal": "E3", "ETN|Palenquero": "E4", "ETN|NMAA": "E5", "ETN|Ningun": "E6",
        "ETN|SinInfo": "E9"}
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


def fcat(source_code: str) -> str:
    """Fine category chain of a source code (microdata categories E<grupo>, P<pueblo>)."""
    if source_code.startswith("PUEBLO|"):
        return f"P{source_code.split('|')[1]}|E1"
    return FCAT[source_code]


def microdata() -> pd.DataFrame:
    """CNPV 2018 persons by anonymised MGN unit (22 digits) and category (aggregated from the microdata)."""
    d = pd.concat([pd.read_parquet(f, columns=["COD_DANE_ANM", "cat", "count"]) for f in sorted((FINE / "cnpv2018_anm").glob("*.parquet"))],
                  ignore_index=True)
    d["mpio"] = d.COD_DANE_ANM.str[:5].replace(MERGED)
    return d


def fine_geo() -> tuple[gpd.GeoDataFrame, dict]:
    """Rural secciones (11-digit code), then urban/centro poblado manzanas labelled by their sección
    (first 20 digits); later polygons win overlaps when rasterised."""
    r = gpd.read_parquet(FINE / "mgn2018_anm_seccion_rural_s30m.parquet")
    r = gpd.GeoDataFrame({"fid": r["code"].astype(str), "geometry": r.geometry}, crs=r.crs)
    m = gpd.read_parquet(FINE / "mgn2018_anm_manzana_s1m.parquet", columns=["COD_DANE_A", "geometry"])
    m = gpd.GeoDataFrame({"fid": m.COD_DANE_A.str[:20], "geometry": m.geometry}, crs=m.crs)
    g = pd.concat([r.to_crs(4326), m.to_crs(4326)], ignore_index=True)
    g = gpd.GeoDataFrame(g, geometry="geometry", crs=4326)
    g = g[g.geometry.notna() & ~g.geometry.is_empty].reset_index(drop=True)
    return g, {"rural_secciones": int(len(r)), "manzanas": int(len(m))}


def fine_placement(counts: pd.DataFrame, src: pd.Series):
    """fine_labels (sección per WorldPop cell) and fine_counts (sección x leaf weights) for refine_fine."""
    from pipeline import cells as C, polyfine as PF
    from pipeline.origin import origin_mix
    d = microdata()
    geo, ginfo = fine_geo()
    code, clase = d.COD_DANE_ANM, d.COD_DANE_ANM.str[5]
    d["fid"] = np.where(clase == "3", code.str[:11], code.str[:20])
    known = set(geo.fid)
    d["has_poly"] = d.fid.isin(known)
    ecat = d.cat.str.startswith("E")
    info = {**ginfo, "microdata_persons": float(d.loc[ecat, "count"].sum()),
            "persons_in_units_with_polygon": float(d.loc[ecat & d.has_poly, "count"].sum())}
    f = d[d.has_poly].groupby(["fid", "mpio", "cat"], as_index=False)["count"].sum()
    tot = f[f.cat.str.startswith("E")].groupby(["fid", "mpio"], as_index=False)["count"].sum().assign(cat="_T")
    fine = pd.concat([f, tot], ignore_index=True).rename(columns={"fid": "fine_id", "mpio": "parent_id", "cat": "fcat"})
    fids = pd.Index(sorted(known))
    sub_of = pd.Series(np.arange(1, len(fids) + 1), index=fids)
    cells = C.load_cells(ISO3)
    lab, own, linfo = PF.cell_labels(cells, geo.geometry, sub_of.reindex(geo.fid).to_numpy())
    info.update(linfo)
    w = counts[["unit_id", "group_id", "count"]].assign(fcat=src.map(fcat).to_numpy())
    ba = d[d.cat == "BORN_ABROAD"].groupby("mpio", as_index=False)["count"].sum()
    w = pd.concat([w, pd.DataFrame({"unit_id": ba.mpio, "group_id": "__born_abroad", "count": ba["count"].astype(float),
                                    "fcat": "BORN_ABROAD"})], ignore_index=True)
    fc, winfo = PF.weights(w, fine, own, sub_of, quantum=QUANTUM)
    info.update(winfo)
    # groups the overlays add: the white overlay takes from "ningún" (mestizo); the second-generation overlay
    # adds Venezuelans (2026 stock), placed by the 2018 born-abroad pattern
    fc = PF.copy_pattern(fc, "mix.mestizo_col", ["seu.white_col"])
    own_groups = set(counts.group_id)
    ven = sorted(g for g in (origin_mix("VEN", ISO3) or {}) if g not in own_groups)
    fc = PF.copy_pattern(fc, "__born_abroad", ven, drop_src=True)
    info["born_abroad_pattern_groups"] = ven
    return lab, fc, info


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
    counts = m[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]].reset_index(drop=True)
    flab, fcounts, finfo = fine_placement(counts, m["source_code"].reset_index(drop=True))

    g = gpd.read_file(f"zip://{RAW / 'MGN2023_MPIO_POLITICO.zip'}").to_crs(4326)
    g = g.rename(columns={"mpio_cdpmp": "unit_id", "mpio_cnmbr": "name"})
    g["admin_level"] = 2
    g["source_pop"] = g.unit_id.map(tot.sum(axis=1)).fillna(0)
    units = g[["unit_id", "name", "admin_level", "source_pop", "geometry"]]
    meta = {"sources": ["DANE CNPV 2018 pertenencia étnica, ajuste FASE I-IV (2021)", "DANE visor pueblos indígenas CNPV 2018"],
            "units": int(len(units)), "source_pop": float(tot.to_numpy().sum()),
            "counts_without_polygon": sorted(set(counts.unit_id) - set(units.unit_id)),
            "polygons_without_counts": sorted(set(units.unit_id) - set(counts.unit_id)),
            "fine_level": "CNPV 2018 microdata by census sección (urban: MGN 2018 anonymised manzanas; rural secciones), "
                          "refine_fine after overlays", "fine_info": finfo}
    return AdapterResult(counts=counts, units=units, meta=meta, fine_labels=flab, fine_counts=fcounts)
