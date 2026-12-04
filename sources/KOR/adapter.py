"""South Korea: residents by 시군구 (and 일반구) from the MOIS local foreign-resident survey 2024.

Before (Dec 2026) Korea was a Tier 4 country: the homeland map's single Korean mix plus the UN DESA
2024 migrant stock spread over urban cells by the second-generation overlay. Now:

- Source: Ministry of the Interior and Safety, 「지방자치단체 외국인주민 현황」 2024 (reference date
  1 Nov 2024), KOSIS tables TX_11025_A001_A (시군구별 외국인주민 현황: 총인구, 외국인근로자, 결혼이민자,
  유학생, 외국국적동포, 기타외국인, 한국국적취득자, 외국인주민자녀) and TX_11025_A002_A (non-citizens by
  42 nationality categories), for 17 시도, 226 시군구 and the 일반구 of 15 cities.
- Units: the finest row of each area: 일반구 where a city has them (수원 4, 성남 3, 안양 2, 부천 3,
  안산 2, 고양 3, 용인 3, 청주 4, 천안 2, 전주 2, 포항 2, 창원 5), else the 시/군/자치구; Sejong as one
  unit. Boundaries: 행정동 polygons ver20241231 (vuski/admdongkor, from Statistics Korea SGIS; KOGL
  Type 1 / CC BY 4.0) dissolved by 시도 code and 시군구 name (KOSIS codes differ from the SGIS codes for
  areas changed since 2010: 미추홀구, 군위군, 청주, 창원, 여주, 당진).
- Composition of a unit:
  * non-citizens by nationality, each nationality mapped to its ethnic mix (pipeline.origin with the
    cited KOR diaspora overrides: Uzbek, Kazakh, Kyrgyz, US and Canadian nationals include
    Koryo-saram / Korean-Americans). 중국(한국계) (Joseonjok) -> Korean, not Han; 러시아(한국계)
    (Koryo-saram) -> Korean; 중국 -> Han; 러시아 -> Russia's own mix without Koreans; 대만 -> Taiwan's
    build (Hokkien, Hakka, mainlanders ...). Regional 'other' categories take a stated judgement mix of
    the main nationalities in that category (ORIGIN_SETS below);
  * naturalised citizens (한국국적취득자) and foreign residents' children (외국인주민자녀): ASSUMPTION:
    the unit's own non-citizen ethnic mix (they live where their parents' and spouses' communities
    live). Most of these children have one Korean parent; they are shown by the foreign parent's origin;
  * everyone else (총인구 minus 외국인주민): Korean (residual).
- Values under 5 are masked ('*') in KOSIS: taken as 2.
- Counts are 2024. Each 시도 is a rescale group (D-014): unit totals keep the register's split inside the
  시도 (the 2025 grid puts 44% fewer people than the register in Incheon Yeonsu-gu, i.e. Songdo, and
  20% fewer in Siheung), and only the 시도 total follows the grid.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
RAW = ROOT / "data" / "raw" / "kor" / "fine"
ISO3, SOURCE_ID, YEAR = "KOR", "KOR_MOIS_foreign_residents_2024", 2024
KOREAN = "eas.korean_people"
MASKED = 2.0

# Nationality column (KOSIS item code suffix after 15110AA2) -> origin weights. Single countries use
# pipeline.origin.origin_mix(ISO3, destination='KOR'). Keys starting with '=' are fixed leaves.
# Regional 'other' rows (기타) are judgement mixes of the main nationalities that MOJ statistics list
# in Korea outside the named ones (stated in NOTES.md); each takes those countries' own ethnic mixes.
ORIGIN_SETS = {
    "중국": {"=eas.han.unspecified": 1.0},
    "중국(한국계)": {f"={KOREAN}": 1.0},
    "대만": {"TWN": 1.0}, "일본": {"JPN": 1.0}, "몽골": {"MNG": 1.0},
    "베트남": {"VNM": 1.0}, "필리핀": {"PHL": 1.0}, "태국": {"THA": 1.0}, "인도네시아": {"IDN": 1.0},
    "캄보디아": {"KHM": 1.0}, "미얀마": {"MMR": 1.0}, "말레이시아": {"MYS": 1.0}, "라오스": {"LAO": 1.0},
    "동티모르": {"TLS": 1.0}, "동남아시아|기타": {"SGP": 0.6, "BRN": 0.4},
    "스리랑카": {"LKA": 1.0}, "파키스탄": {"PAK": 1.0}, "방글라데시": {"BGD": 1.0}, "네팔": {"NPL": 1.0},
    "서남아시아|기타": {"IND": 0.85, "AFG": 0.1, "BTN": 0.05},
    "우즈베키스탄": {"UZB": 1.0}, "카자흐스탄": {"KAZ": 1.0}, "키르기스탄": {"KGZ": 1.0},
    "중앙아시아|기타": {"TJK": 0.6, "TKM": 0.4},
    "아시아(기타)": {"TUR": 0.3, "IRN": 0.15, "AFG": 0.15, "YEM": 0.1, "SAU": 0.1, "SYR": 0.1, "JOR": 0.1},
    "미국": {"USA": 1.0}, "캐나다": {"CAN": 1.0},
    "러시아": {"RUS*": 1.0}, "러시아(한국계)": {f"={KOREAN}": 1.0}, "영국": {"GBR": 1.0},
    "유럽|기타": {"UKR": 0.2, "DEU": 0.15, "FRA": 0.15, "ITA": 0.08, "ESP": 0.06, "POL": 0.06, "NLD": 0.05,
                "IRL": 0.05, "BLR": 0.05, "MDA": 0.05, "ROU": 0.05, "SWE": 0.05},
    "오세아니아": {"AUS": 0.8, "NZL": 0.2},
    "중남미": {"BRA": 0.3, "MEX": 0.2, "ARG": 0.1, "PER": 0.1, "COL": 0.1, "PRY": 0.1, "CHL": 0.1},
    "아프리카": {"NGA": 0.2, "EGY": 0.15, "ZAF": 0.1, "GHA": 0.1, "KEN": 0.08, "UGA": 0.07, "ETH": 0.07,
              "MAR": 0.05, "CMR": 0.05, "SEN": 0.05, "SDN": 0.04, "TZA": 0.04},
    "기타": {"=unk.foreign_unspecified": 1.0},
}


def _num(v) -> float:
    if v is None or v == "-":
        return 0.0
    if isinstance(v, str):
        return MASKED if v.strip() == "*" else float(v.replace(",", "") or 0)
    return float(v)


def _code_name(s) -> tuple[str, str]:
    """'11101HJG3101011 장안구' -> ('3101011', '장안구'); '1110HJG31320A 여주시' -> ('31320A', '여주시')."""
    s = (s or "").strip()
    m = re.match(r"\S*HJG(\S+)\s+(.+)$", s)
    return (m.group(1), m.group(2).strip()) if m else ("", s)


def read_kosis(path: Path) -> tuple[pd.DataFrame, list[str]]:
    """Rows of a KOSIS 시군구 sheet: area records (level, codes, names) and the value columns.
    Header rows 1-3 name the items; column names are 'group|item' for nationality sub-items."""
    import openpyxl
    ws = openpyxl.load_workbook(path, data_only=True).worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    start = next(i for i, r in enumerate(rows) if r[0] and re.search(r"HJG00\s", str(r[0])))
    hdr = rows[1:start]                       # item, sub-item[, sex]
    cols, top = [], ""
    for j in range(3, len(rows[0])):
        t = hdr[0][j]
        if t:
            top = re.sub(r"^\S+\s+", "", str(t)).split(" (")[0]
        h2 = hdr[1][j] if len(hdr) > 1 else None
        sub = re.sub(r"^\S+\s+", "", str(h2)) if h2 and h2 != "소계" else ""
        sex = str(hdr[2][j]) if len(hdr) > 2 and hdr[2][j] else ""
        cols.append("|".join(x for x in (top, sub, sex) if x))
    recs, sido, sgg = [], ("", ""), ("", "")
    for r in rows[start:]:
        a, b, c = (r[0] or ""), (r[1] or ""), (r[2] or "")
        if a and "합계" in a:
            level, code, name = 0, "00", "합계"
        elif a:
            sido = _code_name(a); level, (code, name) = 1, sido
        elif b and b != "소계":
            sgg = _code_name(b); level, (code, name) = 2, sgg
        else:
            level, (code, name) = 3, _code_name(c)
        vals = [_num(v) for v in r[3:3 + len(cols)]]
        recs.append(dict(level=level, code=code, name=name, sido=sido[0][:2], sido_name=sido[1],
                         city=sgg[1] if level == 3 else "", **dict(zip(cols, vals))))
    return pd.DataFrame(recs), cols


def leaf_areas(d: pd.DataFrame) -> pd.DataFrame:
    """Finest areas: 일반구 rows, 시군구 rows without 일반구, 시도 rows without 시군구 (Sejong)."""
    keep = []
    for i, r in d.iterrows():
        if r.level == 3:
            keep.append(i)
        elif r.level == 2:
            nxt = d.level.get(i + 1)
            if nxt != 3:
                keep.append(i)
        elif r.level == 1:
            nxt = d.level.get(i + 1)
            if nxt not in (2, 3):
                keep.append(i)
    x = d.loc[keep].copy()
    x["key"] = np.where(x.level == 3, x.sido + ":" + x.city + x.name,
                        np.where(x.level == 1, x.sido + ":" + x.name, x.sido + ":" + x.name))
    return x


def boundaries() -> gpd.GeoDataFrame:
    """시군구 polygons dissolved from the 행정동 file (cached as a simplified GeoParquet)."""
    cache = RAW / "geo" / "sgg_ver20241231.parquet"
    if cache.exists():
        return gpd.read_parquet(cache)
    g = gpd.read_file(RAW / "geo" / "HangJeongDong_ver20241231.geojson")
    g["sido"] = g.adm_cd.str[:2].replace({"29": "27"})               # Sejong: SGIS 29, KOSIS 27
    g["sggnm"] = np.where(g.sido == "27", g.sidonm, g.sggnm)        # Sejong: one unit named as its 시도
    g["key"] = g.sido + ":" + g.sggnm.str.replace(" ", "")
    g["geometry"] = g.geometry.make_valid()
    s = g.dissolve("key", as_index=False)[["key", "geometry"]]
    s = s.to_crs(5179)
    s["geometry"] = s.geometry.simplify(20)
    s = s.to_crs(4326)
    s.to_parquet(cache)
    return s


def mixes() -> dict[str, dict[str, float]]:
    """Nationality column -> {leaf: share}."""
    from pipeline.origin import origin_mix
    out = {}
    for cat, spec in ORIGIN_SETS.items():
        m: dict[str, float] = {}
        tot = sum(spec.values())
        for o, w in spec.items():
            if o.startswith("="):
                mm = {o[1:]: 1.0}
            elif o == "RUS*":               # 러시아 without 러시아(한국계): Russia's own build, Koreans removed
                mm = {g: v for g, v in (origin_mix("RUS") or {}).items() if g != KOREAN}
            else:
                mm = origin_mix(o, destination=ISO3) or {"unk.foreign_unspecified": 1.0}
            s = sum(mm.values())
            for g, v in mm.items():
                m[g] = m.get(g, 0.0) + w / tot * v / s
        out[cat] = m
    return out


def run():
    from pipeline.build import AdapterResult
    st, _ = read_kosis(RAW / "01_KOR_status_by_sigungu_2024.xlsx")
    na, ncols = read_kosis(RAW / "02_KOR_nationality_by_sigungu_2024.xlsx")
    S, N = leaf_areas(st).set_index("key"), leaf_areas(na).set_index("key")
    # status table columns: 총인구|계, 합계|계 (all foreign residents), 한국국적을 가지지 않은 자|계, ...
    tot = S["총인구|C001 계"]
    fr = S["합계|C001 계"]
    noncit = S["한국국적을 가지지 않은 자|C001 계"]
    natz = S["한국국적을 취득한 자|C001 계"]
    kids = S["외국인주민자녀(출생)|C001 계"]
    # nationality columns: the named sub-items, or the region total where it has no sub-items
    nat_cols = {}
    for c in ncols:
        top, *rest = c.split("|")
        if top == "합계":
            continue
        key = rest[0] if rest else top
        if key == "기타" and top not in ("기타",):
            key = f"{top}|기타"
        nat_cols[c] = key
    subs = {c.split("|")[0] for c in ncols if "|" in c}
    nat_cols = {c: k for c, k in nat_cols.items() if "|" in c or c not in subs}   # drop region subtotals
    missing = set(ORIGIN_SETS) - set(nat_cols.values())
    if missing:
        raise ValueError(f"KOR: nationality columns not found: {sorted(missing)}")
    NN = N[list(nat_cols)].rename(columns=nat_cols).reindex(S.index).fillna(0.0)
    # masked cells and rounding: scale each area's nationality counts to its non-citizen total
    rs = NN.sum(1)
    NN = NN.mul(np.where(rs > 0, noncit / rs.where(rs > 0, 1), 0.0), axis=0)
    M = mixes()
    G = pd.DataFrame(0.0, index=NN.index, columns=sorted({g for m in M.values() for g in m}))
    for cat, m in M.items():
        for g, s in m.items():
            G[g] += NN[cat] * s
    share = G.div(G.sum(1).replace(0, np.nan), axis=0).fillna(0.0)
    Z = share.mul(natz + kids, axis=0)                     # naturalised + children: the area's own mix
    kor = (tot - fr).clip(lower=0)
    parts = []
    for X, basis, conf in ((G, "citizenship", "high"), (Z, "modelled", "low")):
        l = X.stack().rename("count").reset_index()
        l.columns = ["unit_id", "group_id", "count"]
        l["basis"], l["confidence"] = basis, conf
        parts.append(l[l["count"] > 0])
    parts.append(pd.DataFrame({"unit_id": kor.index, "group_id": KOREAN, "count": kor.to_numpy(),
                               "basis": "residual", "confidence": "high"}))
    counts = pd.concat(parts, ignore_index=True)
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    B = boundaries().set_index("key")
    miss = sorted(set(S.index) - set(B.index))
    if miss:
        raise ValueError(f"KOR: areas without a polygon: {miss}")
    extra = sorted(set(B.index) - set(S.index))
    U = gpd.GeoDataFrame({"unit_id": S.index, "name": (S.sido_name + " " + S.city + S["name"]).str.replace("  ", " "),
                          "admin_level": np.where(S.level == 3, 3, 2), "source_pop": tot.to_numpy(),
                          "rescale_group": S.sido.to_numpy()},
                         geometry=B.loc[S.index].geometry.to_numpy(), crs=4326)
    meta = {"sources": ["MOIS 지방자치단체 외국인주민 현황 2024 (KOSIS TX_11025_A001_A, TX_11025_A002_A)",
                        "admdongkor HangJeongDong ver20241231 (SGIS), dissolved to 시군구 / 일반구"],
            "unit_level": "시군구 / 일반구", "units": int(len(U)), "population_2024": float(tot.sum()),
            "foreign_residents": float(fr.sum()), "non_citizens": float(noncit.sum()),
            "naturalised": float(natz.sum()), "children": float(kids.sum()),
            "polygons_without_area": extra}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=U, meta=meta)
