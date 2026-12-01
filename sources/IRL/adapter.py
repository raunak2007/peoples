"""Ireland: Census 2022 ethnic or cultural background by Small Area (SAPS Theme 2 Table 2), Tier 1.

SAPS gives 8 categories per Small Area (18,919 SAs, ~270 people): White Irish, White Irish
Traveller, Any other White, Black or Black Irish, Asian or Asian Irish, Other (Roma + Arab + other
incl. mixed), Not stated. The census form has 12 categories; CSO table F5066 (ethnicity x
citizenship, State) gives their counts by 26 citizenship groups.

Splitting the broad SAPS categories (rule 8, second source = same census):
for SA s and broad category b, the people are spread over (detailed ethnicity d in b, citizenship c)
with weight N[d, c] / N[all, C(c)] x cit_s[C(c)] (the expected count), where N is F5066, C(c) is the SAPS citizenship group of
c (Ireland, UK, Poland, India, other EU27, rest of world, not stated; SAPS Table 1) and cit_s the
SA's citizenship counts. So an SA with many Polish citizens gets more Polish "other White".
Each (d, c) pair maps to a leaf in crosswalk.csv: Roma, Traveller, Chinese and Arab directly;
"other White" by the citizenship country's European (white) groups; aggregates ("Other EU27",
"Rest of world", Irish citizens of other White background) to explicit unspecified leaves.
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
RAW = ROOT / "data" / "raw" / "irl"
ISO3 = "IRL"
SOURCE_ID = "IRL"
YEAR = 2022

BROAD = {"T2_2OW": ["Any other White background"],
         "T2_2BBI": ["Black or Black Irish - African", "Black or Black Irish - any other Black background"],
         "T2_2AAI": ["Asian or Asian Irish - Chinese", "Asian or Asian Irish - Indian/Pakistani/Bangladeshi",
                     "Asian or Asian Irish - any other Asian background"],
         "T2_2OTH": ["Roma", "Arab", "Other including mixed background"]}
DIRECT = {"T2_2WI": "nwe.irish", "T2_2WIT": "nwe.irish_traveller", "T2_2NS": "unk.unspecified"}
UK = "United Kingdom of Great Britain and Northern Ireland (the)"
CIT_GROUP = {"Ireland": "T2_1IEC", UK: "T2_1UKC", "Poland": "T2_1PLC", "India": "T2_1INC",
             "Croatia": "T2_1EUC", "France": "T2_1EUC", "Germany": "T2_1EUC", "Italy": "T2_1EUC", "Latvia": "T2_1EUC",
             "Lithuania": "T2_1EUC", "Romania": "T2_1EUC", "Spain": "T2_1EUC", "Other EU27 (2020)": "T2_1EUC",
             "Ukraine": "T2_1RWC", "Rest of Europe(1)": "T2_1RWC", "Africa": "T2_1RWC", "China": "T2_1RWC",
             "Other Asia(1)": "T2_1RWC", "Australia": "T2_1RWC", "United States of America (the)": "T2_1RWC",
             "Brazil": "T2_1RWC", "Other America(1)": "T2_1RWC", "Other countries": "T2_1RWC",
             "Multiple/Dual citizenship": "T2_1RWC", "No citizenship": "T2_1RWC", "Citizenship not stated": "T2_1NSC"}
CIT_ISO = {UK: "GBR", "Poland": "POL", "India": "IND", "Croatia": "HRV", "France": "FRA", "Germany": "DEU",
           "Italy": "ITA", "Latvia": "LVA", "Lithuania": "LTU", "Romania": "ROU", "Spain": "ESP", "Ukraine": "UKR",
           "China": "CHN", "Australia": "AUS", "United States of America (the)": "USA", "Brazil": "BRA"}
WHITE_L1 = ("nwe.", "seu.", "eeu.", "edn.")
WHITE_COUNTRY = {"USA": "edn.white_usa", "AUS": "edn.white_aus", "BRA": "edn.branco_bra"}


def origin(iso3: str) -> dict[str, float] | None:
    sys.path.insert(0, str(ROOT))
    from pipeline.origin import origin_mix
    return origin_mix(iso3, destination=ISO3)


def white_mix(iso3: str | None) -> tuple[dict[str, float], str]:
    if iso3 in WHITE_COUNTRY:
        return {WHITE_COUNTRY[iso3]: 1.0}, f"white population of {iso3}"
    m = origin(iso3) if iso3 else None
    if m:
        w = {g: v for g, v in m.items() if g.startswith(WHITE_L1)}
        if w:
            t = sum(w.values())
            return {g: v / t for g, v in w.items()}, f"European groups of origin_mix({iso3})"
    return {"nwe.european_unspecified": 1.0}, "citizenship does not identify an origin (rule 7)"


def leaf_mix(d: str, c: str) -> tuple[dict[str, float], str, str]:
    iso = CIT_ISO.get(c)
    if d == "Any other White background":
        m, note = white_mix(iso)
        return m, note, "medium" if iso else "low"
    if d == "Roma":
        return {"eeu.roma": 1.0}, "census category", "high"
    if d == "Arab":
        return {"mena.arab_unspecified": 1.0}, "census category", "high"
    if d == "Asian or Asian Irish - Chinese":
        return {"eas.han.unspecified": 1.0}, "census category (Han not split)", "high"
    if d == "Asian or Asian Irish - Indian/Pakistani/Bangladeshi":
        if iso == "IND":
            m = origin("IND")
            if m:
                return m, "Indian citizens: origin_mix(IND)", "medium"
            return {"sas.indian_unspecified": 1.0}, "Indian citizens", "medium"
        return {"sas.unspecified": 1.0}, "census category spans India, Pakistan, Bangladesh (rule 7)", "medium"
    if d == "Asian or Asian Irish - any other Asian background":
        return {"unk.asian_unspecified": 1.0}, "rule 7", "low"
    if d == "Black or Black Irish - African":
        return {"unk.african_unspecified": 1.0}, "no country split published at SA (rule 7)", "low"
    if d == "Black or Black Irish - any other Black background":
        if iso == "BRA":
            return {"afd.afro_brazilian": 1.0}, "Brazilian citizens", "medium"
        return {"unk.black_unspecified": 1.0}, "rule 7", "low"
    if d == "Other including mixed background":
        if iso == "BRA":
            return {"mix.pardo_bra": 1.0}, "Brazilian citizens (pardo)", "low"
        return {"mix.unspecified": 1.0}, "rule 7 / R11", "low"
    raise ValueError(d)


def f5066() -> pd.DataFrame:
    d = pd.read_csv(RAW / "cso_F5066.csv")
    return d.pivot_table(index="Ethnicity", columns="Citizenship", values="VALUE", aggfunc="sum")


def write_crosswalk() -> None:
    n = f5066()
    rows = []

    def add(src, label, mix, basis, conf, note):
        items = sorted(mix.items(), key=lambda x: -x[1])
        shares = [round(s, 8) for _, s in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        rows.extend([src, label, g, s, basis, conf, note] for (g, _), s in zip(items, shares))

    labels = {"T2_2WI": "White Irish", "T2_2WIT": "White Irish Traveller", "T2_2NS": "Not stated"}
    for code, leaf in DIRECT.items():
        add(f"IE|{code}", labels[code], {leaf: 1.0}, "self_id", "high" if code != "T2_2NS" else "low", "census category")
    for b, ds in BROAD.items():
        for d in ds:
            for c in CIT_GROUP:
                if n.at[d, c] > 0:
                    m, note, conf = leaf_mix(d, c)
                    add(f"IE|{d}|{c}", f"{d}; citizenship {c}", m, "self_id", conf, note)
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def run():
    from pipeline.build import AdapterResult
    cols = list(DIRECT) + list(BROAD) + sorted(set(CIT_GROUP.values())) + ["T2_2T"]
    s = pd.read_csv(RAW / "SAPS_2022_Small_Area_UR_171024.csv", encoding="latin-1", usecols=["GUID", "GEOGID"] + cols)
    shp = gpd.read_file(RAW / "sa2022_gen20m.geojson")
    s = s[s.GUID.isin(set(shp.SA_GUID_2022))].reset_index(drop=True)   # drops the State total row
    n = f5066()
    rows = [pd.DataFrame({"unit": s.GUID, "source_code": f"IE|{c}", "n": s[c]}) for c in DIRECT]
    cit = s[sorted(set(CIT_GROUP.values()))]
    for b, ds in BROAD.items():
        pairs = [(d, c) for d in ds for c in CIT_GROUP if n.at[d, c] > 0]
        allr = n.loc["All ethnic or cultural backgrounds"]
        grp_tot = {g: sum(allr[c2] for c2, g2 in CIT_GROUP.items() if g2 == g) for g in cit.columns}
        w = np.column_stack([n.at[d, c] / max(grp_tot[CIT_GROUP[c]], 1) * cit[CIT_GROUP[c]].to_numpy() for d, c in pairs])
        nat = np.array([n.at[d, c] for d, c in pairs], dtype=float)
        ws = w.sum(axis=1, keepdims=True)
        sh = np.where(ws > 0, w / np.where(ws > 0, ws, 1), nat / nat.sum())   # no citizenship data: national mix
        x = sh * s[b].to_numpy()[:, None]
        for j, (d, c) in enumerate(pairs):
            rows.append(pd.DataFrame({"unit": s.GUID, "source_code": f"IE|{d}|{c}", "n": x[:, j]}))
    long = pd.concat(rows, ignore_index=True)
    long = long[long.n > 0]
    xw = crosswalk()
    m = long.merge(xw[["source_code", "group_id", "share", "basis", "confidence"]], on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk.csv lacks {m[m.group_id.isna()].source_code.unique()[:5]}")
    m["count"] = m.n * m.share
    counts = m.groupby(["unit", "group_id"], as_index=False).agg(count=("count", "sum"), basis=("basis", "first"),
                                                                  confidence=("confidence", "first"))
    counts = counts.rename(columns={"unit": "unit_id"})
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    units = shp.to_crs(4326).rename(columns={"SA_GUID_2022": "unit_id", "SA_PUB2022": "name"})
    units["admin_level"] = 5
    units["source_pop"] = units.unit_id.map(s.set_index("GUID")["T2_2T"]).fillna(0)
    units["rescale_group"] = units["CSO_LEA"].astype(str)
    meta = {"sources": ["CSO Census 2022 SAPS Theme 2 Table 2 (Small Area)", "CSO F5066 ethnicity x citizenship (State)",
                        "Tailte Éireann CSO Small Areas 2022 generalised 20m"],
            "unit_level": "Small Area", "units": int(len(s)), "population": float(s["T2_2T"].sum())}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], meta=meta)


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
