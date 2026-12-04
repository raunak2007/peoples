"""Morocco: languages used by commune (HCP RGPH 2014), fitted to the 2024 census shares.

Before (Dec 2026) Morocco was a Tier 4 country: `national_targets.csv` (RGPH 2024 languages used,
national) on the GREG homeland map, plus `relocate` circles (taxonomy/overlays/relocate_rest.csv)
that moved Shilha, Central Atlas Amazigh and Riffians towards the regions where the 2024 census
counts their speakers. Now:

- Units: communes and city arrondissements (HCP RGPH 2014 "Indicateurs communaux", 1,538 rows),
  on OpenStreetMap commune polygons (Kontur Boundaries 2023-06-28, ODbL), matched by name inside
  each province. Communes without a polygon match are pooled per province (the province polygon
  minus the matched communes).
- Composition of a commune: "langues locales utilisées" (non-exclusive, % of the population):
  Tachelhit -> mena.shilha, Tamazight -> mena.central_atlas_amazigh, Tarifit -> mena.riffian,
  Hassania -> mena.sahrawi, the rest -> mena.moroccan_arab. As before, the Amazigh variety used
  stands for identity (language, not self-identification; see NOTES.md).
- Totals: each Amazigh variety's and Hassania's commune shares are scaled linearly (Arabic is the
  residual) to the RGPH 2024 national shares in `national_targets.csv` and to the 2024
  regional rates published for the main regions (Tachelhit in Souss-Massa 63.2%, Guelmim-Oued Noun
  48.1%, Drâa-Tafilalet 25.8%, Marrakech-Safi 24.5%, Béni Mellal-Khénifra 14.4%; Tamazight in
  Drâa-Tafilalet 46.2%, Béni Mellal-Khénifra 27.4%, Fès-Meknès 10.3%; Tarifit in Oriental 31.1%,
  Tanger-Tétouan-Al Hoceima 7.8%), with each unit's 2014 population scaled to its province's 2025 grid population as its total
  (province = rescale group).
- Foreigners (0.4%, 148,152 in RGPH 2024): UN DESA 2024 origins (each origin's mix) scaled to that
  total, placed like the population.
- The southern regions mapped as Western Sahara (ESH) have no cells in Morocco's grid and get no
  counts.
"""
from __future__ import annotations

import re
import sys
import unicodedata
import difflib
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
RAW = ROOT / "data" / "raw" / "mar" / "fine"
ISO3, SOURCE_ID, YEAR = "MAR", "MAR_RGPH2014_commune", 2014
CAT = {"tach": "mena.shilha", "tamz": "mena.central_atlas_amazigh", "tarif": "mena.riffian", "hass": "mena.sahrawi",
       "arab": "mena.moroccan_arab"}
# RGPH 2024 regional rates (La Vie éco, 17 Dec 2024; same source as the relocate rows they replace)
REGION_2024 = {"tach": {"09": 0.632, "10": 0.481, "08": 0.258, "07": 0.245, "05": 0.144},
               "tamz": {"08": 0.462, "05": 0.274, "03": 0.103},
               "tarif": {"02": 0.311, "01": 0.078}}
STOP = {"de", "d", "du", "des", "la", "le", "el", "al", "province", "prefecture", "prefectures", "commune", "mun",
        "arrond", "arrondissement", "arrondissements", "caidat", "cercle"}
CSTOP = {"de", "d", "du", "des", "la", "le", "el", "al", "commune", "mun", "arrond", "arrondissement", "caidat"}


def _latin(s) -> str:
    s = s if isinstance(s, str) else ""
    s = "".join(ch for ch in s if ord(ch) < 0x2D30 and not ("؀" <= ch <= "ۿ"))   # drop Tifinagh, Arabic
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]+", " ", s.replace("’", " ").replace("'", " "))


def key(s, drop=STOP) -> str:
    t = [w for w in _latin(s).split() if w not in drop]
    k = "".join(t)
    for a, b in (("ou", "u"), ("ch", "c"), ("kh", "h"), ("gh", "g"), ("ee", "e"), ("y", "i"), ("q", "k"), ("ae", "a")):
        k = k.replace(a, b)
    return re.sub(r"(.)\1+", r"\1", k)


def read_hcp() -> pd.DataFrame:
    d = pd.read_excel(RAW / "rgph2014_indicateurs_communaux_individus.xlsx", "Indic.Ensemble", header=None, skiprows=3)
    d = d[[6, 7, 9, 47, 48, 49, 50]]
    d.columns = ["code", "name", "pop", "tach", "tamz", "tarif", "hass"]
    d = d[d.code.notna()].copy()
    d["code"] = d.code.astype(str)
    for c in ["pop", "tach", "tamz", "tarif", "hass"]:
        d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0.0)
    d["np"] = d.code.str.strip(".").str.count(r"\.") + 1
    return d


