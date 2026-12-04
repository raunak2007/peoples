"""South Africa: Census 2011 population group and first language by ward (2016 ward boundaries).

Statistics South Africa's 2011 census counts, as re-aggregated to the 4,392 wards of 2016 by Code for
South Africa for Wazimap (tables `populationgroup` and `language`, geo_version 2016, from the
OpenUpSA/wazimap-za repository). Population group and first language are separate marginals per
ward; there is no ward cross-tab. Each ward's group x language table is estimated by iterative
proportional fitting (IPF) to the two ward marginals, seeded by a national P(language | group):

- Black African and White rows: the 2011 national distributions from Stats SA SuperWEB (as cited in
  Wikipedia, "Demographics of South Africa" / "Languages of South Africa"); the small remainder is
  spread as described in NOTES.md.
- Coloured and Indian or Asian rows: the language mix of wards where the group is at least 90% of
  the population (same census).
- Other: the national language distribution.

The fitted cells are mapped to leaves through crosswalk.csv (source code "<group>|<language>").
Units: geoBoundaries ZAF ADM4 (Municipal Demarcation Board wards, 4,392), matched on municipality
name and ward number. Madibeng's 41 wards carry no ward number in geoBoundaries and are merged
into one unit.
"""
from __future__ import annotations

import io
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "zaf"
SOURCE_ID = "ZAF"
YEAR = 2011

GROUPS = ["Black African", "Coloured", "Indian or Asian", "Other", "White"]
LANGS = ["Afrikaans", "English", "IsiNdebele", "IsiXhosa", "IsiZulu", "Not applicable", "Other", "Sepedi",
         "Sesotho", "Setswana", "SiSwati", "Sign language", "Tshivenda", "Xitsonga"]
AFRICAN = ["IsiNdebele", "IsiXhosa", "IsiZulu", "Sepedi", "Sesotho", "Setswana", "SiSwati", "Tshivenda", "Xitsonga"]
# 2011 national first language of Black Africans and Whites (Stats SA SuperWEB, Census 2011 community
# profiles, as quoted in Wikipedia). "Other 3.4%" for Black Africans and "other 5.9%" for Whites are
# spread over the residual codes as in NOTES.md.
SEED_BLACK = {"IsiZulu": .281, "IsiXhosa": .198, "Sepedi": .112, "Setswana": .097, "Sesotho": .093, "Xitsonga": .055,
              "SiSwati": .031, "Tshivenda": .029, "English": .028, "IsiNdebele": .026, "Afrikaans": .015,
              "Other": .016, "Not applicable": .011, "Sign language": .007}
SEED_WHITE = {"Afrikaans": .591, "English": .350, "Other": .030, "Not applicable": .015, "Sign language": .002,
              **{l: .012 / len(AFRICAN) for l in AFRICAN}}
MUNI_FIX = {"!Kheis": "Kheis", "Kai !Garib": "Kai Garib", "Madibeng": "Local Municipality of Madibeng",
            "Makhado-Thulamela": "Collins Chabane", "Maletswai/Gariep": "Walter Sisulu",
            "Mbombela/Umjindi": "Mbombela", "Tsolwana/Inkwanca/Lukanji": "Enoch Mgijima"}
PROV = {"WC": "WC", "EC": "EC", "NC": "NC", "FS": "FS", "KZN": "KZ", "NW": "NW", "GT": "GT", "MP": "MP", "LIM": "LI"}


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def _copy_table(name: str) -> pd.DataFrame:
    lines = (RAW / name).read_text().split("\n")
    i = next(k for k, l in enumerate(lines) if l.startswith("COPY"))
    j = lines.index("\\.", i)
    d = pd.read_csv(io.StringIO("\n".join(lines[i + 1:j])), sep="\t", header=None,
                    names=["lvl", "code", "cat", "n", "ver"], dtype={"code": str})
    d = d[(d.lvl == "ward") & (d.ver == 2016)]
    return d.pivot_table(index="code", columns="cat", values="n", aggfunc="sum").fillna(0)


def marginals() -> tuple[pd.DataFrame, pd.DataFrame]:
    pg = _copy_table("wazimap_populationgroup.sql").reindex(columns=GROUPS, fill_value=0)
    la = _copy_table("wazimap_language.sql").reindex(columns=LANGS, fill_value=0)
    la = la.reindex(pg.index).fillna(0)
    return pg, la


