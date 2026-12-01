"""France (metropolitan): Recensement de la population 2022, birthplace proxy (Tier 3).

Two-level proxy (DECISIONS D-011):
- IRIS (base infracommunale, geography 1 Jan 2024): total population and immigrants
  (P22_POP, P22_POP_IMM). Non-immigrants are the residual French leaf (brief section 5).
- Immigrants by country of birth: TD_IMG1B_V1 (11 categories) for every territory of 50,000+
  inhabitants; each IRIS takes the mix of the smallest enclosing territory that has it (its
  commune or municipal arrondissement, EPCI, bassin de vie, unité urbaine, zone d'emploi, aire
  d'attraction, département, région; smallest by immigrant count).
- The grouped V1 categories ("Other EU", "Other Africa", ...) are split into the 47 categories of
  TD_IMG1B_V2 (territories of 500,000+) with the smallest enclosing territory that has V2.
- Each V2 country of birth gets that country's ethnic mix (pipeline.origin.origin_mix), written
  out as crosswalk.csv by `python3 sources/FRA/adapter.py crosswalk`. "Other EU" is split by
  Eurostat migr_pop3ctb (FR, 2022); the other "Other <continent>" remainders go to explicit
  unspecified leaves (rule 7).

Overseas departments are separate WorldPop countries (GLP, MTQ, GUF, REU, MYT) and are dropped.
INSEE "immigré" = born abroad as a foreigner, so French citizens born in Algeria (pieds-noirs)
are not immigrants and stay in the residual; no diaspora override is needed for them.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "fra"
ISO3 = "FRA"
SOURCE_ID = "FRA"
YEAR = 2022
MAJORITY = "nwe.french_people"
TINY = 0.1

# V1 (11 categories, 50k+) -> V2 codes (47 categories, 500k+)
V1_TO_V2 = {
    "02": ["01"], "03": ["02"], "04": ["03"],
    "05": ["05", "06", "07", "08", "09", "10"],
    "06": ["04", "11", "12", "13", "14"],
    "07": ["15"], "08": ["16"], "09": ["17"],
    "10": [f"{i:02d}" for i in range(18, 31)],
    "11": ["31"],
    "12": [f"{i:02d}" for i in range(32, 48)],
}
V2_ORIGIN = {
    "01": "PRT", "02": "ITA", "03": "ESP", "04": "GBR", "05": "DEU", "06": "BEL", "07": "POL", "08": "ROU",
    "09": "NLD", "10": "EU_OTHER", "11": "SRB", "12": "CHE", "13": "RUS", "14": None, "15": "DZA", "16": "MAR",
    "17": "TUN", "18": "SEN", "19": "CIV", "20": "CMR", "21": "MLI", "22": "COG", "23": "COD", "24": "MDG",
    "25": "MUS", "26": "COM", "27": "GIN", "28": "AGO", "29": "MRT", "30": None, "31": "TUR", "32": "CHN",
    "33": "VNM", "34": "KHM", "35": "LBN", "36": "LKA", "37": "IND", "38": "PAK", "39": "JPN", "40": None,
    "41": "HTI", "42": "BRA", "43": "USA", "44": "COL", "45": "CAN", "46": None, "47": "AUS",
}
# Remainder categories with no split source: explicit unspecified leaves (rule 7).
UNSPEC = {"14": "eeu.unspecified", "30": "unk.african_unspecified", "40": "unk.asian_unspecified",
          "46": "unk.foreign_unspecified"}
# Origins whose own build is not available yet (no data/stats/<ISO3>.json): a single leaf, or a
# cited national split. Regenerate crosswalk.csv once those countries are built.
FALLBACK = {
    "CHN": {"eas.han.unspecified": 1.0},
    "RUS": {"eeu.russian": 1.0},
    "USA": {"edn.american": 1.0},
    "CAN": {"edn.canadian": 1.0},
    # IBGE Censo 2022 national cor ou raça: pardo 45.3, branco 43.5, preto 10.2 (amarela/indígena omitted)
    "BRA": {"mix.pardo_bra": 0.453, "edn.branco_bra": 0.435, "afd.afro_brazilian": 0.102},
}
EU_ISO2_ISO3 = {"AT": "AUT", "BE": "BEL", "BG": "BGR", "CY": "CYP", "CZ": "CZE", "DE": "DEU", "DK": "DNK",
                "EE": "EST", "EL": "GRC", "ES": "ESP", "FI": "FIN", "HR": "HRV", "HU": "HUN", "IE": "IRL",
                "IT": "ITA", "LT": "LTU", "LU": "LUX", "LV": "LVA", "MT": "MLT", "NL": "NLD", "PL": "POL",
                "PT": "PRT", "RO": "ROU", "SE": "SWE", "SI": "SVN", "SK": "SVK"}
EU_LISTED = {"PT", "IT", "ES", "DE", "BE", "PL", "RO", "NL"}


def _csv(name: str, **kw) -> pd.DataFrame:
    return pd.read_csv(RAW / "x" / name, sep=";", **kw)


def v2_labels() -> dict[str, str]:
    m = _csv("meta_TD_IMG1B_V2_2022.csv", dtype=str)
    m = m[m.variable == "PNAI48_A"]
    return dict(zip(m.modalite, m.lib_modalite))


def mix_for(iso3: str) -> tuple[dict[str, float], str]:
    sys.path.insert(0, str(ROOT))
    from pipeline.origin import origin_mix
    m = origin_mix(iso3, destination=ISO3)
    if m:
        return m, f"origin_mix({iso3})"
    fb = FALLBACK[iso3]
    return {g: v / sum(fb.values()) for g, v in fb.items()}, f"fallback for {iso3} (no build yet)"


def eu_other_mix() -> tuple[dict[str, float], str]:
    d = json.loads((RAW / "eurostat_migr_pop3ctb_FR_2022.json").read_text())
    idx = d["dimension"]["c_birth"]["category"]["index"]
    n = {k: float(d["value"].get(str(i), 0) or 0) for k, i in idx.items()}
    w = {EU_ISO2_ISO3[k]: v for k, v in n.items() if k in EU_ISO2_ISO3 and k not in EU_LISTED and v > 0}
    tot = sum(w.values())
    out: dict[str, float] = {}
    for iso, v in w.items():
        m, _ = mix_for(iso)
        for g, s in m.items():
            out[g] = out.get(g, 0) + v / tot * s
    note = "Eurostat migr_pop3ctb FR 2022 split: " + ", ".join(f"{k} {v/tot:.2f}" for k, v in sorted(w.items(), key=lambda x: -x[1])[:6])
    return out, note


def write_crosswalk() -> None:
    labels = v2_labels()
    rows = []
    for code, org in V2_ORIGIN.items():
        src = f"FR|{code}"
        if org is None:
            rows.append([src, labels[code], UNSPEC[code], 1.0, "birthplace", "low",
                         "remainder category, no source splits it (rule 7)"])
            continue
        if org == "EU_OTHER":
            mix, note = eu_other_mix(); conf = "low"
        else:
            mix, note = mix_for(org); conf = "medium"
        items = sorted(mix.items(), key=lambda x: -x[1])
        shares = [round(s, 8) for _, s in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        for (g, _), s in zip(items, shares):
            rows.append([src, labels[code], g, s, "birthplace", conf, note])
    rows.append(["FR|RESIDUAL", "Non-immigrants (born in France, or French at birth)", MAJORITY, 1.0, "residual",
                 "medium", "brief section 5: majority residual"])
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def geo_lookup() -> pd.DataFrame:
    f = RAW / "x" / "table-appartenance-geo-communes-2024.xlsx"
    com = pd.read_excel(f, sheet_name="COM", skiprows=5, dtype=str, engine="calamine")
    com["PCOM"] = com["CODGEO"]
    arm = pd.read_excel(f, sheet_name="ARM", skiprows=5, dtype=str, engine="calamine").rename(columns={"COM": "PCOM"})
    return pd.concat([com, arm], ignore_index=True).set_index("CODGEO")


def table_mix(name: str, var: str) -> tuple[dict, pd.DataFrame]:
    """(NIVGEO, CODGEO) -> immigrant total; and long shares per category."""
    d = _csv(name, dtype={"CODGEO": str, var: str, "SEXE": str, "AGE4": str})
    d = d[(d.SEXE == "ENS") & (d.AGE4 == "ENS")]
    d["key"] = d.NIVGEO + "|" + d.CODGEO
    tot = d[d[var] == "ENS"].set_index("key")["NB"].to_dict()
    cats = d[d[var] != "ENS"][["key", var, "NB"]].rename(columns={var: "cat"})
    return tot, cats


LEVELS = [("COM", "COM"), ("COM", "PCOM"), ("EPCI", "EPCI"), ("BV2022", "BV2022"), ("UU2020", "UU2020"),
          ("ZE2020", "ZE2020"), ("AAV2020", "AAV2020"), ("DEP", "DEP"), ("REG", "REG")]


def choose_level(iris: pd.DataFrame, tot: dict) -> pd.Series:
    """Per IRIS the key of the smallest enclosing territory with a published mix."""
    best = pd.Series("METRODOM|1", index=iris.index)
    best_n = pd.Series(np.inf, index=iris.index)
    for niv, col in LEVELS:
        code = iris[col].fillna("")
        bad = (code == "") | (code == "ZZZZZZZZZ")
        if niv == "UU2020":
            bad |= code.str.endswith("000")
        if niv == "AAV2020":
            bad |= code == "000"
        key = niv + "|" + code
        n = key.map(tot).astype(float)
        n[bad] = np.nan
        take = n.notna() & (n < best_n)
        best[take] = key[take]
        best_n[take] = n[take]
    return best


def counts_and_units():
    iris = _csv("base-ic-evol-struct-pop-2022.CSV", dtype={"IRIS": str, "COM": str, "LAB_IRIS": str}, low_memory=False,
                usecols=["IRIS", "COM", "LAB_IRIS", "P22_POP", "P22_POP_IMM"])
    iris = iris[~iris.COM.str.startswith("97")].reset_index(drop=True)
    lk = geo_lookup()
    for c in ("PCOM", "EPCI", "BV2022", "UU2020", "ZE2020", "AAV2020", "DEP", "REG"):
        iris[c] = iris.COM.map(lk[c])
    if iris.DEP.isna().any():
        raise ValueError(f"IRIS communes missing from the 2024 lookup: {iris[iris.DEP.isna()].COM.unique()[:10]}")

    t1, c1 = table_mix("TD_IMG1B_V1_2022.csv", "PNAI12_A")
    t2, c2 = table_mix("TD_IMG1B_V2_2022.csv", "PNAI48_A")
    iris["k1"] = choose_level(iris, t1)
    iris["k2"] = choose_level(iris, t2)

    # V1 shares at k1
    c1 = c1[c1.key.isin(set(iris.k1))].copy()
    c1["s1"] = c1.NB / c1.groupby("key").NB.transform("sum")
    # V2 conditional shares within each V1 category, at k2 (national if the category is empty there)
    v2_to_v1 = {v2: v1 for v1, l in V1_TO_V2.items() for v2 in l}
    c2 = c2.copy()
    c2["v1"] = c2.cat.map(v2_to_v1)
    c2["den"] = c2.groupby(["key", "v1"]).NB.transform("sum")
    nat = c2[c2.key == "METRODOM|1"].set_index("cat")
    c2["s2"] = np.where(c2.den > 0, c2.NB / c2.den.where(c2.den > 0, 1), c2.cat.map(nat.NB / nat.den))
    c2 = c2[c2.key.isin(set(iris.k2))]

    a = iris[["IRIS", "k1", "k2", "P22_POP_IMM"]].merge(c1[["key", "cat", "s1"]].rename(columns={"key": "k1", "cat": "v1"}), on="k1")
    a = a[a.s1 > 0]
    a = a.merge(c2[["key", "v1", "cat", "s2"]].rename(columns={"key": "k2", "cat": "v2"}), on=["k2", "v1"])
    a["n"] = a.P22_POP_IMM * a.s1 * a.s2
    a = a[a.n > 0]
    a["source_code"] = "FR|" + a.v2
    res = iris[["IRIS"]].assign(n=(iris.P22_POP - iris.P22_POP_IMM).clip(lower=0), source_code="FR|RESIDUAL")
    long = pd.concat([a[["IRIS", "source_code", "n"]], res], ignore_index=True)

    xw = crosswalk()
    missing = set(long.source_code) - set(xw.source_code)
    if missing:
        raise ValueError(f"crosswalk.csv lacks {sorted(missing)}; run `python3 sources/FRA/adapter.py crosswalk`")
    xw = xw[["source_code", "group_id", "share", "basis", "confidence"]]
    long["DEP"] = long.IRIS.map(iris.set_index("IRIS").DEP)
    # Rows under TINY people (0.3% of the population in ~15M of ~18M rows) are pooled per EPCI and
    # group and given to the EPCI's IRIS with the most immigrants: group totals stay exact.
    epci = iris.set_index("IRIS").EPCI
    anchor = iris.sort_values("P22_POP_IMM").groupby("EPCI").IRIS.last()
    big, small = [], []
    for _, part in long.groupby("DEP"):   # by département, to bound memory
        m = part.merge(xw, on="source_code")
        m["count"] = m.n * m.share
        m = m.groupby(["IRIS", "group_id"], as_index=False).agg(
            count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
        sm = m["count"] < TINY
        big.append(m[~sm])
        small.append(m[sm].assign(EPCI=lambda d: d.IRIS.map(epci)).groupby(["EPCI", "group_id"], as_index=False).agg(
            count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first")))
    sm = pd.concat(small, ignore_index=True).groupby(["EPCI", "group_id"], as_index=False).agg(
        count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
    sm["IRIS"] = sm.EPCI.map(anchor)
    counts = pd.concat(big + [sm.drop(columns="EPCI")], ignore_index=True)
    counts = counts.groupby(["IRIS", "group_id"], as_index=False).agg(count=("count", "sum"), basis=("basis", "first"),
                                                                       confidence=("confidence", "first"))
    pooled = float(sm["count"].sum())
    counts = counts.rename(columns={"IRIS": "unit_id"})
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR

    shp = next(RAW.glob("iris/**/contours-iris.gpkg"))
    units = gpd.read_file(shp, columns=["code_iris", "nom_iris"]).to_crs(4326)
    # Aurseulles: the 2024 contours still carry the pre-merger code 14581, the census uses 14011.
    units["code_iris"] = units.code_iris.replace({"145810000": "140110000"})
    units = units.rename(columns={"code_iris": "unit_id", "nom_iris": "name"})
    units["admin_level"] = 5
    units["source_pop"] = units.unit_id.map(iris.set_index("IRIS").P22_POP).fillna(0)
    units["rescale_group"] = units.unit_id.map(iris.set_index("IRIS").EPCI).fillna("none")
    unmatched = sorted(set(iris.IRIS) - set(units.unit_id))
    lvl1 = iris.groupby(iris.k1.str.split("|").str[0]).P22_POP_IMM.sum()
    lvl2 = iris.groupby(iris.k2.str.split("|").str[0]).P22_POP_IMM.sum()
    meta = {"sources": ["INSEE RP2022 base infracommunale IRIS (immigrés)", "INSEE RP2022 TD_IMG1B_V1/V2",
                        "IGN Contours IRIS 2024", "Eurostat migr_pop3ctb (FR 2022)"],
            "unit_level": "IRIS", "units": int(len(iris)), "unmatched_units": unmatched,
            "immigrants": float(iris.P22_POP_IMM.sum()), "pooled_tiny_rows_pop": pooled, "population": float(iris.P22_POP.sum()),
            "mix_level_v1_share": {k: round(v / lvl1.sum(), 4) for k, v in lvl1.items()},
            "mix_level_v2_share": {k: round(v / lvl2.sum(), 4) for k, v in lvl2.items()}}
    return units[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], counts, meta


def run():
    from pipeline.build import AdapterResult
    units, counts, meta = counts_and_units()
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units, meta=meta)


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
