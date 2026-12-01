"""China: 2020 census (Seventh National Population Census), population by province and nationality.

Source: China Population Census Yearbook 2020, table 1-4 "各地区分性别、民族的人口" (A0104.xls),
56 nationalities + "undetermined" + naturalised foreigners for the 31 mainland provinces.
Hong Kong, Macau and Taiwan are separate WorldPop countries and are not in the table.

Units: provinces. The geoBoundaries CHN ADM1 file is traced from a Wikimedia SVG and is too coarse
(borders off by kilometres), so province polygons are built by dissolving the geoBoundaries ADM3
county polygons (OpenStreetMap-derived) by the Natural Earth 10m admin-1 province each county
overlaps most. Counts are placed inside each province by GREG homelands
(pipeline.model_tier4.model_regions, DECISIONS D-020).
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "chn"
NE_ADM1 = ROOT / "data" / "raw" / "ne" / "ne_10m_admin_1_states_provinces.zip"
ISO3 = "CHN"
SOURCE_ID = "CHN"
YEAR = 2020

# Yearbook province label (spaces removed) -> ISO 3166-2 (Natural Earth iso_3166_2)
PROVINCES = {
    "北京": "CN-BJ", "天津": "CN-TJ", "河北": "CN-HE", "山西": "CN-SX", "内蒙古": "CN-NM",
    "辽宁": "CN-LN", "吉林": "CN-JL", "黑龙江": "CN-HL", "上海": "CN-SH", "江苏": "CN-JS",
    "浙江": "CN-ZJ", "安徽": "CN-AH", "福建": "CN-FJ", "江西": "CN-JX", "山东": "CN-SD",
    "河南": "CN-HA", "湖北": "CN-HB", "湖南": "CN-HN", "广东": "CN-GD", "广西": "CN-GX",
    "海南": "CN-HI", "重庆": "CN-CQ", "四川": "CN-SC", "贵州": "CN-GZ", "云南": "CN-YN",
    "西藏": "CN-XZ", "陕西": "CN-SN", "甘肃": "CN-GS", "青海": "CN-QH", "宁夏": "CN-NX",
    "新疆": "CN-XJ",
}


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def read_table() -> pd.DataFrame:
    """Long table: unit_id, source_code, n (both sexes). Checks every province sums to its total."""
    d = pd.read_excel(RAW / "A0104.xls", header=None)
    cols = {i: str(d.iloc[3, i]).replace(" ", "") for i in range(1, d.shape[1], 3)}
    assert cols[1] == "合计" and len(cols) == 59, cols
    rows = []
    for r in range(6, d.shape[0]):
        name = d.iloc[r, 0]
        if not isinstance(name, str):
            continue
        name = name.replace(" ", "").replace("　", "")
        if name == "全国":
            continue
        code = PROVINCES[name]
        total = int(d.iloc[r, 1])
        vals = {cols[i]: int(d.iloc[r, i]) for i in cols if i != 1}
        if sum(vals.values()) != total:
            raise ValueError(f"{name}: groups sum {sum(vals.values())} != total {total}")
        rows += [(code, k, v) for k, v in vals.items()]
    out = pd.DataFrame(rows, columns=["unit_id", "source_code", "n"])
    if out.unit_id.nunique() != 31:
        raise ValueError("expected 31 provinces")
    return out


def provinces() -> gpd.GeoDataFrame:
    ne = gpd.read_file(f"zip://{NE_ADM1}")
    hkmo = ne[ne.adm0_a3.isin(["HKG", "MAC", "TWN"])].to_crs(3857).union_all()
    ne = ne[(ne.adm0_a3 == "CHN") & ne.iso_3166_2.str.match(r"^CN-[A-Z]{2}$")][["iso_3166_2", "name_en", "geometry"]].to_crs(3857)
    c = gpd.read_file(RAW / "geoBoundaries-CHN-ADM3.geojson").to_crs(3857)
    c["geometry"] = c.geometry.make_valid()
    c = c[~c.representative_point().within(hkmo)]
    ov = gpd.overlay(c[["shapeID", "geometry"]], ne, how="intersection", keep_geom_type=True)
    ov["a"] = ov.area
    best = ov.sort_values("a").groupby("shapeID").tail(1).set_index("shapeID")["iso_3166_2"]
    c["unit_id"] = c.shapeID.map(best)
    # Counties with no overlap at all (offshore islets) take the nearest province.
    miss = c.unit_id.isna()
    if miss.any():
        near = gpd.sjoin_nearest(c[miss][["shapeID", "geometry"]], ne[["iso_3166_2", "geometry"]], how="left")
        c.loc[miss, "unit_id"] = near.drop_duplicates("shapeID").set_index("shapeID").loc[c[miss].shapeID, "iso_3166_2"].to_numpy()
    u = c.dissolve(by="unit_id").reset_index()[["unit_id", "geometry"]]
    u = u.merge(ne[["iso_3166_2", "name_en"]].rename(columns={"iso_3166_2": "unit_id", "name_en": "name"}), on="unit_id")
    return u.to_crs(4326)


def build_counts() -> tuple[pd.DataFrame, pd.Series]:
    t = read_table()
    xw = crosswalk()
    m = t.merge(xw, on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk lacks {sorted(m[m.group_id.isna()].source_code.unique())}")
    m["count"] = m.n * m.share
    m = m[m["count"] > 0]
    counts = m[["unit_id", "group_id", "count", "basis", "confidence"]].copy()
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    pop = t.groupby("unit_id").n.sum()
    return counts, pop



def run():
    import sys
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    from lean_regions import model_regions  # memory-lean copy of pipeline.model_tier4.model_regions
    counts, pop = build_counts()
    units = provinces()
    units["admin_level"] = 1
    units["source_pop"] = units.unit_id.map(pop)
    missing = sorted(set(pop.index) - set(units.unit_id))
    if missing:
        raise ValueError(f"provinces without polygons: {missing}")
    res = model_regions(ISO3, units[["unit_id", "name", "admin_level", "source_pop", "geometry"]], counts, block_rows=512)
    res.meta.update({
        "sources": ["NBS China Population Census Yearbook 2020, table 1-4 (A0104.xls)"],
        "unit_level": "province (31)", "placement": "within-province by GREG homelands (D-020)",
        "boundaries": "geoBoundaries CHN ADM3 (OSM) dissolved by Natural Earth 10m admin-1",
        "source_total": int(pop.sum()),
    })
    return res
