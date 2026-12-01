"""Brazil: Censo Demográfico 2022, colour or race and indigenous persons by census sector (setor censitário).

Sources (IBGE, ftp.ibge.gov.br):
- Agregados por setores: básico (V0001 total persons), cor ou raça (V01317-V01321: branca, preta,
  amarela, parda, indígena), pessoas indígenas (V01690 "pessoa indígena").
- Tabela complementar 25 (Etnias e Línguas Indígenas, 2025): indigenous persons by etnia by municipality.
- Malha de setores censitários 2022 with attributes (BR_setores_CD2022.gpkg).

Method (see NOTES.md):
1. Suppressed cells ("X", values 1-2) are filled so each sector's five colours sum to V0001, sharing the
   residual among the suppressed colours by the municipality's colour mix.
2. Indigenous total per sector = max(V01690, cor/raça indígena). V01690 also counts people in indigenous
   localities who chose another colour but consider themselves indigenous; that excess is taken from the
   sector's other colours pro rata, so every person is counted once.
3. Each sector's indigenous persons are split by the municipality's etnia mix (Tabela complementar 25,
   up to two etnias per person, normalised to shares).
4. Quilombola is a tag, not a leaf (DECISIONS D-005): quilombolas stay in their colour.
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "bra"
SOURCE_ID = "BRA"
YEAR = 2022
COR = {"V01317": "branca", "V01318": "preta", "V01319": "amarela", "V01320": "parda", "V01321": "indigena"}
NONIND = ["branca", "preta", "amarela", "parda"]
X_IND = 1.5  # suppressed "pessoa indígena" cell (1 or 2 persons)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def _csv(name: str, cols: list[str]) -> pd.DataFrame:
    return pd.read_csv(RAW / name, sep=";", usecols=cols, dtype=str, encoding="latin1")


def sector_table() -> pd.DataFrame:
    b = _csv("Agregados_por_setores_basico_BR_20260520.zip", ["CD_SETOR", "CD_MUN", "v0001"])
    b["tot"] = b.v0001.astype(float)
    c = _csv("Agregados_por_setores_cor_ou_raca_BR.zip", ["CD_SETOR", *COR]).rename(columns=COR)
    i = _csv("Agregados_por_setores_pessoas_indigenas_BR.zip", ["CD_SETOR", "V01690"])
    d = b[["CD_SETOR", "CD_MUN", "tot"]].merge(c, on="CD_SETOR", how="left").merge(i, on="CD_SETOR", how="left")
    cats = list(COR.values())
    known = d[cats].apply(pd.to_numeric, errors="coerce")
    isx = d[cats].eq("X")
    # Municipality colour mix from unsuppressed cells, used to share each sector's residual among its X cells.
    mm = known.groupby(d.CD_MUN).sum()
    mm = (mm.div(mm.sum(1), axis=0) + 1e-6).reindex(d.CD_MUN).to_numpy()
    resid = (d.tot - known.fillna(0).sum(1)).clip(lower=0).to_numpy()
    w = np.where(isx.to_numpy(), mm, 0.0)
    ws = w.sum(1)
    fill = np.divide(w * resid[:, None], ws[:, None], out=np.zeros_like(w), where=ws[:, None] > 0)
    vals = np.where(isx.to_numpy(), fill, known.fillna(0).to_numpy())
    # Sectors with no colour row (zero population) or rounding leftovers: scale to V0001 where possible.
    s = vals.sum(1)
    scale = np.divide(d.tot.to_numpy(), s, out=np.ones_like(s), where=s > 0)
    vals = vals * scale[:, None]
    out = pd.DataFrame(vals, columns=cats)
    out.insert(0, "CD_SETOR", d.CD_SETOR.to_numpy())
    out.insert(1, "CD_MUN", d.CD_MUN.to_numpy())
    out["tot"] = d.tot.to_numpy()
    pi = pd.to_numeric(d.V01690.replace("X", str(X_IND)), errors="coerce").fillna(0).to_numpy()
    ind = np.minimum(np.maximum(pi, out.indigena.to_numpy()), out.tot.to_numpy())
    extra = ind - out.indigena.to_numpy()
    non = out[NONIND].to_numpy()
    ns = non.sum(1)
    take = np.divide(non * extra[:, None], ns[:, None], out=np.zeros_like(non), where=ns[:, None] > 0)
    out[NONIND] = non - take
    out["indigena"] = ind
    out["ind_extra"] = extra
    return out


def etnia_shares() -> pd.DataFrame:
    v = pd.read_excel(RAW / "Tabela_complementar_25.xlsx", header=None, skiprows=8)
    v = v[pd.to_numeric(v[2], errors="coerce").notna()]
    v.columns = ["uf", "ufn", "mun", "munn", "ec", "en", "n"]
    v["mun"] = v.mun.astype(int).astype(str)
    v["ec"] = v.ec.astype(str)
    v["n"] = pd.to_numeric(v.n)
    v = v[v.n > 0]
    v["share"] = v.n / v.groupby("mun").n.transform("sum")
    return v[["mun", "ec", "en", "share"]]


def counts_table(st: pd.DataFrame, xw: pd.DataFrame) -> pd.DataFrame:
    col = st.melt(id_vars=["CD_SETOR"], value_vars=NONIND, var_name="cat", value_name="count")
    col = col[col["count"] > 0]
    col["source_code"] = "COR|" + col.cat
    ind = st.loc[st.indigena > 0, ["CD_SETOR", "CD_MUN", "indigena"]]
    es = etnia_shares()
    j = ind.merge(es, left_on="CD_MUN", right_on="mun", how="left")
    j["ec"] = j.ec.fillna("-")  # municipality with indigenous persons but no etnia row: not declared
    j["share"] = j.share.fillna(1.0)
    j["count"] = j.indigena * j.share
    # Every sector x municipal etnia would be 7.3M rows (too much memory for the build). Fractions under
    # one person are randomly rounded to 0 or 1 (seeded, expectation kept), as the dot sampler would do.
    small = j["count"].to_numpy() < 1.0
    rng = np.random.default_rng(20221)
    c = j["count"].to_numpy().copy()
    c[small] = (rng.random(int(small.sum())) < c[small]).astype(float)
    j["count"] = c
    j = j[j["count"] > 0]
    j["source_code"] = "ETNIA|" + j.ec
    long = pd.concat([col[["CD_SETOR", "source_code", "count"]], j[["CD_SETOR", "source_code", "count"]]], ignore_index=True)
    m = long.merge(xw[["source_code", "group_id", "share", "basis", "confidence"]], on="source_code", how="left")
    missing = m[m.group_id.isna()].source_code.unique()
    if len(missing):
        raise ValueError(f"crosswalk.csv lacks {len(missing)} codes, e.g. {list(missing[:10])}")
    m["count"] = m["count"] * m["share"]
    m = m.rename(columns={"CD_SETOR": "unit_id"})
    m["source_id"] = SOURCE_ID
    m["year"] = YEAR
    return m[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]]


SECTOR_GPKG = RAW / "BR_setores_CD2022.gpkg"
SECTOR_CACHE = RAW / "setores_cd2022_4326_s5m.parquet"
N_SECTOR_FEATURES = 472780


def sector_cache() -> Path:
    """Simplified sector polygons in EPSG:4326, made once from the 1.4 GB gpkg.

    The full-detail gpkg takes about 8 GB of RAM to load, so it is read in chunks, simplified to
    5e-5 degrees (about 5 m, far below the 100 m grid) and reprojected (SIRGAS 2000 -> WGS 84).
    """
    if SECTOR_CACHE.exists():
        return SECTOR_CACHE
    import pyogrio
    parts = []
    for s in range(0, N_SECTOR_FEATURES, 60000):
        g = pyogrio.read_dataframe(SECTOR_GPKG, columns=["CD_SETOR", "CD_MUN", "NM_MUN", "CD_UF", "v0001"],
                                   skip_features=s, max_features=60000)
        g["geometry"] = g.geometry.simplify(0.00005, preserve_topology=True)
        parts.append(g.to_crs(4326))
    out = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), crs=4326)
    if len(out) != N_SECTOR_FEATURES:
        raise ValueError(f"expected {N_SECTOR_FEATURES} sector features, read {len(out)}")
    tmp = SECTOR_CACHE.with_suffix(".tmp")
    out.to_parquet(tmp)
    tmp.rename(SECTOR_CACHE)
    return SECTOR_CACHE


def units_table(st: pd.DataFrame) -> gpd.GeoDataFrame:
    g = gpd.read_parquet(sector_cache(), columns=["CD_SETOR", "CD_MUN", "NM_MUN", "geometry"])
    dup = g.CD_SETOR.duplicated(keep=False)
    if dup.any():  # multipart sectors stored as several features
        d = g[dup].dissolve(by="CD_SETOR", as_index=False)[["CD_SETOR", "CD_MUN", "NM_MUN", "geometry"]]
        g = pd.concat([g[~dup], d], ignore_index=True)
    g = gpd.GeoDataFrame(g, crs=4326).rename(columns={"CD_SETOR": "unit_id"})
    g["name"] = g.NM_MUN + " " + g.unit_id.str[-6:]
    g["admin_level"] = 6
    g["source_pop"] = g.unit_id.map(st.set_index("CD_SETOR").tot).fillna(0)
    g["rescale_group"] = g.unit_id.str[:7]
    return g[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]]


def run():
    from pipeline.build import AdapterResult
    xw = crosswalk()
    st = sector_table()
    units = units_table(st)
    counts = counts_table(st, xw)
    no_geom = sorted(set(st.loc[st.tot > 0, "CD_SETOR"]) - set(units.unit_id))
    meta = {"sources": ["IBGE Censo 2022 Agregados por setores (básico, cor ou raça, pessoas indígenas)",
                        "IBGE Etnias e Línguas Indígenas 2022, Tabela complementar 25"],
            "units": int(len(units)), "source_pop": float(st.tot.sum()),
            "sectors_with_pop_without_polygon": len(no_geom),
            "pop_without_polygon": float(st.set_index("CD_SETOR").tot.reindex(no_geom).sum()),
            "indigenous_total": float(st.indigena.sum()), "indigenous_extra_moved_from_colours": float(st.ind_extra.sum()),
            "placement": "census sector; indigenous etnia mix from the municipality"}
    return AdapterResult(counts=counts, units=units, meta=meta)