def leaves(d: pd.DataFrame) -> pd.DataFrame:
    """Communes, municipalities and arrondissements (np == 4, not the prefecture-of-arrondissements subtotals)."""
    x = d[(d.np == 4) & ~d.name.str.startswith("Préfecture")].copy()
    x["prov"] = x.code.str[:7]
    x["reg"] = x.code.str[:2]
    return x


def match(a: pd.DataFrame, b: pd.DataFrame, cutoff: float = 0.8) -> list[tuple]:
    sc = []
    for i, ka in a["key"].items():
        for j, kb in b["key"].items():
            if ka and kb:
                r = difflib.SequenceMatcher(None, ka, kb).ratio()
                sc.append((r, i, j))
    sc.sort(key=lambda x: -x[0])
    ui, uj, out = set(), set(), []
    for r, i, j in sc:
        if r < cutoff:
            break
        if i not in ui and j not in uj:
            ui.add(i); uj.add(j); out.append((i, j, r))
    return out


def units_and_rows(d: pd.DataFrame):
    K = gpd.read_file(RAW / "cod" / "k.gpkg")
    K["geometry"] = K.geometry.make_valid()
    P = K[K.admin_level == 5].copy()
    C = K[K.admin_level == 9].copy()
    rp = C[["geometry"]].copy()
    rp["geometry"] = C.geometry.representative_point()
    j = gpd.sjoin(rp, P[["name", "geometry"]].rename(columns={"name": "pname"}), predicate="within", how="left")
    C["pname"] = j[~j.index.duplicated()]["pname"]
    prov = d[d.np == 2].copy()
    prov["key"] = prov.name.str.replace(r"^(Province|Préfecture)\s*:\s*", "", regex=True).map(key)
    P["key"] = P.name.map(key)
    P.loc[P.name == "عمالة الرباط", "key"] = key("Rabat")
    pm = {prov.at[i, "code"][:7]: P.at[jj, "name"] for i, jj, r in match(prov, P, 0.7)}
    L = leaves(d)
    L["key"] = L.name.str.replace(r"\((Mun|Arrond)\.\)", "", regex=True).map(lambda x: key(x, CSTOP))
    C["key"] = C.name.map(lambda x: key(x, CSTOP))
    units, rows_of, info = [], {}, {"provinces_matched": len(pm), "provinces": int(len(prov))}
    nmatch = 0
    for pc, cl in L.groupby("prov"):
        pn = pm.get(pc)
        if pn is None:
            continue                 # ESH provinces or unmatched: no polygon, no grid cells
        cand = C[C.pname == pn]
        m = match(cl, cand)
        nmatch += len(m)
        used = []
        for i, jj, r in m:
            uid = cl.at[i, "code"].strip(".")
            units.append(dict(unit_id=uid, name=cl.at[i, "name"], geometry=cand.at[jj, "geometry"], prov=pc))
            rows_of[uid] = [i]
            used.append(cand.at[jj, "geometry"])
        rest = [i for i in cl.index if i not in {i for i, _, _ in m}]
        if rest:
            pg = P[P.name == pn].geometry.union_all()
            g = pg.difference(gpd.GeoSeries(used, crs=P.crs).union_all()) if used else pg
            if not g.is_empty:
                uid = f"{pc.strip('.')}~rest"
                units.append(dict(unit_id=uid, name=f"{pn} (communes without a polygon match)", geometry=g, prov=pc))
                rows_of[uid] = rest
    info["communes_matched"] = nmatch
    info["communes"] = int(len(L))
    U = gpd.GeoDataFrame(units, geometry="geometry", crs=K.crs).to_crs(4326)
    return U, rows_of, L, info


