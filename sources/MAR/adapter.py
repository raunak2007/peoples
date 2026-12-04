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
ISO3, SOURCE_ID, YEAR = "MAR", "MAR_RGPH2024_commune", 2024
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


RAW24 = ROOT / "data" / "raw" / "mar" / "fine2024"
NAT14 = {"tach": 14.137401, "tamz": 7.946864, "tarif": 4.024121}    # RGPH 2014 national rates (used), file header row
ALIAS24 = {"medina": "tangermedina", "mgoga": "carfmgoga", "suani": "carfsuani"}   # Tanger arrondissements renamed


def _k24(s) -> str:
    return key(re.sub(r"\((Mun|Arrond)\.\)", "", s if isinstance(s, str) else ""), CSTOP).replace("rh", "g")


def read_2024(L: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """RGPH 2024 mother tongue by commune (Amazigh %, Arabic %; Arabic includes Hassaniya), matched to
    the 2014 leaves. The two files carry only Arabic and French names, no codes and no province:

    - the Amazigh and Arabic files are paired by (Arabic name, French name); for the 9 names that occur
      more than once, the pairing that makes Amazigh + Arabic closest to 100% is taken;
    - names are matched to the 2014 rows by a normalised key; where a key occurs several times (Oulad
      Aissa x3, Ait Ouallal, Tazarine ...), the assignment minimises the gap between the 2024 Amazigh
      share and the 2014 Amazigh share (the 2014 rows carry the province); the rest by fuzzy key
      (difflib ratio >= 0.75, greedy) plus three renamed Tanger arrondissements.
    Returns L's index -> amz, arb (percent), and match info."""
    from scipy.optimize import linear_sum_assignment
    am = pd.read_csv(RAW24 / "amazigh_pct_by_commune_2024.csv", encoding="utf-8-sig")
    ar = pd.read_csv(RAW24 / "arabic_pct_by_commune_2024.csv", encoding="utf-8-sig")
    am.columns, ar.columns = ["ar", "fr", "amz"], ["ar", "fr", "arb"]
    rows = []
    for (a, f), g1 in am.groupby(["ar", "fr"], sort=False):
        g2 = ar[(ar.ar == a) & (ar.fr == f)]
        x, y = g1.amz.to_numpy(float), g2.arb.to_numpy(float)
        if len(x) == 1 and len(y) == 1:
            rows.append((a, f, x[0], y[0]))
            continue
        i, j = linear_sum_assignment(np.nan_to_num(np.abs(x[:, None] + y[None, :] - 99.9), nan=0.0))
        rows += [(a, f, x[ii], y[jj]) for ii, jj in zip(i, j)]
    T = pd.DataFrame(rows, columns=["ar", "fr", "amz", "arb"])
    T = T[T.amz.notna() & T.arb.notna()].reset_index(drop=True)          # Sebta, Melilia: no values
    T["key"] = T.fr.map(_k24).replace(ALIAS24)
    L = L.copy()
    L["key"] = L.name.map(_k24)
    L["a14"] = (L.tach + L.tamz + L.tarif).clip(upper=100)
    match: dict = {}
    for k, gt in T.groupby("key"):
        gl = L[L.key == k]
        if len(gl):
            i, j = linear_sum_assignment(np.abs(gt.amz.to_numpy()[:, None] - gl.a14.to_numpy()[None, :]))
            match.update({gt.index[ii]: gl.index[jj] for ii, jj in zip(i, j)})
    rt = [i for i in T.index if i not in match]
    used = set(match.values())
    rl = [j for j in L.index if j not in used]
    sc = sorted(((difflib.SequenceMatcher(None, T.key[i], L.key[j]).ratio(), i, j) for i in rt for j in rl),
                key=lambda x: -x[0])
    ui, uj = set(), set()
    for r, i, j in sc:
        if r < 0.75:
            break
        if i not in ui and j not in uj:
            ui.add(i); uj.add(j); match[i] = j
    out = pd.DataFrame({"amz": T.amz[list(match)].to_numpy(), "arb": T.arb[list(match)].to_numpy()},
                       index=list(match.values()))
    un = L.loc[[j for j in L.index if j not in out.index]]
    info = {"rows_2024": int(len(T)), "matched_2024": int(len(out)), "unmatched_2014": un.name.tolist(),
            "unmatched_2014_pop": float(un["pop"].sum()), "pop_2014_matched_share": float(L.loc[out.index, "pop"].sum() / L["pop"].sum())}
    return out, info


def compose(L: pd.DataFrame, m24: pd.DataFrame) -> pd.DataFrame:
    """People per 2014 leaf (2014 population) by category: Amazigh from the 2024 mother-tongue share,
    split into varieties by the commune's 2014 'langues utilisées' shares (province, then region,
    then national shares where the commune had none); Hassaniya 2014 share (capped by the Arabic
    share); 'oth' = other mother tongues (100 - Amazigh - Arabic, mostly foreigners); Arabic the rest.
    Communes without a 2024 match keep their 2014 Amazigh share times their province's 2024/2014 ratio."""
    X = L.copy()
    V = ["tach", "tamz", "tarif"]
    X = X.join(m24)
    pw = X["pop"]
    prov_ratio = ((X.amz * pw).groupby(X.prov).sum() / (X[V].sum(1).clip(upper=100) * pw)[X.amz.notna()].groupby(X.prov).sum())
    A = (X.amz / 100).where(X.amz.notna(), X[V].sum(1).clip(upper=100) / 100 * X.prov.map(prov_ratio).fillna(1.0))
    O = ((100 - X.amz - X.arb).clip(lower=0) / 100).where(X.amz.notna(), np.nan)
    po = (O * pw).groupby(X.prov).sum() / pw.where(O.notna(), 0.0).groupby(X.prov).sum()
    O = O.fillna(X.prov.map(po)).fillna(0.0)
    A = A.clip(0, 1)
    O = np.minimum(O, 1 - A)
    P = X[V].clip(lower=0)
    W = P.mul(pw, axis=0)
    for lvl in ("prov", "reg", None):          # communes without 2014 Amazigh speakers: wider shares
        has = P.sum(1) > 0
        if lvl is None:
            fb = pd.DataFrame(np.tile((W.sum() / W.sum().sum()).to_numpy(), (len(P), 1)), index=P.index, columns=V)
        else:
            g = W.groupby(X[lvl]).transform("sum")
            fb = g.div(g.sum(1).replace(0, np.nan), axis=0).fillna(0.0)
        P = P.where(np.repeat(has.to_numpy()[:, None], len(V), axis=1), fb)
    P = P.div(P.sum(1).replace(0, np.nan), axis=0).fillna(1 / 3)
    hs = X[["tach", "tamz", "tarif", "hass"]].sum(1)
    H = X.hass * np.where(hs > 100, 100 / hs.replace(0, 1), 1.0) / 100
    H = np.minimum(H, 1 - A - O)
    out = pd.DataFrame({v: A * P[v] for v in V}, index=X.index)
    out["hass"] = H
    out["oth"] = O
    out["arab"] = 1 - out.sum(1)
    return out.mul(X["pop"], axis=0)


def run():
    from pipeline.build import AdapterResult
    from pipeline.rake import grid_pop, migrant_counts, place_chunks
    d = read_hcp()
    U, rows_of, L, info = units_and_rows(d)
    m24, info24 = read_2024(L)
    info.update({f"rgph2024_{k}": v for k, v in info24.items()})
    P = compose(L, m24)                                       # 2014 people by category, 2024 composition
    seed = pd.DataFrame({u: P.loc[r].sum() for u, r in rows_of.items()}).T
    gp = grid_pop(ISO3, U, id_col="unit_id").groupby(level=0).sum()
    # Unit totals: the 2014 population scaled to the grid per province (the rescale group, D-014).
    # OSM's arrondissement polygons do not follow HCP's (Marrakech-Médina holds 120k people in 2014
    # and 16k grid people inside its OSM polygon), so the grid per unit would mix city and suburb.
    Ui = U.set_index("unit_id")
    prov = pd.Series({u: Ui.at[u, "prov"] for u in seed.index})
    p14 = seed.sum(1)
    gprov = gp.reindex(seed.index, fill_value=0.0).groupby(prov).sum()
    rows = p14 * prov.map(gprov / p14.groupby(prov).sum()).fillna(0.0)
    S = seed.div(p14.replace(0, np.nan), axis=0).fillna(0.0)     # 2024 shares per unit
    tg = pd.read_csv(HERE / "national_targets.csv").set_index("group_id").share
    # Foreigners (RGPH 2024: 148,152, 0.40%): UN DESA 2024 origins scaled to that total, placed like
    # the commune's 'other mother tongue' speakers (0.45% nationally: mostly foreigners; Anfa 5.5%).
    mig = migrant_counts(ISO3)
    k_ = tg["unk.foreign_unspecified"] * float(rows.sum()) / sum(mig.values())
    mig = {g: v * k_ for g, v in mig.items()}
    mig_tot = sum(mig.values())
    wf = (S["oth"] * rows)
    wf = wf / wf.sum()
    fu = np.minimum(wf * mig_tot, 0.5 * rows)
    native = rows - fu
    # Amazigh vs Arabic: the 2024 commune share, as is. Varieties: IPF of the unit x variety table
    # (unit Amazigh totals fixed) to the RGPH 2024 split between varieties in the regions where the 2024
    # regional rates are published (a variety without a published rate there keeps its 2014 rate times
    # the national 2024/2014 change); elsewhere the 2014 split is kept. A national target for the rest of
    # the country was tried and dropped: it pushed Tamazight in Al Hoceima from 0.7% to 4.8%.
    V = ["tach", "tamz", "tarif"]
    reg = prov.str[:2]
    Sn = S[V + ["hass", "arab"]].copy()
    Sn["arab"] = Sn["arab"] + S["oth"]                          # other tongues not covered by foreigners
    Sn = Sn.div(Sn.sum(1).replace(0, np.nan), axis=0).fillna(0.0)
    Am = Sn[V].mul(native, axis=0)
    a_unit = Am.sum(1)
    A_nat = float(a_unit.sum())
    nat = {"tach": tg["mena.shilha"], "tamz": tg["mena.central_atlas_amazigh"], "tarif": tg["mena.riffian"]}
    q = {v: nat[v] / sum(nat.values()) for v in V}
    s14 = pd.DataFrame({v: (L[v] * L["pop"]).groupby(L.reg).sum() / L["pop"].groupby(L.reg).sum() for v in V})   # 2014 %
    targets = []                                                 # (unit mask, variety, people)
    for v in V:
        done = pd.Series(False, index=Am.index)
        fixed = 0.0
        for r_, rate in REGION_2024.get(v, {}).items():
            m = reg == r_
            used = {u: REGION_2024.get(u, {}).get(r_, float(s14.at[r_, u]) / 100 * nat[u] * 100 / NAT14[u]) for u in V}
            t = used[v] / sum(used.values()) * float(a_unit[m].sum())
            targets.append((m.to_numpy(), v, t)); done |= m; fixed += t
    M = Am.to_numpy().copy()
    vi = {v: i for i, v in enumerate(V)}
    at = a_unit.to_numpy()
    for _ in range(200):
        for um, v, t in targets:
            s = M[um, vi[v]].sum()
            if s > 0:
                M[um, vi[v]] *= t / s
        rs = M.sum(1)
        M *= np.divide(at, rs, out=np.zeros_like(rs), where=rs > 0)[:, None]
    X = pd.DataFrame(M, index=Am.index, columns=V)
    # Hassaniya: the 2014 share scaled linearly to the national target (Morocco proper), within Arabic.
    H = Sn["hass"] * native
    kh = tg["mena.sahrawi"] * float(rows.sum()) / float(H.sum()) if H.sum() > 0 else 0.0
    X["hass"] = np.minimum(H * kh, (Sn["hass"] + Sn["arab"]) * native)
    X["arab"] = (native - X.sum(1)).clip(lower=0)
    long = X.stack().rename("count").reset_index()
    long.columns = ["unit_id", "c", "count"]
    long["group_id"] = long.c.map(CAT)
    w = fu / fu.sum()
    counts = pd.concat([long[["unit_id", "group_id", "count"]], place_chunks(w, mig, quantum=20.0)], ignore_index=True)
    counts = counts[counts["count"] > 0].copy()
    isl = counts.group_id.isin(mig.keys())
    counts["basis"] = np.where(isl, "birthplace", "language")
    counts["confidence"] = "medium"
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    U = U[U.unit_id.isin(seed.index)].copy()
    U["admin_level"] = 4
    U["rescale_group"] = U.prov.str.strip(".")
    U["source_pop"] = U.unit_id.map(p14)
    tot = float(rows.sum())
    info["amazigh_mother_tongue_share"] = round(A_nat / tot, 4)
    info["variety_shares"] = {v: round(float(X[v].sum()) / tot, 4) for v in V}
    meta = {"sources": ["HCP RGPH 2024 mother tongue by commune (Amazigh %, Arabic %)",
                        "HCP RGPH 2014 Indicateurs communaux - Individus (langues locales utilisées), for the variety split",
                        "RGPH 2024 national and regional language-use rates (variety split)", "Kontur Boundaries MA 2023-06-28 (OSM)"],
            "unit_level": "commune / arrondissement", **info, "grid_pop": round(tot)}
    return AdapterResult(counts=counts, units=U[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], meta=meta)
