"""United Kingdom: Census 2021 (England and Wales, Northern Ireland) and Scotland's Census 2022.

England and Wales: TS021 (19 categories) at Output Area. Each OA category is split into the
288 detailed categories of TS022 in proportion to the OA's MSOA (falling back to the local
authority, then the country, where the MSOA has none). The split categories are then mapped
to taxonomy leaves through crosswalk.csv (source codes "EW|<TS022 block>|<detail>").
Scotland: UV201 at 2022 Output Area (source codes "SC|<category>").
Northern Ireland: MS-B01 equivalent from the Flexible Table Builder at Data Zone ("NI|<category>").
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "gbr"
SOURCE_ID = "GBR"

TS021_TO_TS022 = {
    # TS021 category -> (TS022 block, detail names or None for "every other detail in the block")
    "Asian, Asian British or Asian Welsh: Bangladeshi": ("Asian, Asian British or Asian Welsh", ["Bangladeshi, British Bangladeshi"]),
    "Asian, Asian British or Asian Welsh: Chinese": ("Asian, Asian British or Asian Welsh", ["Chinese"]),
    "Asian, Asian British or Asian Welsh: Indian": ("Asian, Asian British or Asian Welsh", ["Indian or British Indian"]),
    "Asian, Asian British or Asian Welsh: Pakistani": ("Asian, Asian British or Asian Welsh", ["Pakistani or British Pakistani"]),
    "Asian, Asian British or Asian Welsh: Other Asian": ("Asian, Asian British or Asian Welsh", None),
    "Black, Black British, Black Welsh, Caribbean or African: African": ("Black, Black British, Black Welsh of African background", "ALL"),
    "Black, Black British, Black Welsh, Caribbean or African: Caribbean": ("Black, Black British, Black Welsh or Caribbean background", ["Caribbean"]),
    "Black, Black British, Black Welsh, Caribbean or African: Other Black": ("Black, Black British, Black Welsh or Caribbean background", None),
    "Mixed or Multiple ethnic groups: White and Asian": ("Mixed or Multiple ethnic groups", ["White and Asian (unspecified)"]),
    "Mixed or Multiple ethnic groups: White and Black African": ("Mixed or Multiple ethnic groups", ["White and Black African"]),
    "Mixed or Multiple ethnic groups: White and Black Caribbean": ("Mixed or Multiple ethnic groups", ["White and Black Caribbean"]),
    "Mixed or Multiple ethnic groups: Other Mixed or Multiple ethnic groups": ("Mixed or Multiple ethnic groups", None),
    "White: English, Welsh, Scottish, Northern Irish or British": ("White", ["English, Welsh, Scottish, Northern Irish or British"]),
    "White: Irish": ("White", ["Irish"]),
    "White: Gypsy or Irish Traveller": ("White", ["Gypsy or Irish Traveller"]),
    "White: Roma": ("White", ["Roma"]),
    "White: Other White": ("White", None),
    "Other ethnic group: Arab": ("Other ethnic group", ["Arab"]),
    "Other ethnic group: Any other ethnic group": ("Other ethnic group", None),
}
TS022_BLOCKS = ["Black, Black British, Black Welsh of African background", "Black, Black British, Black Welsh or Caribbean background",
                "Asian, Asian British or Asian Welsh", "Mixed or Multiple ethnic groups", "White", "Other ethnic group"]


WHITE_BRITISH = "White: English, Welsh, Scottish, Northern Irish or British"
# TS027 national identity columns, by position after the total: British only, English only,
# English and British, Welsh only, Welsh and British, other UK combination, Scottish only,
# Scottish and British, Northern Irish only, Northern Irish and British, Cornish only,
# Cornish and British, other UK combination.
IDENTITY_TO_GROUP = ["HOME", "nwe.english", "nwe.english", "nwe.welsh", "nwe.welsh", "HOME",
                     "nwe.scottish", "nwe.scottish", "nwe.british_unspecified", "nwe.british_unspecified",
                     "nwe.cornish", "nwe.cornish", "HOME"]


def split_white_british(wb: pd.DataFrame) -> pd.DataFrame:
    ni = pd.read_csv(RAW / "ts027" / "census2021-ts027-oa.csv", header=None, skiprows=1)
    ids = ni.iloc[:, 2].astype(str)
    uk = ni.iloc[:, 4:4 + len(IDENTITY_TO_GROUP)].to_numpy(dtype=float)   # col 3 is the total
    home = np.where(ids.str.startswith("W"), "nwe.welsh", "nwe.english")
    rows = []
    for j, g in enumerate(IDENTITY_TO_GROUP):
        rows.append(pd.DataFrame({"oa": ids, "group_id": np.where(g == "HOME", home, g), "w": uk[:, j]}))
    shares = pd.concat(rows, ignore_index=True).groupby(["oa", "group_id"], as_index=False)["w"].sum()
    shares["w"] = shares["w"] / shares.groupby("oa")["w"].transform("sum")
    shares = shares[shares["w"] > 0]
    out = wb.merge(shares, on="oa", how="left")
    # An output area with no UK-identity answers keeps its home nation.
    nohit = out["group_id"].isna()
    out.loc[nohit, "group_id"] = np.where(out.loc[nohit, "oa"].str.startswith("W"), "nwe.welsh", "nwe.english")
    out.loc[nohit, "w"] = 1.0
    out["count"] = out["n"] * out["w"]
    out["basis"] = "self_id"
    out["confidence"] = "medium"
    return out[["oa", "group_id", "count", "basis", "confidence"]]


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def _split_ts022_col(col: str):
    s = col.replace("Ethnic group (detailed): ", "")
    for b in TS022_BLOCKS:
        if s.startswith(b + ": "):
            return b, s[len(b) + 2:].strip()
    return None


def ts022_long(path: Path) -> pd.DataFrame:
    d = pd.read_csv(path)
    rows = []
    for col in d.columns[3:]:
        bd = _split_ts022_col(col)
        if bd:
            rows.append((col, *bd))
    meta = pd.DataFrame(rows, columns=["col", "block", "detail"])
    long = d.melt(id_vars=["geography code"], value_vars=list(meta.col), var_name="col", value_name="n").merge(meta, on="col")
    return long.rename(columns={"geography code": "geo"})[["geo", "block", "detail", "n"]]


def detail_sets(details: pd.DataFrame) -> pd.DataFrame:
    """Rows (ts021 category, block, detail) giving each TS021 category's TS022 details."""
    taken: dict[str, set] = {}
    for cat, (block, names) in TS021_TO_TS022.items():
        if isinstance(names, list):
            taken.setdefault(block, set()).update(names)
    out = []
    all_details = details[["block", "detail"]].drop_duplicates()
    for cat, (block, names) in TS021_TO_TS022.items():
        bd = all_details[all_details.block == block].detail
        if names == "ALL":
            sel = list(bd)
        elif names is None:
            sel = [x for x in bd if x not in taken.get(block, set())]
        else:
            sel = names
        out += [(cat, block, x) for x in sel]
    return pd.DataFrame(out, columns=["cat", "block", "detail"])


