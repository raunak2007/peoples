"""Vietnam: 2019 Population and Housing Census, completed results, Table 2.

Table 2 "Population by ethnic group, urban/rural, sex, socio-economic region and province/city"
(54 ethnic groups + foreigners + not determined) for the 63 provinces as of 1 April 2019.
The table is extracted from the GSO PDF (parse_table2.py); every row and every province is
checked against its printed total.

Units: the 63 pre-2025 provinces. Province polygons are the geoBoundaries VNM ADM2 districts
(OCHA/Government of Viet Nam, 2020) dissolved by province. A district's province is found by
its name in the census Table 1 district list; ambiguous or unlisted names fall back to the
geoBoundaries ADM1 polygon (2008) the district overlaps most. Counts are placed inside each
province by GREG homelands (pipeline.model_tier4.model_regions, DECISIONS D-020).
"""
from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "vnm"
PDF = RAW / "Ket-qua-toan-bo-Tong-dieu-tra-dan-so-va-nha-o-2019.pdf"
ISO3 = "VNM"
SOURCE_ID = "VNM"
YEAR = 2019

# Table 2 province label -> ISO 3166-2 (geoBoundaries shapeISO)
PROVINCES = {
    "Hà Nội": "VN-HN", "Hà Giang": "VN-03", "Cao Bằng": "VN-04", "Bắc Kạn": "VN-53", "Tuyên Quang": "VN-07",
    "Lào Cai": "VN-02", "Điện Biên": "VN-71", "Lai Châu": "VN-01", "Sơn La": "VN-05", "Yên Bái": "VN-06",
    "Hoà Bình": "VN-14", "Thái Nguyên": "VN-69", "Lạng Sơn": "VN-09", "Quảng Ninh": "VN-13", "Bắc Giang": "VN-54",
    "Phú Thọ": "VN-68", "Vĩnh Phúc": "VN-70", "Bắc Ninh": "VN-56", "Hải Dương": "VN-61", "Hải Phòng": "VN-HP",
    "Hưng Yên": "VN-66", "Thái Bình": "VN-20", "Hà Nam": "VN-63", "Nam Định": "VN-67", "Ninh Bình": "VN-18",
    "Thanh Hoá": "VN-21", "Nghệ An": "VN-22", "Hà Tĩnh": "VN-23", "Quảng Bình": "VN-24", "Quảng Trị": "VN-25",
    "Thừa Thiên Huế": "VN-26", "Đà Nẵng": "VN-DN", "Quảng Nam": "VN-27", "Quảng Ngãi": "VN-29", "Bình Định": "VN-31",
    "Phú Yên": "VN-32", "Khánh Hoà": "VN-34", "Ninh Thuận": "VN-36", "Bình Thuận": "VN-40", "Kon Tum": "VN-28",
    "Gia Lai": "VN-30", "Đắk Lắk": "VN-33", "Đắk Nông": "VN-72", "Lâm Đồng": "VN-35", "Bình Phước": "VN-58",
    "Tây Ninh": "VN-37", "Bình Dương": "VN-57", "Đồng Nai": "VN-39", "Bà Rịa - Vũng Tàu": "VN-43",
    "TP. Hồ Chí Minh": "VN-SG", "Long An": "VN-41", "Tiền Giang": "VN-46", "Bến Tre": "VN-50", "Trà Vinh": "VN-51",
    "Vĩnh Long": "VN-49", "Đồng Tháp": "VN-45", "An Giang": "VN-44", "Kiên Giang": "VN-47", "Cần Thơ": "VN-CT",
    "Hậu Giang": "VN-73", "Sóc Trăng": "VN-52", "Bạc Liêu": "VN-55", "Cà Mau": "VN-59",
}


def _parser():
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    import parse_table2
    return parse_table2