def seed(pg: pd.DataFrame, la: pd.DataFrame) -> np.ndarray:
    """P(language | group), rows GROUPS, columns LANGS."""
    s = np.zeros((len(GROUPS), len(LANGS)))
    s[GROUPS.index("Black African")] = [SEED_BLACK.get(l, 0) for l in LANGS]
    s[GROUPS.index("White")] = [SEED_WHITE.get(l, 0) for l in LANGS]
    share = pg.div(pg.sum(axis=1).replace(0, np.nan), axis=0)
    for g in ("Coloured", "Indian or Asian"):
        m = la[share[g] >= 0.9].sum()
        s[GROUPS.index(g)] = (m / m.sum()).values
    nat = la.sum()
    s[GROUPS.index("Other")] = (nat / nat.sum()).values
    s = np.maximum(s, 1e-4)
    return s / s.sum(axis=1, keepdims=True)


def ipf(pg: pd.DataFrame, la: pd.DataFrame, s: np.ndarray, iters: int = 200) -> np.ndarray:
    r = pg.values.astype(float)                                  # W x G
    c = la.values.astype(float)
    c = c * (r.sum(1) / np.where(c.sum(1) > 0, c.sum(1), 1))[:, None]   # language total = group total
    x = r[:, :, None] * s[None, :, :]                            # start: group count x P(lang|group)
    for _ in range(iters):
        cs = x.sum(1)
        x *= np.where(cs > 0, c / np.where(cs > 0, cs, 1), 0)[:, None, :]
        rs = x.sum(2)
        x *= np.where(rs > 0, r / np.where(rs > 0, rs, 1), 0)[:, :, None]
    return x


def units_table() -> gpd.GeoDataFrame:
    d = json.loads((RAW / "wazimap_geographies.json").read_text())
    geo = pd.DataFrame([x["fields"] for x in d if x["model"] == "wazimap.geography"])
    w = geo[(geo.geo_level == "ward") & (geo.version == "2016")].copy()
    muni = geo[(geo.geo_level == "municipality") & (geo.version == "2016")].set_index("geo_code").name
    w["gbm"] = w.parent_code.map(muni).replace(MUNI_FIX)
    w["wn"] = w.name.str.extract(r"Ward (\d+) \(")[0].astype(int)
    w["prov"] = w.parent_code.str.extract(r"^([A-Z]+)")[0].map(PROV)
    w["unit_id"] = np.where(w.parent_code == "NW372", "NW372", w.geo_code)

    g = gpd.read_file(RAW / "geoBoundaries-ZAF-ADM4.geojson")
    g["gbm"] = g.shapeName.str.replace(r"\s+\d+$", "", regex=True)
    g["wn"] = pd.to_numeric(g.shapeName.str.extract(r"\s(\d+)$")[0], errors="coerce")
    adm1 = gpd.read_file(RAW / "geoBoundaries-ZAF-ADM1.geojson")[["shapeISO", "geometry"]].rename(columns={"shapeISO": "prov"})
    # municipality names that occur in two provinces (Emalahleni MP312 / EC136): disambiguate by province
    dup = set(w.groupby("gbm").prov.nunique().loc[lambda s: s > 1].index)
    pts = g.copy()
    pts["geometry"] = g.representative_point()
    near = gpd.sjoin_nearest(pts.to_crs(3857), adm1.to_crs(3857), how="left")["prov"].groupby(level=0).first()
    g["prov"] = np.where(g.gbm.isin(dup), near.reindex(g.index), "")
    w["prov"] = np.where(w.gbm.isin(dup), w.prov, "")
    mad = g.gbm == "Local Municipality of Madibeng"
    g.loc[mad, "wn"] = -1
    w.loc[w.parent_code == "NW372", "wn"] = -1
    j = g.merge(w[["gbm", "wn", "prov", "unit_id", "parent_code"]].drop_duplicates(["gbm", "wn", "prov"]),
                on=["gbm", "wn", "prov"], how="left")
    if j.unit_id.isna().any():
        raise ValueError(f"unmatched geoBoundaries wards: {j[j.unit_id.isna()].shapeName.tolist()[:10]}")
    u = j.dissolve(by="unit_id", as_index=False, aggfunc={"shapeName": "first", "parent_code": "first"})
    u["name"] = np.where(u.unit_id == "NW372", "Madibeng (all wards)", u.shapeName)
    u["rescale_group"] = u.parent_code   # local municipality: keep the census split between wards (D-014)
    return u, w


