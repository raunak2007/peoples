"""Ecuador: INEC census 2010 composition by census sector, on the 2022 sectors, fitted to the 2022
census national shares.

Before (Dec 2026) Ecuador was a Tier 4 country (`national_targets.csv`, 2022 census national shares
on the GREG homeland map). Now:

- Units: INEC's 2022 anonymised census sectors (52,946 polygons with 2022 population), with the
  parroquia (1,042) as `rescale_group`: the grid is matched per parroquia and the 2022 sector
  populations keep their split inside it (D-014).
- Composition of each sector: the 2010 census (person records aggregated by manzana, self-
  identification P16 and indigenous nationality or pueblo P17). The sector code has the same
  structure in 2010 and 2022 (province, canton, parroquia, zona, sector). Where a 2022 sector has
  no 2010 namesake (new or renumbered: a third of 2022 people) it takes, in order, the 2010
  sectors of its zona that have no 2022 namesake, its whole 2010 zona, the unmatched 2010 sectors
  of its parroquia, the 2010 parroquia, the canton (each used if it has 50+ people).
- National totals: the parroquia compositions are raked (IPF) to the 2022 census shares in
  `national_targets.csv` (mestizo 77.5, montubio 7.7, indigenous 7.7, Afro incl. negro 3.5,
  mulato 1.3, white 2.2, other 0.1), with each parroquia's grid population as its total; every
  sector of a parroquia takes the parroquia's factor per category. Inside "indigenous" the 2010
  nationality or pueblo of the sector names the leaf (Puruhá, Otavalo, Shuar ...).
- Immigrants: Venezuelans are added by the second-generation overlay (UN DESA 2024 stock, 488k),
  which the rake anticipates; other origins (Colombia 160k, Spain, Peru, USA, Cuba ...) are added
  here with each origin's mix, placed by the 2010 census's foreign-born.

Category codes: P16 1 indigenous, 2 afroecuatoriano, 3 negro, 4 mulato, 5 montubio, 6 mestizo,
7 blanco, 8 otro; P17 codes from the INEC 2010 dictionary (IHSN catalog 4403, variable P17).
"""
from __future__ import annotations

import glob
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
RAW = ROOT / "data" / "raw" / "ecu" / "fine"
ISO3, SOURCE_ID, YEAR = "ECU", "ECU_CPV2010_sector", 2010
MIN_POP = 50

E = {"E1": "IND", "E2": "AFRO", "E3": "AFRO", "E4": "MUL", "E5": "MONT", "E6": "MEST", "E7": "WHITE", "E8": "UNK"}
LEAF = {"AFRO": "afd.afro_ecuadorian", "MUL": "mix.mulato_ecu", "MONT": "mix.montubio", "MEST": "mix.mestizo_ecu",
        "WHITE": "edn.blanco_ecu", "UNK": "unk.no_response"}
N = {"N01": "ind.awa", "N02": "ind.achuar", "N03": "ind.chachi", "N04": "ind.cofan", "N05": "ind.embera",
     "N06": "ind.siona_secoya", "N07": "ind.siona_secoya", "N08": "ind.other_amazonian", "N09": "ind.shuar",
     "N10": "ind.tsachila", "N11": "ind.waorani", "N12": "ind.other_amazonian", "N13": "ind.other_amazonian",
     "N14": "KICHWA", "N15": "ind.kichwa.unspecified", "N21": "ind.pastos", "N22": "ind.kichwa.natabuela",
     "N23": "ind.kichwa.otavalo", "N24": "ind.kichwa.karanki", "N25": "ind.kichwa.kayambi",
     "N26": "ind.kichwa.kitu_kara", "N27": "ind.kichwa.panzaleo", "N28": "ind.kichwa.chibuleo",
     "N29": "ind.kichwa.salasaka", "N30": "ind.kichwa.kisapincha", "N31": "ind.kichwa.tomabela",
     "N32": "ind.kichwa.waranka", "N33": "ind.kichwa.puruha", "N34": "ind.kichwa.kanari",
     "N35": "ind.kichwa.saraguro", "N36": "ind.kichwa.palta", "N37": "ind.other_andean", "N38": "ind.other_andean",
     "N88": "ind.other"}
