"""Chile: Censo de Población y Vivienda 2024 (INE), counts by comuna (346), placed on manzanas.

Replaces the Tier 4 national targets (sources/CHL/national_targets.csv, kept for reference).

Counts by comuna (INE Redatam, base CENSO_2024; sources/CHL/fetch.py; data/raw/chl/fine/):
- P28_PUEBLO_PERT (pueblo of persons who self-identify as indigenous) x P25_LUG_NACIMIENTO_REC (born in
  Chile): Mapuche, Aymara, Diaguita, Quechua, Lickanantay, Colla, Chango, Rapa Nui, Kawésqar, Yagán,
  Selk'nam, other. Indigenous identity first: foreign-born indigenous people (80k, mostly Aymara and
  Quechua born in Bolivia and Peru) count under their pueblo and are taken out of their birth country's
  immigrants (national P25_LUG_NACIMIENTO_ESP x P28 rates).
- P25_LUG_NACIMIENTO_ESP: country of birth (Venezuela, Peru, Colombia, Bolivia, Haiti, Argentina and seven
  regional remainders). Each birth country takes its ethnic mix (pipeline.origin.origin_mix, with
  diaspora overrides); regional remainders are split by the UN DESA 2024 stock in Chile.
- P29_AFRODESCENDENCIA_REC x P28_AUTOID_PUEBLO for persons born in Chile: Afro-Chileans who are not also
  indigenous (foreign-born Afro-descendants keep their origin's mix: Haitians, Afro-Venezuelans …).
- Everyone else born in Chile (or with birthplace not stated): Chilean mestizo, from which the white
  overlay (latam_selfid.csv, LAPOP) takes White Chileans and convert_zlatam_ancestry.csv their European
  origins (D-041, D-047).

Placement inside comunas (pipeline.build.refine_fine, after resolve and overlays): INE Censo 2024
"Base manzana-entidad" values on the INE 2024 cartography (216k urban manzanas, 28k rural entidades):
indigenous people by n_pueblos_orig, immigrants by n_inmigrantes, Afro-Chileans by n_afrodescendencia,
mestizo and white Chileans by the rest. Values of 1-4 are published as '*'; each comuna's remainder
(Redatam total minus the shown values) is shared over its '*' blocks.

    python3 sources/CHL/adapter.py crosswalk     # regenerate crosswalk.csv from the origin builds
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
FINE = ROOT / "data" / "raw" / "chl" / "fine"
ISO3 = "CHL"
SOURCE_ID = "CHL"
YEAR = 2024
QUANTUM = 25.0
LEAF_MIN = 0.001
SUPP = "Valor suprimido por anonimización"

PUEBLO = {"Mapuche": "ind.mapuche", "Aymara": "ind.aymara", "Diaguita": "ind.diaguita", "Quechua": "ind.quechua",
          "Atacameño o Lickanantay": "ind.atacameno", "Colla": "ind.kolla", "Chango": "ind.other_andean",
          "Rapa Nui": "aun.rapa_nui", "Kawésqar": "ind.kawesqar", "Yagán": "ind.yagan", "Selk'nam": "ind.selknam",
          "Otro": "ind.unspecified"}
BIRTH = {"Venezuela (República Bolivariana de)": "VEN", "Perú": "PER", "Colombia": "COL",
         "Bolivia (Estado Plurinacional de)": "BOL", "Haití": "HTI", "Argentina": "ARG",
         "Otros países de América del Sur": "R_SAM", "Otros países de América Central y El Caribe": "R_CAC",
         "América del Norte": "R_NAM", "Europa": "R_EUR", "Asia": "R_ASI", "África": "R_AFR", "Oceanía": "R_OCE"}
NAMED = {"VEN", "PER", "COL", "BOL", "HTI", "ARG"}


def _fix(s: str) -> str:
    """Undo UTF-8 read as Latin-1 in the older Redatam extracts ('AtacameÃ±o')."""
    s = str(s)
    if "Ã" in s:
        try:
            return s.encode("latin-1").decode("utf-8")
        except UnicodeError:
            return s
    return s


def _read(name: str) -> pd.DataFrame:
    d = pd.read_csv(FINE / name, dtype={"area_code": str}, keep_default_na=False)
    for c in ("category", "row", "col"):
        if c in d:
            d[c] = d[c].map(_fix)
    if "area_code" in d:
        d["area_code"] = d.area_code.str.zfill(5)
    return d


def region_of(iso3: str) -> str | None:
    from pipeline.finesplit import country_groups
    g = country_groups()
    if iso3 not in g.index or iso3 in NAMED or iso3 == ISO3:
        return None
    cont, reg = g.at[iso3, "continent"], g.at[iso3, "un_region"]
    if cont == "Americas":
        return {"South America": "R_SAM", "Central America": "R_CAC", "Caribbean": "R_CAC",
                "Northern America": "R_NAM"}.get(reg)
    return {"Europe": "R_EUR", "Asia": "R_ASI", "Africa": "R_AFR", "Oceania": "R_OCE"}.get(cont)


def region_weights() -> dict[str, dict[str, float]]:
    """UN DESA 2024 migrant stock in Chile by origin, grouped as INE's regional remainders."""
    from pipeline.migrants import stock
    out: dict[str, dict[str, float]] = {}
    for o, n in (stock().get(ISO3) or {}).items():
        r = region_of(o)
        if r and n > 0:
            out.setdefault(r, {})[o] = n
    return out