# Census 2022 (city detail audit 2): population group by local municipality from Stats SA's dissemination app
# (census.statssa.gov.za; data/raw/zaf/fine/statssa_census2022_2011_popgroup_municipality.csv, 213 municipalities,
# the 2016 demarcation the wards use). Census 2022 has no published language or sub-municipal table, so each
# municipality's 2022 count of a population group is spread over its wards and first languages in proportion to
# the group's 2011 ward x language cells; a group absent from a municipality in 2011 follows the wards' 2011
# population and the national 2011 P(language | group).
CENSUS22 = RAW / "fine" / "statssa_census2022_2011_popgroup_municipality.csv"
GROUP22 = {"BLACK AFRICAN": "Black African", "COLOURED": "Coloured", "INDIAN/ASIAN": "Indian or Asian", "OTHER": "Other",
           "WHITE": "White"}


def refresh_2022(cells: pd.DataFrame, w: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Ward x (group|language) 2011 cells scaled to 2022 municipal group totals; returns (cells, ward population)."""
    d = pd.read_csv(CENSUS22)
    d = d[d.census == "Census 2022"]
    t = d.assign(g=d.group.map(GROUP22)).pivot_table(index="muniMdbc", columns="g", values="count", aggfunc="sum").fillna(0)
    muni = cells.index.map(w.set_index("geo_code").parent_code)
    out = cells.copy()
    for g in GROUPS:
        cols = [c for c in cells.columns if c.startswith(g + "|")]
        x = cells[cols]
        have = x.sum(axis=1).groupby(muni).transform("sum")
        target = pd.Series(muni.map(t[g]), index=cells.index).fillna(0)
        f = (target / have.where(have > 0)).fillna(0)
        out[cols] = x.mul(f, axis=0)
        # municipalities with 2022 people of the group but none in 2011: by ward population, national language mix
        miss = (have <= 0) & (target > 0)
        if miss.any():
            nat = x.sum() / x.to_numpy().sum()
            wp = cells.sum(axis=1)
            share = wp / wp.groupby(muni).transform("sum")
            out.loc[miss, cols] = np.outer((target * share)[miss], nat.to_numpy())
    return out, out.sum(axis=1)


def run():
    from pipeline.build import AdapterResult
    pg, la = marginals()
    s = seed(pg, la)
    x = ipf(pg, la, s)
    cells = pd.DataFrame(x.reshape(len(pg), -1), index=pg.index,
                         columns=[f"{g}|{l}" for g in GROUPS for l in LANGS])
    u, w = units_table()
    cells, pop = refresh_2022(cells, w)
    cells["unit_id"] = cells.index.map(w.set_index("geo_code").unit_id)
    long = cells.groupby("unit_id").sum().reset_index().melt(id_vars="unit_id", var_name="source_code", value_name="n")
    long = long[long.n > 1e-6]
    xw = crosswalk()
    m = long.merge(xw.drop(columns=["source_label", "note"]), on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk.csv lacks {m[m.group_id.isna()].source_code.unique()[:5]}")
    m["count"] = m.n * m.share
    counts = m.groupby(["unit_id", "group_id"], as_index=False).agg(
        count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    pop = pop.groupby(pop.index.map(w.set_index("geo_code").unit_id)).sum()
    u["source_pop"] = u.unit_id.map(pop).fillna(0)
    u["admin_level"] = 4
    units = u[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]].set_crs(4326, allow_override=True)
    seed_tab = pd.DataFrame(s, index=GROUPS, columns=LANGS).round(4)
    meta = {"sources": ["Stats SA Census 2011 via Wazimap (Code for South Africa), ward 2016", "geoBoundaries ZAF ADM4",
                        "Stats SA Census 2022 population group by local municipality (census.statssa.gov.za dissemination API)"],
            "municipal_totals": "Census 2022 population group; ward x language pattern inside each municipality from 2011",
            "units": int(len(units)), "source_persons": float(pg.values.sum()),
            "seed_p_lang_given_group": seed_tab.to_dict(orient="index")}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units, meta=meta)