def run():
    from pipeline.build import AdapterResult
    from pipeline.rake import grid_pop, migrant_counts, place_chunks
    d = read_hcp()
    U, rows_of, L, info = units_and_rows(d)
    # composition of each unit (2014 people by category)
    L = L.copy()
    amz = L[["tach", "tamz", "tarif", "hass"]].sum(1)
    k = np.where(amz > 100, 100 / amz.replace(0, 1), 1.0)            # non-exclusive answers above 100%
    for c in ["tach", "tamz", "tarif", "hass"]:
        L[c] = L[c] * k / 100 * L["pop"]
    L["arab"] = L["pop"] - L[["tach", "tamz", "tarif", "hass"]].sum(1)
    seed = pd.DataFrame({u: L.loc[r, list(CAT)].sum() for u, r in rows_of.items()}).T
    gp = grid_pop(ISO3, U, id_col="unit_id").groupby(level=0).sum()
    # Unit totals: the 2014 population scaled to the grid per province (the rescale group, D-014).
    # OSM's arrondissement polygons do not follow HCP's (Marrakech-Médina holds 120k people in 2014
    # and 16k grid people inside its OSM polygon), so the grid per unit would mix city and suburb.
    prov = pd.Series({u: U.set_index("unit_id").at[u, "prov"] for u in seed.index})
    p14 = seed.sum(1)
    gprov = gp.reindex(seed.index, fill_value=0.0).groupby(prov).sum()
    gp = p14 * prov.map(gprov / p14.groupby(prov).sum()).fillna(0.0)
    rows = gp.reindex(seed.index, fill_value=0.0)
    w = rows / rows.sum()
    tg = pd.read_csv(HERE / "national_targets.csv").set_index("group_id").share
    mig = migrant_counts(ISO3)                     # UN DESA 2024 origins, scaled to the census's foreigners
    k_ = tg["unk.foreign_unspecified"] * float(rows.sum()) / sum(mig.values())
    mig = {g: v * k_ for g, v in mig.items()}
    mig_tot = sum(mig.values())
    native = rows - w * mig_tot
    inv = {v: k_ for k_, v in CAT.items()}
    cols = pd.Series({inv[g]: tg[g] for g in CAT.values()})
    # Speakers' shares are scaled linearly (Arabic is the residual): by region where RGPH 2024 publishes
    # the regional rate, by one factor for the rest of the country so the national share is met. (IPF
    # would keep odds ratios and take a regional decrease almost entirely out of the mixed city units:
    # Marrakech's arrondissements fell from 15-20% Tachelhit to 4-6%.)
    S = seed.div(seed.sum(1).replace(0, np.nan), axis=0).fillna(0.0)
    reg = pd.Series({u: U.set_index("unit_id").at[u, "prov"][:2] for u in S.index})
    N = native.reindex(S.index, fill_value=0.0)
    tot = float(N.sum())
    k = pd.DataFrame(1.0, index=S.index, columns=[c for c in CAT if c != "arab"])
    for c in k.columns:
        rates = REGION_2024.get(c, {})
        fixed = 0.0
        inr = reg.isin(list(rates))
        for r_, rate in rates.items():
            m = reg == r_
            have = float((S.loc[m, c] * N[m]).sum())
            k.loc[m, c] = rate * float(N[m].sum()) / have if have > 0 else 1.0
            fixed += rate * float(N[m].sum())
        have = float((S.loc[~inr, c] * N[~inr]).sum())
        k.loc[~inr, c] = max(0.0, cols[c] / cols.sum() * tot - fixed) / have if have > 0 else 1.0
    def shares(k):
        A = (S[k.columns] * k).clip(upper=1.0)
        over = A.sum(1)
        return A.div(over.where(over > 1, 1.0), axis=0)
    for _ in range(20):                 # caps at 100%: give the shortfall to the rest of the country
        A = shares(k)
        for c in k.columns:
            inr = reg.isin(list(REGION_2024.get(c, {})))
            got = float((A[c] * N).sum())
            rest = float((A.loc[~inr, c] * N[~inr]).sum())
            if rest > 0:
                k.loc[~inr, c] *= 1 + (cols[c] / cols.sum() * tot - got) / rest
    A = shares(k)
    A["arab"] = 1 - A.sum(1)
    X = A.mul(N, axis=0)
    long = X.stack().rename("count").reset_index()
    long.columns = ["unit_id", "c", "count"]
    long["group_id"] = long.c.map(CAT)
    counts = pd.concat([long[["unit_id", "group_id", "count"]], place_chunks(w, mig, quantum=20.0)], ignore_index=True)
    counts = counts[counts["count"] > 0].copy()
    isl = counts.group_id.isin(mig.keys())
    counts["basis"] = np.where(isl, "birthplace", "language")
    counts["confidence"] = np.where(isl, "medium", "medium")
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    U = U[U.unit_id.isin(seed.index)].copy()
    U["admin_level"] = 4
    U["rescale_group"] = U.prov.str.strip(".")
    U["source_pop"] = U.unit_id.map(seed.sum(1))
    meta = {"sources": ["HCP RGPH 2014 Indicateurs communaux - Individus (langues locales utilisées)",
                        "RGPH 2024 national and regional language shares", "Kontur Boundaries MA 2023-06-28 (OSM)"],
            "unit_level": "commune / arrondissement", **info, "grid_pop": round(float(gp.sum()))}
    return AdapterResult(counts=counts, units=U[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], meta=meta)