# ---------------------------------------------------------------- crosswalk

def mix_for(code: str) -> dict[str, float]:
    from pipeline.origin import origin_mix
    if code in NAMED:
        return origin_mix(code, destination=ISO3) or {"unk.foreign_unspecified": 1.0}
    w = region_weights()[code]
    tot = sum(w.values())
    out: dict[str, float] = {}
    for o, n in w.items():
        m = origin_mix(o, destination=ISO3)
        if not m:
            continue
        for g, v in m.items():
            out[g] = out.get(g, 0.0) + n / tot * v
    s = sum(out.values())
    return {g: v / s for g, v in out.items()} if s else {"unk.foreign_unspecified": 1.0}


def write_crosswalk() -> None:
    rows = []

    def add(src, label, mix, basis, conf, note):
        mix = {g: v for g, v in mix.items() if v >= LEAF_MIN} or mix
        s = sum(mix.values())
        items = sorted(((g, v / s) for g, v in mix.items()), key=lambda x: -x[1])
        shares = [round(v, 8) for _, v in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        rows.extend([src, label, g, sh, basis, conf, note] for (g, _), sh in zip(items, shares))

    for name, leaf in PUEBLO.items():
        add(f"PUEBLO|{name}", f"P28 pueblo: {name}", {leaf: 1.0}, "self_id", "high",
            "Chango has no leaf (11k): other Andean" if name == "Chango" else "")
    add("AFRO", "P29 Afro-descendant, born in Chile, not indigenous", {"afd.afro_chilean": 1.0}, "self_id", "high", "")
    add("RESID", "Born in Chile (or not stated), neither indigenous nor Afro-descendant", {"mix.mestizo_chl": 1.0},
        "residual", "medium", "White Chileans are taken from here by the white overlay (latam_selfid.csv; D-041)")
    rw = region_weights()
    for name, code in BIRTH.items():
        if code in NAMED:
            note = f"origin_mix({code}, destination CHL)"
        else:
            top = sorted(rw[code].items(), key=lambda x: -x[1])[:6]
            note = "UN DESA 2024 stock in Chile: " + ", ".join(f"{o} {int(n)}" for o, n in top)
        add(f"BIRTH|{code}", f"P25 born in {name}", mix_for(code), "birthplace", "medium", note)
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


# ---------------------------------------------------------------- comuna counts

def comuna_counts() -> tuple[pd.DataFrame, dict]:
    """(area_code, source_code, n) by comuna, and totals by comuna for placement."""
    info: dict = {}
    p25 = _read("redatam_comuna_P25_LUG_NACIMIENTO_REC.csv.gz")
    N = p25.groupby("area_code")["count"].sum()
    FB = p25[p25.category == "No"].set_index("area_code")["count"].reindex(N.index, fill_value=0)
    # birth country (foreign categories only)
    b = _read("redatam_p25esp.csv.gz")
    b = b[b.category.isin(BIRTH)].assign(code=lambda x: x.category.map(BIRTH))
    born = b.pivot_table(index="area_code", columns="code", values="count", aggfunc="sum").reindex(N.index).fillna(0.0)
    named = born.sum(axis=1)
    nat_mix = born.sum() / born.to_numpy().sum()
    extra = (FB - named).clip(lower=0)          # foreign birthplaces suppressed in small comunas
    share = born.div(named.where(named > 0), axis=0)
    share = pd.DataFrame(np.where(named.to_numpy()[:, None] > 0, share.fillna(0).to_numpy(),
                                  np.broadcast_to(nat_mix.to_numpy()[None, :], share.shape)), index=share.index, columns=share.columns)
    born = born + share.mul(extra, axis=0)
    over = named > FB
    born.loc[over] = born.loc[over].mul(FB[over] / named[over], axis=0)
    info["born_abroad"] = float(FB.sum())
    info["born_abroad_birthplace_suppressed"] = float(extra.sum())
    # indigenous by pueblo and birthplace
    x = _read("redatam_x_p28_p25rec_comuna.csv.gz")
    fi = x[x.col == "No"].pivot_table(index="area_code", columns="row", values="count", aggfunc="sum").reindex(N.index).fillna(0.0)
    f28 = _read("redatam_comuna_P28_PUEBLO_PERT.csv.gz")
    tot28 = f28.pivot_table(index="area_code", columns="category", values="count", aggfunc="sum").reindex(N.index).fillna(0.0)

    def spread_supp(t: pd.DataFrame) -> pd.DataFrame:
        cols = [c for c in PUEBLO if c in t.columns]
        p = t[cols].copy()
        sup = t[SUPP] if SUPP in t.columns else 0.0
        s = p.sum(axis=1)
        w = p.div(s.where(s > 0), axis=0).fillna(0.0)
        w.loc[s <= 0, "Mapuche"] = 1.0
        p = p + w.mul(sup, axis=0)
        if "Ignorado" in t.columns:
            p["Otro"] = p.get("Otro", 0.0) + t["Ignorado"]
        return p

    tot_p = spread_supp(tot28)
    fi_p = spread_supp(fi.assign(**{c: 0.0 for c in [SUPP] if c not in fi.columns}))
    fi_p = fi_p.reindex(columns=tot_p.columns, fill_value=0.0).clip(upper=tot_p)
    ci_p = (tot_p - fi_p).clip(lower=0)
    info["indigenous_total"] = float(tot_p.to_numpy().sum())
    info["indigenous_born_abroad"] = float(fi_p.to_numpy().sum())
    # foreign-born indigenous leave their birth country's immigrants (national rates by pueblo)
    nt = _read("redatam_x_p25esp_p28_nat.csv.gz")
    nt = nt[nt.row.isin(BIRTH)].assign(code=lambda x: x.row.map(BIRTH))
    nb = b.groupby("code")["count"].sum()
    rate = nt.pivot_table(index="code", columns="col", values="count", aggfunc="sum").reindex(columns=list(PUEBLO), fill_value=0)
    rate = rate.div(nb, axis=0).reindex(born.columns).fillna(0.0)
    take = pd.DataFrame(0.0, index=born.index, columns=born.columns)
    for p in fi_p.columns:
        if p not in rate.columns:
            continue
        w = born * rate[p]
        ws = w.sum(axis=1)
        w = w.div(ws.where(ws > 0), axis=0).fillna(0.0)
        take += w.mul(fi_p[p], axis=0)
    take = take.clip(upper=born)
    born = born - take
    info["immigrants_after_indigenous"] = float(born.to_numpy().sum())
    # Afro-Chileans: born in Chile, Afro-descendant, not indigenous
    a = _read("redatam_x_p29_p28_chileborn_comuna.csv.gz")
    afro = a[(a.row == "Sí") & (a.col == "No")].groupby("area_code")["count"].sum().reindex(N.index, fill_value=0.0)
    info["afro_chilean"] = float(afro.sum())
    resid = (N - ci_p.sum(axis=1) - fi_p.sum(axis=1) - born.sum(axis=1) - afro).clip(lower=0)
    rows = []
    for p in tot_p.columns:
        rows.append(pd.DataFrame({"area_code": N.index, "source_code": f"PUEBLO|{p}", "n": tot_p[p].to_numpy(), "fcat": "IND"}))
    for code in born.columns:
        rows.append(pd.DataFrame({"area_code": N.index, "source_code": f"BIRTH|{code}", "n": born[code].to_numpy(), "fcat": "IMM"}))
    rows.append(pd.DataFrame({"area_code": N.index, "source_code": "AFRO", "n": afro.to_numpy(), "fcat": "AFRO"}))
    rows.append(pd.DataFrame({"area_code": N.index, "source_code": "RESID", "n": resid.to_numpy(), "fcat": "REST"}))
    long = pd.concat(rows, ignore_index=True)
    long = long[long.n > 0]
    info["population"] = float(N.sum())
    info["counted"] = float(long.n.sum())
    tot = pd.DataFrame({"IMM": FB, "IND": tot_p.sum(axis=1),
                        "AFRO": _read("redatam_comuna_P29_AFRODESCENDENCIA_REC.csv.gz").query("category == 'Sí'")
                        .set_index("area_code")["count"].reindex(N.index, fill_value=0), "_T": N})
    return long, tot, info


# ---------------------------------------------------------------- blocks

def blocks() -> gpd.GeoDataFrame:
    g = pd.concat([gpd.read_parquet(f) for f in sorted((FINE / "carto2024").glob("carto2024_R*.parquet"))], ignore_index=True)
    return gpd.GeoDataFrame(g, geometry="geometry", crs=4326)


def block_table(b: gpd.GeoDataFrame, tot: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Long fine table (fine_id, parent_id, fcat, count); '*' (1-4) filled from the comuna remainder."""
    info = {}
    t = pd.DataFrame({"fine_id": b["fid"].to_numpy(), "parent_id": b["comuna"].to_numpy(),
                      "_T": b.n_per.fillna(0).to_numpy(dtype=float)})
    for cat, col in (("IMM", "n_inmigrantes"), ("IND", "n_pueblos_orig"), ("AFRO", "n_afrodescendencia")):
        v = b[col].to_numpy(dtype=float)
        sup = np.isnan(v) & (t["_T"].to_numpy() > 0)
        known = pd.Series(np.where(sup, 0.0, np.nan_to_num(v))).groupby(t.parent_id).sum()
        rem = (tot[cat].reindex(known.index).fillna(0) - known).clip(lower=0)
        k = pd.Series(sup.astype(float)).groupby(t.parent_id).sum()
        each = (rem / k.where(k > 0)).clip(1, 4).fillna(2.0)
        v = np.where(sup, t.parent_id.map(each).to_numpy(dtype=float), np.nan_to_num(v))
        t[cat] = np.minimum(v, t["_T"].to_numpy())
        info[f"suppressed_{cat}"] = int(sup.sum())
        info[f"filled_{cat}"] = float(v[sup].sum())
    t["REST"] = (t["_T"] - t["IMM"] - t["IND"] - t["AFRO"]).clip(lower=0)
    long = t.melt(id_vars=["fine_id", "parent_id"], var_name="fcat", value_name="count")
    return long[long["count"] > 0], info


def run():
    from pipeline.build import AdapterResult
    from pipeline import cells as C, polyfine as PF
    xw = crosswalk()
    long, tot, info = comuna_counts()
    m = long.merge(xw[["source_code", "group_id", "share", "basis", "confidence"]], on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk.csv lacks {m[m.group_id.isna()].source_code.unique()[:5]} (python3 sources/CHL/adapter.py crosswalk)")
    m["count"] = m.n * m.share
    counts = m.groupby(["area_code", "group_id", "fcat"], as_index=False).agg(
        count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first")).rename(columns={"area_code": "unit_id"})
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    b = blocks()
    com = b[b.layer == "Comunal"].copy()
    com["unit_id"] = com.CUT.astype(int).astype(str).str.zfill(5)
    com = com.dissolve(by="unit_id", as_index=False)
    names = _read("redatam_comuna_P25_LUG_NACIMIENTO_REC.csv.gz").drop_duplicates("area_code").set_index("area_code").area_name.map(_fix)
    com["name"] = com.unit_id.map(names)
    com["admin_level"] = 2
    com["source_pop"] = com.unit_id.map(tot["_T"]).fillna(0)
    units = com[["unit_id", "name", "admin_level", "source_pop", "geometry"]]
    # blocks: urban manzanas and rural entidades
    bl = b[b.layer != "Comunal"].reset_index(drop=True)
    bl["comuna"] = bl.CUT.astype(int).astype(str).str.zfill(5)
    bl["fid"] = bl.layer.str[0] + bl.MANZENT.fillna(bl.ID_ENTIDAD).astype("int64").astype(str)
    ft, binfo = block_table(bl, tot)
    sub_of = pd.Series(np.arange(1, len(bl) + 1), index=bl.fid)
    cells = C.load_cells(ISO3)
    lab, own, linfo = PF.cell_labels(cells, bl.geometry, sub_of.to_numpy())
    del bl
    fc, winfo = PF.weights(counts, ft, own, sub_of, quantum=QUANTUM)
    fc = PF.copy_pattern(fc, "mix.mestizo_chl", ["seu.white_chl"])
    meta = {"sources": ["INE Chile Censo 2024, Redatam CENSO_2024 (comuna tables)",
                        "INE Chile Censo 2024 Base manzana-entidad and cartografía 2024"],
            "unit_level": "comuna (346)", "units": int(len(units)),
            "fine_level": "manzana / entidad (INE Censo 2024 base manzana-entidad), refine_fine after overlays",
            "counts": info, "blocks": binfo, "fine_labels": linfo, "fine_weights": winfo,
            "counts_without_polygon": sorted(set(counts.unit_id) - set(units.unit_id)),
            "polygons_without_counts": sorted(set(units.unit_id) - set(counts.unit_id))}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units, meta=meta, fine_labels=lab, fine_counts=fc)


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
    else:
        print(__doc__)
