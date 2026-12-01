"""Mexico: Censo de Población y Vivienda 2020, by municipality (2,469).

Sources (INEGI):
- Cuestionario ampliado microdata (census sample, ~4 M households; representative by municipality):
  PERTE_INDIGENA (self-ascription as indigenous, persons 3+), AFRODES (Afro-Mexican self-identification,
  all ages), HLENGUA / QDIALECT_INALI (indigenous language spoken, 72 INALI agrupaciones). Aggregated by
  sources/MEX/microdata.py (weighted by FACTOR).
- ITER 2020 (full count): municipal total population POBTOT, used to scale the sample estimates.
- Marco Geoestadístico 2020 municipal polygons (00mun.shp).

Rules (NOTES.md):
- Self-ascription sets the indigenous total (MILESTONE_0 R15). Speakers who do not self-ascribe stay in
  the residual.
- Self-ascribed speakers are named by their language. Self-ascribed non-speakers are split by the
  municipality's language mix of self-ascribed speakers where those speakers are at least 10% of the
  municipality's self-ascribed population; otherwise they go to "Indigenous, no group specified (Mexico)".
- A person who is both indigenous and Afro-Mexican counts 1/2 to each (brief section 5, multiple identities).
- Children under 3 (not asked about self-ascription): Afro-Mexican if so reported, else the municipality's
  composition of non-Afro persons aged 3+.
- Everyone else is Mexican mestizo (basis residual); self-ascription not specified -> unk.unspecified.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "mex"
SOURCE_ID = "MEX"
YEAR = 2020
SPLIT_MIN_SPEAKER_SHARE = 0.10


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def iter_totals() -> pd.Series:
    p = subprocess.run(["unzip", "-p", str(RAW / "iter_00_cpv2020_csv.zip"),
                        "iter_00_cpv2020/conjunto_de_datos/conjunto_de_datos_iter_00CSV20.csv"], capture_output=True, check=True)
    import io
    d = pd.read_csv(io.BytesIO(p.stdout), usecols=["ENTIDAD", "MUN", "LOC", "POBTOT"], dtype=str, encoding="utf-8-sig")
    d = d[(d.LOC == "0000") & (d.MUN != "000") & (d.ENTIDAD != "00")]
    return pd.Series(d.POBTOT.astype(float).to_numpy(), index=(d.ENTIDAD + d.MUN).to_numpy())


def sample_categories(xw: pd.DataFrame) -> pd.DataFrame:
    """Weighted persons per (municipality, source_code), from the census sample."""
    from importlib.util import module_from_spec, spec_from_file_location
    spec = spec_from_file_location("mex_microdata", HERE / "microdata.py")
    md = module_from_spec(spec); spec.loader.exec_module(md)
    d = md.aggregate()
    d["mun"] = d.ENT + d.MUN
    named = {c.split("|")[1] for c in xw.source_code if c.startswith("LANG|")}
    splittable = {c.split("|")[1] for c in xw.source_code if c.startswith("SPLIT|")}
    a = d[d.age3 == 1].copy()
    ind = a.PERTE_INDIGENA == "1"
    afro = a.AFRODES == "1"
    speaker = (a.HLENGUA == "1") & a.QDIALECT_INALI.isin(named)
    rows = []
    # Indigenous part (1/2 for persons who are also Afro-Mexican); PERTE not specified but speaking a language counts too.
    wi = a.FACTOR * np.where(afro, 0.5, 1.0)
    lang_ind = ind | ((a.PERTE_INDIGENA == "9") & speaker & ~afro)
    sp = a[lang_ind & speaker].assign(w=wi[lang_ind & speaker])
    rows.append(sp.assign(code="LANG|" + sp.QDIALECT_INALI)[["mun", "code", "w"]])
    nolang = a[ind & ~speaker].assign(w=wi[ind & ~speaker]).groupby("mun").w.sum()
    # Afro-Mexican part.
    wa = a.FACTOR * np.where(ind, 0.5, 1.0)
    rows.append(a[afro].assign(w=wa[afro], code="AFRO")[["mun", "code", "w"]])
    rest = ~ind & ~afro & ~lang_ind
    rows.append(a[rest].assign(w=a.FACTOR[rest], code=np.where(a.PERTE_INDIGENA[rest] == "9", "NS", "RESID"))[["mun", "code", "w"]])
    # Non-speakers: split by the municipality's language mix where speakers are a real share.
    mix = sp[sp.QDIALECT_INALI.isin(splittable)].groupby(["mun", "QDIALECT_INALI"]).w.sum()
    ind_tot = sp.groupby("mun").w.sum().add(nolang, fill_value=0)
    spk_share = mix.groupby("mun").sum().reindex(ind_tot.index).fillna(0) / ind_tot
    ok = spk_share[spk_share >= SPLIT_MIN_SPEAKER_SHARE].index
    m = mix.reset_index()
    m = m[m.mun.isin(ok)]
    m["share"] = m.w / m.groupby("mun").w.transform("sum")
    m["w"] = m.mun.map(nolang).fillna(0) * m.share
    rows.append(m.assign(code="SPLIT|" + m.QDIALECT_INALI)[["mun", "code", "w"]])
    un = nolang[~nolang.index.isin(ok)]
    rows.append(pd.DataFrame({"mun": un.index, "code": "IND|unspecified", "w": un.to_numpy()}))
    old = pd.concat(rows, ignore_index=True).groupby(["mun", "code"], as_index=False).w.sum()
    # Children under 3.
    y = d[d.age3 == 0]
    ya = y[y.AFRODES == "1"].groupby("mun").FACTOR.sum()
    yn = y[y.AFRODES != "1"].groupby("mun").FACTOR.sum()
    comp = old[old.code != "AFRO"].copy()
    comp["share"] = comp.w / comp.groupby("mun").w.transform("sum")
    comp["w"] = comp.mun.map(yn).fillna(0) * comp.share
    young = pd.concat([comp[["mun", "code", "w"]], pd.DataFrame({"mun": ya.index, "code": "AFRO", "w": ya.to_numpy()})])
    out = pd.concat([old, young]).groupby(["mun", "code"], as_index=False).w.sum()
    return out[out.w > 0]


def run():
    from pipeline.build import AdapterResult
    xw = crosswalk()
    s = sample_categories(xw)
    pop = iter_totals()
    s["count"] = s.w / s.groupby("mun").w.transform("sum") * s.mun.map(pop)
    missing_pop = sorted(set(s.mun) - set(pop.index))
    m = s.rename(columns={"code": "source_code"}).merge(xw[["source_code", "group_id", "share", "basis", "confidence"]], on="source_code", how="left")
    missing = m[m.group_id.isna()].source_code.unique()
    if len(missing):
        raise ValueError(f"crosswalk.csv lacks {list(missing)}")
    m["count"] = m["count"] * m["share"]
    m = m.rename(columns={"mun": "unit_id"})
    m["source_id"] = SOURCE_ID
    m["year"] = YEAR
    counts = m[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]].dropna(subset=["count"])
    g = gpd.read_file(f"zip://{RAW / 'mg_2020_integrado.zip'}!conjunto_de_datos/00mun.shp").to_crs(4326)
    g = g.rename(columns={"CVEGEO": "unit_id", "NOMGEO": "name"})
    g["admin_level"] = 2
    g["source_pop"] = g.unit_id.map(pop).fillna(0)
    units = g[["unit_id", "name", "admin_level", "source_pop", "geometry"]]
    meta = {"sources": ["INEGI Censo 2020 cuestionario ampliado microdata (municipality estimates)", "INEGI ITER 2020 POBTOT",
                        "INEGI Marco Geoestadístico 2020"],
            "units": int(len(units)), "source_pop": float(pop.sum()), "split_min_speaker_share": SPLIT_MIN_SPEAKER_SHARE,
            "sample_municipalities_without_iter": missing_pop,
            "counts_without_polygon": sorted(set(counts.unit_id) - set(units.unit_id)),
            "polygons_without_counts": sorted(set(units.unit_id) - set(counts.unit_id))}
    return AdapterResult(counts=counts, units=units, meta=meta)
