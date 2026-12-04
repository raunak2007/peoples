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

Placement inside municipalities (city detail, Dec 2026; docs/reports/city_detail/impl_e.md): the municipal
counts are kept; after resolve and overlays, pipeline.build.refine_fine places each group on the
municipality's AGEBs (Marco Geoestadístico 2020, layer 00a: 64k urban and 17k rural AGEBs):
- urban AGEBs: INEGI "Resultados sobre AGEB y manzana urbana" 2020 (full count): P3YM_HLI (speakers of an
  indigenous language), PHOG_IND (people in indigenous households), POB_AFRO, POBTOT;
- rural AGEBs: the ITER values of their rural localities (00lpr points give each locality's AGEB).
Suppressed values ('*') take the municipality's remainder (ITER municipal value minus the shown values),
shared by population. Speakers named by language follow P3YM_HLI; self-ascribed non-speakers named by the
local language mix follow PHOG_IND; Afro-Mexicans follow POB_AFRO; mestizo (and the white overlay) follow
POBTOT - PHOG_IND - POB_AFRO; "indigenous, no group specified" and "not specified" follow POBTOT.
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
ISO3 = "MEX"
FINE = RAW / "fine"
QUANTUM = 25.0
VARS = ["POBTOT", "P3YM_HLI", "PHOG_IND", "POB_AFRO"]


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


def fcat(code: str) -> str:
    if code.startswith("LANG|"):
        return "HLI|PHOG"
    if code.startswith("SPLIT|"):
        return "PHOG|HLI"
    return {"IND|unspecified": "_T", "AFRO": "AFRO", "RESID": "REST", "NS": "_T"}[code]


def _iter_localities() -> pd.DataFrame:
    import io
    p = subprocess.run(["unzip", "-p", str(RAW / "iter_00_cpv2020_csv.zip"),
                        "iter_00_cpv2020/conjunto_de_datos/conjunto_de_datos_iter_00CSV20.csv"], capture_output=True, check=True)
    d = pd.read_csv(io.BytesIO(p.stdout), usecols=["ENTIDAD", "MUN", "LOC", *VARS], dtype=str, encoding="utf-8-sig")
    d = d[(d.ENTIDAD != "00") & (d.MUN != "000")].copy()
    for v in VARS:
        d[v] = pd.to_numeric(d[v], errors="coerce")       # '*' (suppressed) and 'N/D' -> NaN
    d["mun"] = d.ENTIDAD + d.MUN
    return d


def fine_table() -> tuple[pd.DataFrame, dict]:
    """AGEB x {HLI, PHOG, AFRO, REST, _T}: urban AGEBs from RESAGEBURB, rural AGEBs from ITER localities."""
    import pyogrio
    info = {}
    r = pd.read_parquet(FINE / "resageburb2020_ethnic.parquet", columns=["ENTIDAD", "MUN", "LOC", "AGEB", "MZA", *VARS])
    u = r[(r.MZA == "000") & (r.AGEB != "0000") & (r.LOC != "0000")].copy()
    u["fid"] = u.ENTIDAD + u.MUN + u.LOC + u.AGEB
    u["mun"] = u.ENTIDAD + u.MUN
    urban_locs = set(u.ENTIDAD + u.MUN + u.LOC)
    it = _iter_localities()
    mun_tot = it[it.LOC == "0000"].set_index("mun")[VARS]
    loc = it[~it.LOC.isin(["0000", "9998", "9999"])].copy()
    loc["key"] = loc.mun + loc.LOC
    loc = loc[~loc.key.isin(urban_locs)]
    pts = pyogrio.read_dataframe(f"zip://{RAW / 'mg_2020_integrado.zip'}!conjunto_de_datos/00lpr.shp", read_geometry=False,
                                 columns=["CVEGEO"])
    ageb_of = pd.Series((pts.CVEGEO.str[:5] + pts.CVEGEO.str[9:13]).to_numpy(), index=pts.CVEGEO.str[:9].to_numpy())
    ageb_of = ageb_of[~ageb_of.index.duplicated()]
    loc["fid"] = loc.key.map(ageb_of)
    small = it[it.LOC.isin(["9998", "9999"])]
    info["rural_pop_without_ageb"] = float(loc.loc[loc.fid.isna(), "POBTOT"].sum())
    rows = pd.concat([u[["fid", "mun", *VARS]], loc[["fid", "mun", *VARS]]], ignore_index=True)
    # suppressed values: the municipality's remainder, shared by population
    for v in VARS[1:]:
        known = rows.groupby("mun")[v].sum(min_count=1).fillna(0).add(small.groupby("mun")[v].sum(), fill_value=0)
        rem = (mun_tot[v] - known.reindex(mun_tot.index).fillna(0)).clip(lower=0)
        sup = rows[v].isna() & (rows.POBTOT > 0)
        sp = rows.POBTOT.where(sup, 0).groupby(rows.mun).transform("sum")
        fill = rows.mun.map(rem).fillna(0) * rows.POBTOT / sp.where(sp > 0, 1)
        rows.loc[sup, v] = np.minimum(fill[sup], rows.POBTOT[sup])
        info[f"suppressed_{v}"] = int(sup.sum())
        info[f"filled_{v}"] = float(rows.loc[sup, v].sum())
    rows = rows[rows.fid.notna()]
    a = rows.groupby(["fid", "mun"], as_index=False)[VARS].sum()
    a["REST"] = (a.POBTOT - a.PHOG_IND - a.POB_AFRO).clip(lower=0)
    a = a.rename(columns={"POBTOT": "_T", "P3YM_HLI": "HLI", "PHOG_IND": "PHOG", "POB_AFRO": "AFRO"})
    long = a.melt(id_vars=["fid", "mun"], var_name="fcat", value_name="count").rename(columns={"fid": "fine_id", "mun": "parent_id"})
    info["agebs_with_data"] = int(a.fid.nunique())
    return long[long["count"] > 0], info


def fine_placement(counts: pd.DataFrame, src: pd.Series):
    from pipeline import cells as C, polyfine as PF
    ft, info = fine_table()
    g = gpd.read_file(f"zip://{RAW / 'mg_2020_integrado.zip'}!conjunto_de_datos/00a.shp").to_crs(4326)
    g["geometry"] = g.geometry.simplify(0.0001)
    g = g[g.geometry.notna() & ~g.geometry.is_empty].reset_index(drop=True)
    info["agebs_without_polygon"] = int(len(set(ft.fine_id) - set(g.CVEGEO)))
    info["pop_in_agebs_without_polygon"] = float(ft[(ft.fcat == "_T") & ~ft.fine_id.isin(set(g.CVEGEO))]["count"].sum())
    ft = ft[ft.fine_id.isin(set(g.CVEGEO))]
    sub_of = pd.Series(np.arange(1, len(g) + 1), index=g.CVEGEO.to_numpy())
    cells = C.load_cells(ISO3)
    lab, own, linfo = PF.cell_labels(cells, g.geometry, sub_of.to_numpy())
    info.update(linfo)
    del g
    w = counts[["unit_id", "group_id", "count"]].assign(fcat=src.map(fcat).to_numpy())
    fc, winfo = PF.weights(w, ft, own, sub_of, quantum=QUANTUM)
    info.update(winfo)
    fc = PF.copy_pattern(fc, "mix.mestizo_mex", ["seu.white_mex"])    # the white overlay takes from mestizo
    return lab, fc, info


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
    m = m.dropna(subset=["count"]).reset_index(drop=True)
    counts = m[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]]
    flab, fcounts, finfo = fine_placement(counts, m["source_code"])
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
            "polygons_without_counts": sorted(set(units.unit_id) - set(counts.unit_id)),
            "fine_level": "AGEB (urban: RESAGEBURB 2020; rural: ITER localities), refine_fine after overlays", "fine_info": finfo}
    return AdapterResult(counts=counts, units=units, meta=meta, fine_labels=flab, fine_counts=fcounts)