def fold(s: str) -> str:
    s = s.replace("Đ", "D").replace("đ", "d")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    s = re.sub(r"^(huyen|quan|thi xa|thanh pho|tp\.?)\s+", "", s.strip().lower())
    return re.sub(r"[\s\-–]+", " ", s).strip()


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def read_table() -> pd.DataFrame:
    xw = crosswalk()
    t = _parser().parse(PDF, list(xw.source_code))
    rows = []
    for unit, d in t.items():
        if unit in PROVINCES:
            rows += [(PROVINCES[unit], g, n) for g, n in d.items()]
    out = pd.DataFrame(rows, columns=["unit_id", "source_code", "n"])
    if out.unit_id.nunique() != 63:
        raise ValueError(f"expected 63 provinces, got {out.unit_id.nunique()}")
    nat = sum(t["TOÀN QUỐC - ENTIRE COUNTRY"].values())
    if out.n.sum() != nat:
        raise ValueError(f"provinces sum {out.n.sum()} != national {nat}")
    return out


def provinces() -> tuple[gpd.GeoDataFrame, dict]:
    adm1 = gpd.read_file(RAW / "geoBoundaries-VNM-ADM1.geojson").to_crs(3405)
    adm1["geometry"] = adm1.geometry.make_valid()
    adm1 = adm1.dissolve(by="shapeISO").reset_index()[["shapeISO", "geometry"]]  # Côn Đảo joins Bà Rịa-Vũng Tàu
    d = gpd.read_file(RAW / "geoBoundaries-VNM-ADM2.geojson").to_crs(3405)
    d["geometry"] = d.geometry.make_valid()
    ov = gpd.overlay(d[["shapeID", "geometry"]], adm1, how="intersection", keep_geom_type=True)
    ov["a"] = ov.area
    area = ov.pivot_table(index="shapeID", columns="shapeISO", values="a", aggfunc="sum", fill_value=0.0)
    # census district names by province
    fold_prov = {fold(k): v for k, v in PROVINCES.items()}
    fold_prov.update({"ho chi minh": "VN-SG", "ba ria vung tau": "VN-43"})
    cand: dict[str, set] = {}
    for prov, ds in _parser().table1_districts(PDF).items():
        code = fold_prov.get(fold(prov))
        if code is None:
            continue
        for x in ds:
            cand.setdefault(fold(x), set()).add(code)
    how = {"name_unique": 0, "name_ambiguous": 0, "overlap_only": 0, "name_overruled_overlap": 0}
    assign = {}
    for sid, name in zip(d.shapeID, d.shapeName):
        row = area.loc[sid] if sid in area.index else None
        c = cand.get(fold(name), set())
        best_overlap = row.idxmax() if row is not None and row.max() > 0 else None
        if len(c) == 1:
            assign[sid] = next(iter(c)); how["name_unique"] += 1
            if best_overlap is not None and best_overlap != assign[sid]:
                how["name_overruled_overlap"] += 1
        elif len(c) > 1 and row is not None and row.reindex(list(c)).fillna(0).max() > 0:
            assign[sid] = row.reindex(list(c)).fillna(0).idxmax(); how["name_ambiguous"] += 1
        else:
            if best_overlap is None:
                best_overlap = adm1.iloc[adm1.distance(d.loc[d.shapeID == sid].geometry.iloc[0]).argmin()].shapeISO
            assign[sid] = best_overlap; how["overlap_only"] += 1
    d["unit_id"] = d.shapeID.map(assign)
    u = d.dissolve(by="unit_id").reset_index()[["unit_id", "geometry"]].to_crs(4326)
    names = {v: k for k, v in PROVINCES.items()}
    u["name"] = u.unit_id.map(names)
    return u, how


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
    return counts, t.groupby("unit_id").n.sum()


def run():
    from pipeline.model_tier4 import model_regions
    counts, pop = build_counts()
    units, how = provinces()
    missing = sorted(set(pop.index) - set(units.unit_id))
    if missing:
        raise ValueError(f"provinces without polygons: {missing}")
    units["admin_level"] = 1
    units["source_pop"] = units.unit_id.map(pop)
    res = model_regions(ISO3, units[["unit_id", "name", "admin_level", "source_pop", "geometry"]], counts)
    res.meta.update({
        "sources": ["GSO Completed Results of the 2019 Viet Nam Population and Housing Census, Table 2"],
        "unit_level": "province (63, pre-2025)", "placement": "within-province by GREG homelands (D-020)",
        "boundaries": "geoBoundaries VNM ADM2 (OCHA 2020) dissolved by province", "district_assignment": how,
        "source_total": int(pop.sum()),
    })
    return res