def england_wales(xw: pd.DataFrame) -> tuple[gpd.GeoDataFrame, pd.DataFrame]:
    oa = pd.read_csv(RAW / "ts021" / "census2021-ts021-oa.csv")
    cats = [c for c in oa.columns if c.replace("Ethnic group: ", "") in TS021_TO_TS022]
    long = oa.melt(id_vars=["geography code"], value_vars=cats, var_name="cat", value_name="n")
    long["cat"] = long["cat"].str.replace("Ethnic group: ", "", regex=False)
    long = long[long.n > 0].rename(columns={"geography code": "oa"})
    lk = pd.read_parquet(RAW / "oa21_lookup.parquet")[["OA21CD", "MSOA21CD", "LAD22CD"]].rename(columns={"OA21CD": "oa", "MSOA21CD": "msoa", "LAD22CD": "lad"})
    long = long.merge(lk, on="oa", how="left")
    # White British is one census category ("English, Welsh, Scottish, Northern Irish or British").
    # It is split by the output area's national identity (TS027), with "British only" and other
    # UK combinations assigned to the home nation (England -> English, Wales -> Welsh); D-032.
    wb_mask = long.cat == WHITE_BRITISH
    wb_rows = split_white_british(long[wb_mask][["oa", "n"]])
    long = long[~wb_mask]

    msoa = ts022_long(RAW / "ts022" / "census2021-ts022-msoa.csv")
    ltla = ts022_long(RAW / "ts022" / "census2021-ts022-ltla.csv")
    ctry = ts022_long(RAW / "ts022" / "census2021-ts022-ctry.csv")
    ds = detail_sets(msoa)

    def mix(t: pd.DataFrame) -> pd.DataFrame:
        """Per (area, TS021 category): share of each taxonomy group, via TS022 detail and the crosswalk."""
        s = ds.merge(t, on=["block", "detail"])
        s["tot"] = s.groupby(["geo", "cat"]).n.transform("sum")
        s = s[(s.tot > 0) & (s.n > 0)]
        s["source_code"] = "EW|" + s.block + "|" + s.detail
        m = s.merge(xw[["source_code", "group_id", "share", "basis", "confidence"]], on="source_code", how="left")
        missing = m[m.group_id.isna()].source_code.unique()
        if len(missing):
            raise ValueError(f"crosswalk.csv lacks {len(missing)} E&W codes, e.g. {list(missing[:5])}")
        m["w"] = m.n / m.tot * m.share
        m = m.groupby(["geo", "cat", "group_id"], as_index=False).agg(w=("w", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
        for c in ("geo", "cat", "group_id", "basis", "confidence"):
            m[c] = m[c].astype("category")
        return m

    mm, ml, mc = mix(msoa), mix(ltla), mix(ctry)
    have_m = set(zip(mm.geo.astype(str), mm.cat.astype(str))); have_l = set(zip(ml.geo.astype(str), ml.cat.astype(str)))
    long["lvl"] = [("msoa" if (m, c) in have_m else "lad" if (l, c) in have_l else "ctry")
                   for m, l, c in zip(long.msoa, long.lad, long.cat)]
    long["ctry"] = np.where(long.oa.str.startswith("W"), "W92000004", "E92000001")
    parts = []
    for lvl, geo, m in (("msoa", "msoa", mm), ("lad", "lad", ml), ("ctry", "ctry", mc)):
        sub = long[long.lvl == lvl][["oa", geo, "cat", "n"]].rename(columns={geo: "geo"})
        for c in ("geo", "cat"):
            sub[c] = sub[c].astype(str)
        mm2 = m.assign(geo=m.geo.astype(str), cat=m.cat.astype(str))
        j = sub.merge(mm2, on=["geo", "cat"])
        j["count"] = j.n * j.w
        parts.append(j[["oa", "group_id", "count", "basis", "confidence"]].astype({"group_id": str, "basis": str, "confidence": str}))
    parts.append(wb_rows)
    counts = pd.concat(parts, ignore_index=True).groupby(["oa", "group_id"], as_index=False).agg(
        count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
    counts = counts.rename(columns={"oa": "unit_id"})
    pop = oa.set_index("geography code")["Ethnic group: Total: All usual residents"]
    units = gpd.read_parquet(RAW / "oa21_bgc.parquet").rename(columns={"OA21CD": "unit_id"})
    units["rescale_group"] = units.unit_id.map(lk.set_index("oa")["lad"])
    units["name"] = units.unit_id
    units["admin_level"] = 5
    units["source_pop"] = units.unit_id.map(pop).fillna(0)
    counts["year"] = 2021
    return units, counts


def scotland(xw: pd.DataFrame) -> tuple[gpd.GeoDataFrame, pd.DataFrame]:
    f = RAW / "sct" / "data" / "UV201 - Ethnic group.csv"
    d = pd.read_csv(f, skiprows=4, na_values=["-"], dtype={0: str}).rename(columns={"Unnamed: 0": "oa"})
    d = d[d.oa.astype(str).str.match(r"^S\d{8}$", na=False)].fillna(0)
    cats = [c for c in d.columns if c not in ("oa", "All People") and ": Total" not in c and c != "White: Total"]
    long = d.melt(id_vars=["oa"], value_vars=cats, var_name="cat", value_name="count")
    long = long[long["count"] > 0]
    long["source_code"] = "SC|" + long.cat
    counts = long.merge(xw, on="source_code", how="left")
    missing = counts[counts.group_id.isna()].source_code.unique()
    if len(missing):
        raise ValueError(f"crosswalk.csv lacks Scotland codes {list(missing)}")
    counts["count"] = counts["count"] * counts["share"]
    counts = counts.rename(columns={"oa": "unit_id"})
    counts["year"] = 2022
    units = gpd.read_file(next((RAW / "sct" / "bound").rglob("*.shp"))).to_crs(4326)
    units = units.rename(columns={"code": "unit_id"})
    units["rescale_group"] = "S-" + units["council"].astype(str)
    units["name"] = units.unit_id
    units["admin_level"] = 5
    units["source_pop"] = units.unit_id.map(d.set_index("oa")["All People"]).fillna(0)
    return units[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], counts


def northern_ireland(xw: pd.DataFrame) -> tuple[gpd.GeoDataFrame, pd.DataFrame]:
    d = pd.read_csv(RAW / "nir" / "dz21_ethnic.csv")
    d.columns = ["unit_id", "name", "code", "cat", "count"]
    d = d[d["count"] > 0]
    d["source_code"] = "NI|" + d.cat
    counts = d.merge(xw, on="source_code", how="left")
    missing = counts[counts.group_id.isna()].source_code.unique()
    if len(missing):
        raise ValueError(f"crosswalk.csv lacks NI codes {list(missing)}")
    counts["count"] = counts["count"] * counts["share"]
    counts["year"] = 2021
    pop = d.groupby("unit_id")["count"].sum()
    units = gpd.read_file(next((RAW / "nir" / "bound").rglob("*.geojson"))).to_crs(4326)
    units = units.rename(columns={"DZ2021_cd": "unit_id", "DZ2021_nm": "name"})
    units["rescale_group"] = units["LGD2014_cd"]
    units["admin_level"] = 5
    units["source_pop"] = units.unit_id.map(pop).fillna(0)
    return units[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], counts


def run():
    from pipeline.build import AdapterResult
    xw = crosswalk()
    parts = [england_wales(xw), scotland(xw), northern_ireland(xw)]
    units = gpd.GeoDataFrame(pd.concat([p[0][["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]] for p in parts], ignore_index=True), crs=4326)
    counts = pd.concat([p[1] for p in parts], ignore_index=True)
    counts["source_id"] = SOURCE_ID
    counts = counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]]
    return AdapterResult(counts=counts, units=units, meta={"sources": ["ONS TS021/TS022 (2021)", "NRS UV201 (2022)", "NISRA DZ ethnic group (2021)"]})


def source_codes() -> list[tuple[str, str]]:
    """Every source code the crosswalk must cover, with an example label (for writing crosswalk.csv)."""
    msoa = ts022_long(RAW / "ts022" / "census2021-ts022-msoa.csv")
    codes = [(f"EW|{b}|{d}", d) for b, d in msoa[["block", "detail"]].drop_duplicates().itertuples(index=False)]
    sc = pd.read_csv(RAW / "sct" / "data" / "UV201 - Ethnic group.csv", skiprows=4, nrows=1)
    codes += [(f"SC|{c}", c) for c in sc.columns if c not in ("Unnamed: 0", "All People") and ": Total" not in c and c != "White: Total"]
    ni = pd.read_csv(RAW / "nir" / "dz21_ethnic.csv")
    codes += [(f"NI|{c}", c) for c in ni.iloc[:, 3].unique()]
    return codes