AMAZON_PROV = {"14", "15", "16", "19", "21", "22"}   # Morona Santiago, Napo, Pastaza, Zamora, Sucumbíos, Orellana
TARGET_CAT = {"mix.mestizo_ecu": "MEST", "mix.montubio": "MONT", "afd.afro_ecuadorian": "AFRO", "edn.blanco_ecu": "WHITE",
              "mix.mulato_ecu": "MUL", "unk.no_response": "UNK"}   # every ind.* -> IND


def read_2010() -> pd.DataFrame:
    d = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(RAW / "cpv2010_manzana" / "*.parquet")))])
    d["sec"] = d.mz.str[:12]
    return d.groupby(["sec", "cat"], as_index=False)["count"].sum()


def sectors() -> gpd.GeoDataFrame:
    g = gpd.read_parquet(RAW / "inec_sectores_anonimizados_2022_s5m.parquet")
    g["geometry"] = g.geometry.make_valid()
    g["pob_t"] = g.pob_t.fillna(0.0)
    return g


def sector_shares(d: pd.DataFrame, g: gpd.GeoDataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Composition (sector x category, rows sum to 1; categories E*, N*, BORN_ABROAD) for every 2022
    sector, and the level it came from."""
    w = d.pivot_table(index="sec", columns="cat", values="count", aggfunc="sum", fill_value=0)
    ecols = [c for c in w.columns if c.startswith("E")]
    tot = w[ecols].sum(1)
    unmatched10 = ~w.index.isin(g.sec_anm)
    levels = [("sector", lambda s: s, None), ("zona_rest", lambda s: s.str[:9], unmatched10),
              ("zona", lambda s: s.str[:9], None), ("parroquia_rest", lambda s: s.str[:6], unmatched10),
              ("parroquia", lambda s: s.str[:6], None), ("canton", lambda s: s.str[:4], None),
              ("province", lambda s: s.str[:2], None)]
    out = pd.DataFrame(index=g.sec_anm, columns=w.columns, dtype=float)
    lev = pd.Series("", index=g.sec_anm)
    todo = pd.Series(True, index=g.sec_anm)
    for name, key, mask in levels:
        src = w if mask is None else w[mask]
        agg = src.groupby(key(src.index.to_series())).sum()
        agg = agg[agg[ecols].sum(1) >= MIN_POP]
        k = key(pd.Series(g.sec_anm.to_numpy(), index=g.sec_anm.to_numpy())).where(todo.to_numpy())
        hit = k.isin(agg.index)
        if hit.any():
            rows = agg.loc[k[hit].to_numpy()]
            out.loc[hit.to_numpy()] = (rows.div(rows[ecols].sum(1), axis=0)).to_numpy()
            lev[hit.to_numpy()] = name
            todo &= ~hit.to_numpy()
    if todo.any():
        raise ValueError(f"{int(todo.sum())} sectors without any 2010 composition")
    return out.fillna(0.0), lev


def build(g: gpd.GeoDataFrame, gpop: pd.DataFrame | None = None):
    from pipeline.rake import grid_pop, migrant_counts, place_chunks, post_census_stock, rake_to_final
    d = read_2010()
    sh, lev = sector_shares(d, g)
    pop22 = g.set_index("sec_anm").pob_t
    ecols = [c for c in sh.columns if c.startswith("E")]
    S = sh[ecols].mul(pop22, axis=0)
    S.columns = [E[c] for c in ecols]
    S = S.T.groupby(level=0).sum().T                     # sector x {IND, AFRO, MUL, MONT, MEST, WHITE, UNK}
    par = pd.Series(g.parroquia.to_numpy(), index=g.sec_anm.to_numpy())
    if gpop is None:
        gpop = grid_pop(ISO3, g, id_col="sec_anm", urban=True)
    gp = gpop.groupby(par.reindex(gpop.index).to_numpy()).sum()
    # immigrants other than Venezuelans: placed like the 2010 foreign-born
    mig = migrant_counts(ISO3, exclude={"VEN"})
    fb = (sh["BORN_ABROAD"] * pop22)
    fb = fb / fb.sum()
    mig_tot = sum(mig.values())
    seed = S.groupby(par.reindex(S.index).to_numpy()).sum()
    fb_p = fb.groupby(par.reindex(fb.index).to_numpy()).sum()
    native = (gp["pop"] - fb_p.reindex(gp.index, fill_value=0.0) * mig_tot).clip(lower=0.0)
    tg = pd.read_csv(HERE / "national_targets.csv")
    tg["cat"] = tg.group_id.map(TARGET_CAT).where(~tg.group_id.str.startswith("ind."), "IND")
    cols = tg.dropna(subset=["cat"]).groupby("cat").share.sum()
    X = rake_to_final(seed, native.reindex(seed.index, fill_value=0.0), cols, gp["urban"].reindex(seed.index, fill_value=0.0),
                      post_census_stock(ISO3))
    F = (X / seed.reindex(columns=X.columns)).replace([np.inf, -np.inf], np.nan).fillna(0.0)
    C = S[X.columns] * F.reindex(par.reindex(S.index).to_numpy()).to_numpy()
    long = C.stack().rename("count").reset_index()
    long.columns = ["unit_id", "c", "count"]
    rows = [long[long.c != "IND"].assign(group_id=lambda x: x.c.map(LEAF))]
    # indigenous -> nationality / pueblo of the sector (unknown code 99 follows the known ones)
    ncols = [c for c in sh.columns if c.startswith("N") and c != "N99"]
    nm = sh[ncols]
    nm = nm.div(nm.sum(1).replace(0, np.nan), axis=0)
    ind = long[long.c == "IND"].set_index("unit_id")["count"]
    nl = nm.mul(ind.reindex(nm.index), axis=0).stack().rename("count").reset_index()
    nl.columns = ["unit_id", "n", "count"]
    leaf = nl.n.map(N)
    ama = nl.unit_id.str[:2].isin(AMAZON_PROV)
    leaf = leaf.where(leaf != "KICHWA", np.where(ama, "ind.kichwa.amazonian", "ind.kichwa.unspecified"))
    rows.append(pd.DataFrame({"unit_id": nl.unit_id, "group_id": leaf, "count": nl["count"]}))
    no_n = ind[nm.reindex(ind.index).sum(1) == 0]
    rows.append(pd.DataFrame({"unit_id": no_n.index, "group_id": "ind.kichwa.unspecified", "count": no_n.to_numpy()}))
    rows.append(place_chunks(fb, mig))
    counts = pd.concat([r[["unit_id", "group_id", "count"]] for r in rows], ignore_index=True)
    counts = counts[counts["count"] > 0].copy()
    isl = counts.group_id.isin(mig.keys())
    counts["basis"] = np.where(isl, "birthplace", "self_id")
    counts["confidence"] = np.where(isl, "medium", "high")
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    return counts, lev, gp


def run():
    from pipeline.build import AdapterResult
    g = sectors()
    counts, lev, gp = build(g)
    units = g.rename(columns={"sec_anm": "unit_id", "parroquia": "rescale_group"})[["unit_id", "rescale_group", "pob_t", "geometry"]].copy()
    units["name"] = units.unit_id
    units["admin_level"] = 4
    units["source_pop"] = units.pob_t
    units = units.drop(columns="pob_t")
    pw = g.set_index("sec_anm").pob_t
    meta = {"sources": ["INEC CPV 2010 person records aggregated by manzana (P16, P17, birthplace)",
                        "INEC 2022 anonymised census sectors (CapaSectores, population 2022)",
                        "Censo 2022 national shares (national_targets.csv)", "UN DESA 2024 migrant stock"],
            "unit_level": "2022 census sector (52,946), rescaled per parroquia (1,042)",
            "composition_level_pop2022": {k: round(float(v)) for k, v in pw.groupby(lev.reindex(pw.index).to_numpy()).sum().items()},
            "grid_pop": round(float(gp["pop"].sum()))}
    return AdapterResult(counts=counts, units=units, meta=meta)
