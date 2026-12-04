"""Russia: 2020 All-Russian Population Census (held October-November 2021), Volume 5, table 1
"Национальный состав населения" (nationality) for each federal subject.

The Rosstat file Tom5_tab1_VPN-2020.xlsx (one sheet per subject) cannot be fetched from here
(rosstat.gov.ru: TLS chain from the Russian Trusted Root CA, connection resets). It was taken
from a mirror: a public GitHub repository that checked in the Internet Archive capture
(20250105165828) of https://rosstat.gov.ru/storage/mediabank/Tom5_tab1_VPN-2020.xlsx.
See source.yaml and NOTES.md.

Table layout: indent-1 rows are nationalities, indent-2 rows are sub-groups that the parent
row already includes. A parent's own count is parent minus its listed sub-groups, so every
person appears once. "Nationality not stated" (16.6 M, 11.3%) goes to unk.no_response
(MILESTONE_0 decision 6 default). Each sheet is checked: groups sum to "stated", stated plus
not-stated equals the total.

Units: 83 federal subjects (geoBoundaries RUS ADM1, OSM 2017). Arkhangelsk and Tyumen are read
from their "без АО" sheets so the autonomous okrugs are not counted twice. Crimea and
Sevastopol are not used: WorldPop places them in Ukraine's grid. Counts are placed inside each
subject by GREG homelands (pipeline.model_tier4.model_regions, DECISIONS D-020).
"""
from __future__ import annotations

import re
from pathlib import Path

import geopandas as gpd
import numpy as np
import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "rus"
XLSX = RAW / "Tom5_tab1_VPN-2020.xlsx"
ISO3 = "RUS"
SOURCE_ID = "RUS"
YEAR = 2021
NOT_STATED = "Лица, в переписных листах которых национальная принадлежность не указана"

SUBJECTS = {
    "Белгородская область": "RU-BEL", "Брянская область": "RU-BRY", "Владимирская область": "RU-VLA",
    "Воронежская область": "RU-VOR", "Ивановская область": "RU-IVA", "Калужская область": "RU-KLU",
    "Костромская область": "RU-KOS", "Курская область": "RU-KRS", "Липецкая область": "RU-LIP",
    "Московская область": "RU-MOS", "Орловская область": "RU-ORL", "Рязанская область": "RU-RYA",
    "Смоленская область": "RU-SMO", "Тамбовская область": "RU-TAM", "Тверская область": "RU-TVE",
    "Тульская область": "RU-TUL", "Ярославская область": "RU-YAR", "г. Москва": "RU-MOW",
    "Республика Карелия": "RU-KR", "Республика Коми": "RU-KO", "Архангельская область без АО": "RU-ARK",
    "Ненецкий автономный округ": "RU-NEN", "Вологодская область": "RU-VLG", "Калининградская область": "RU-KGD",
    "Ленинградская область": "RU-LEN", "Мурманская область": "RU-MUR", "Новгородская область": "RU-NGR",
    "Псковская область": "RU-PSK", "г. Санкт-Петербург": "RU-SPE", "Республика Адыгея": "RU-AD",
    "Республика Калмыкия": "RU-KL", "Краснодарский край": "RU-KDA", "Астраханская область": "RU-AST",
    "Волгоградская область": "RU-VGG", "Ростовская область": "RU-ROS", "Республика Дагестан": "RU-DA",
    "Республика Ингушетия": "RU-IN", "Кабардино-Балкарская Республика": "RU-KB", "Карачаево-Черкесская Республика": "RU-KC",
    "РСО-Алания": "RU-SE", "Чеченская Республика": "RU-CE", "Ставропольский край": "RU-STA",
    "Республика Башкортостан": "RU-BA", "Республика Марий Эл": "RU-ME", "Республика Мордовия": "RU-MO",
    "Республика Татарстан": "RU-TA", "Удмуртская Республика": "RU-UD", "Чувашская Республика": "RU-CU",
    "Пермский край": "RU-PER", "Кировская область": "RU-KIR", "Нижегородская область": "RU-NIZ",
    "Оренбургская область": "RU-ORE", "Пензенская область": "RU-PNZ", "Самарская область": "RU-SAM",
    "Саратовская область": "RU-SAR", "Ульяновская область": "RU-ULY", "Курганская область": "RU-KGN",
    "Свердловская область": "RU-SVE", "Тюменская область без АО": "RU-TYU", "ХМАО": "RU-KHM", "ЯНАО": "RU-YAN",
    "Челябинская область": "RU-CHE", "Республика Алтай": "RU-AL", "Республика Тыва": "RU-TY",
    "Республика Хакасия": "RU-KK", "Алтайский край": "RU-ALT", "Красноярский край": "RU-KYA",
    "Иркутская область": "RU-IRK", "Кемеровская область - Кузбасс": "RU-KEM", "Новосибирская область": "RU-NVS",
    "Омская область": "RU-OMS", "Томская область": "RU-TOM", "Республика Бурятия": "RU-BU",
    "Республика Саха (Якутия)": "RU-SA", "Забайкальский край": "RU-ZAB", "Камчатский край": "RU-KAM",
    "Приморский край": "RU-PRI", "Хабаровский край": "RU-KHA", "Амурская область": "RU-AMU",
    "Магаданская область": "RU-MAG", "Сахалинская область": "RU-SAK", "Еврейская автономная область": "RU-YEV",
    "Чукотский автономный округ": "RU-CHU",
}
NOT_USED = {
    "Российская Федерация": "national control total",
    "Архангельская область": "includes Nenets AO (read separately)",
    "Тюменская область": "includes Khanty-Mansi and Yamalo-Nenets AO (read separately)",
    "Республика Крым": "in Ukraine's WorldPop grid",
    "г. Севастополь": "in Ukraine's WorldPop grid",
}


def norm(label: str) -> str:
    s = re.sub(r"\s+", " ", str(label)).strip()
    if s.startswith("Крымские татары"):  # the national sheet lacks the opening parenthesis
        return "Крымские татары"
    return re.split(r"\s*\(", s)[0].strip()


def _num(v) -> int:
    return 0 if v in (None, "-", "–") else int(v)


def read_sheet(ws) -> tuple[list[tuple[str, int]], int]:
    """[(source_code, own count)] for one subject and its total population."""
    lc = 1 if str(ws.cell(7, 1).value).strip() == "Все население" else 2
    if str(ws.cell(7, lc).value).strip() != "Все население" or not str(ws.cell(8, lc).value).startswith("Указавшие"):
        raise ValueError(f"{ws.title}: unexpected layout")
    total, stated = _num(ws.cell(7, lc + 1).value), _num(ws.cell(8, lc + 1).value)
    rows: list[list] = []  # [code, count, indent]
    not_stated = None
    for r in range(9, ws.max_row + 1):
        a = ws.cell(r, lc).value
        if a is None:
            continue
        code = norm(a)
        v = _num(ws.cell(r, lc + 1).value)
        if code.startswith("Лица, в переписных"):
            not_stated = v
            continue
        if code.startswith("отказавшиеся"):  # refused: a subset of not stated
            continue
        rows.append([code, v, int(ws.cell(r, lc).alignment.indent or 0)])
    if not_stated is None:
        raise ValueError(f"{ws.title}: no not-stated row")
    top = sum(v for _, v, ind in rows if ind != 2)
    if top != stated or stated + not_stated != total:
        raise ValueError(f"{ws.title}: stated {stated}, groups {top}, not stated {not_stated}, total {total}")
    # parents include their sub-groups: keep the parent's own remainder
    parent = None
    for row in rows:
        if row[2] == 2:
            if parent is None:
                raise ValueError(f"{ws.title}: sub-group {row[0]} without parent")
            parent[1] -= row[1]
        else:
            parent = row
    if any(v < 0 for _, v, _ in rows):
        raise ValueError(f"{ws.title}: negative remainder")
    out = [(c, v) for c, v, _ in rows] + [(NOT_STATED, not_stated)]
    if sum(v for _, v in out) != total:
        raise ValueError(f"{ws.title}: rows do not sum to total")
    return out, total


def read_table() -> pd.DataFrame:
    wb = openpyxl.load_workbook(XLSX)
    extra = set(wb.sheetnames) - set(SUBJECTS) - set(NOT_USED)
    if extra:
        raise ValueError(f"unmapped sheets {extra}")
    rows = []
    for name, code in SUBJECTS.items():
        recs, _ = read_sheet(wb[name])
        rows += [(code, c, v) for c, v in recs if v > 0]
    return pd.DataFrame(rows, columns=["unit_id", "source_code", "n"])


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def build_counts() -> tuple[pd.DataFrame, pd.Series]:
    t = read_table()
    m = t.merge(crosswalk(), on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk lacks {sorted(m[m.group_id.isna()].source_code.unique())}")
    m["count"] = m.n * m.share
    counts = m[["unit_id", "group_id", "count", "basis", "confidence"]].copy()
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    return counts, t.groupby("unit_id").n.sum()


def subjects() -> gpd.GeoDataFrame:
    u = gpd.read_file(RAW / "geoBoundaries-RUS-ADM1.geojson")
    u = u.rename(columns={"shapeISO": "unit_id", "shapeName": "name"})[["unit_id", "name", "geometry"]]
    u["geometry"] = u.geometry.make_valid()
    return u.to_crs(4326)



def subject_mix() -> dict[str, dict[str, dict[str, float]]]:
    """subject -> top-level nationality -> {leaf: share}: each nationality split into its census
    sub-groups (Kryashens in Tatars, Andi peoples in Avars ...) with the subject's own table 1 counts,
    each sub-group through the crosswalk. '_RF' holds the national split (fallback)."""
    wb = openpyxl.load_workbook(XLSX)
    xw = crosswalk()
    leaf = {c: list(zip(g.group_id, g.share)) for c, g in xw.groupby("source_code")}
    out: dict[str, dict[str, dict[str, float]]] = {}
    for sheet, code in list(SUBJECTS.items()) + [("Российская Федерация", "_RF")]:
        ws = wb[sheet]
        lc = 1 if str(ws.cell(7, 1).value).strip() == "Все население" else 2
        par, comp = None, {}
        for r in range(9, ws.max_row + 1):
            a = ws.cell(r, lc).value
            if a is None:
                continue
            c = norm(a)
            if c.startswith("Лица, в переписных") or c.startswith("отказавшиеся"):
                continue
            v = _num(ws.cell(r, lc + 1).value)
            if int(ws.cell(r, lc).alignment.indent or 0) == 2:
                comp[par][c] = comp[par].get(c, 0) + v
                comp[par][par] -= v
            else:
                par = c
                comp[par] = {c: v}
        mix = {}
        for p, parts in comp.items():
            tot = sum(max(v, 0) for v in parts.values())
            m: dict[str, float] = {}
            for c, v in parts.items():
                for g, sh in leaf.get(c, []):
                    m[g] = m.get(g, 0.0) + (max(v, 0) / tot if tot > 0 else (1.0 if c == p else 0.0)) * sh
            if tot > 0:
                mix[p] = m
        out[code] = mix
    return out


OTHER_COLS = {"Другие": "Указавшие другие ответы о национальной принадлежности",
              "Нет национальности": "Нет национальной принадлежности"}


def municipal_counts(rows: pd.DataFrame) -> pd.DataFrame:
    """rows (census_rows) -> long counts (row index, group_id, count). Nationality columns are scaled
    to the row's 'stated' total (two-nationality answers are counted twice in the compilation);
    not stated = total - stated."""
    xw = crosswalk()
    mixes = subject_mix()
    nat = [c for c in rows.columns if c in set(xw.source_code)]
    cols = nat + list(OTHER_COLS)
    V = rows[cols].to_numpy(dtype=float).copy()
    stated = rows["Указали национальность"].to_numpy(dtype=float)
    s = V.sum(1)
    V *= np.divide(stated, s, out=np.zeros_like(s), where=s > 0)[:, None]
    ns = (rows["Всего"].to_numpy(dtype=float) - stated).clip(min=0)
    leafmap = {c: list(zip(g.group_id, g.share)) for c, g in xw.groupby("source_code")}
    out = []
    for subj, idx in rows.groupby("subj").groups.items():
        pos = rows.index.get_indexer(idx)
        mx = mixes.get(subj, {})
        for j, c in enumerate(cols):
            v = V[pos, j]
            if not (v > 0).any():
                continue
            code = OTHER_COLS.get(c, c)
            m = mx.get(code) or mixes["_RF"].get(code) or dict(leafmap[code])
            for g, sh in m.items():
                out.append(pd.DataFrame({"row": idx, "group_id": g, "count": v * sh}))
        out.append(pd.DataFrame({"row": idx, "group_id": "unk.no_response", "count": ns[pos]}))
    d = pd.concat(out, ignore_index=True)
    return d[d["count"] > 0]


def run():
    """Municipal and city-district units (city detail, Dec 2026): see municipal.py."""
    import sys
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    from pipeline.build import AdapterResult
    import municipal as MU
    adm1 = subjects()
    rows = MU.census_rows(dict(SUBJECTS))
    U, Fn, info = MU.polygons(rows, adm1)
    lc = municipal_counts(rows)
    rc = lc.groupby(["row", "group_id"])["count"].sum()           # per census row and leaf
    units, counts = [], []

    def add(uid, name, level, geom, ser):
        ser = ser[ser > 1e-9]
        units.append(dict(unit_id=uid, name=name, admin_level=level, source_pop=float(ser.sum()), geometry=geom))
        counts.append(pd.DataFrame({"unit_id": uid, "group_id": ser.index, "count": ser.to_numpy()}))

    fine_by_parent = {p: g for p, g in Fn.groupby("parent")} if len(Fn) else {}
    n_rest = 0
    for u in U.itertuples(index=False):
        tot = rc.loc[u.rows].groupby(level="group_id").sum()
        ch = fine_by_parent.get(u.unit_id)
        if ch is None or not len(ch):
            add(u.unit_id, u.name, 2, u.geometry, tot)
            continue
        chs = [(c.unit_id, c.name, c.geometry, rc.loc[c.rows].groupby(level="group_id").sum()) for c in ch.itertuples(index=False)]
        csum = pd.concat([x[3] for x in chs]).groupby(level=0).sum()
        rest = (tot - csum.reindex(tot.index, fill_value=0.0)).clip(lower=0.0)
        rgeom = u.geometry.difference(gpd.GeoSeries([x[2] for x in chs], crs=4326).union_all())
        if rest.sum() > 0.005 * tot.sum() and not rgeom.is_empty and rgeom.area > 1e-6:
            add(f"{u.unit_id}~rest", f"{u.name} (rest)", 2, rgeom, rest)
            n_rest += 1
        else:   # districts cover the unit: their counts take the small remainder in proportion
            k = (tot / csum.reindex(tot.index).replace(0, np.nan)).fillna(1.0)
            chs = [(a, b, g, s_ * k.reindex(s_.index, fill_value=1.0)) for a, b, g, s_ in chs]
        for a, b, g, s_ in chs:
            add(a, b, 3, g, s_)
    units = gpd.GeoDataFrame(units, geometry="geometry", crs=4326)
    # matched to the grid per federal subject (D-014): the census's own split between a subject's
    # municipalities is kept, and national totals stay those of the subject-level build
    units["rescale_group"] = units.unit_id.str.split(":").str[0].str.replace("~rest", "", regex=False)
    counts = pd.concat(counts, ignore_index=True)
    xw = crosswalk().drop_duplicates("group_id").set_index("group_id")
    counts["basis"] = counts.group_id.map(xw.basis).fillna("self_id")
    counts["confidence"] = counts.group_id.map(xw.confidence).fillna("medium")
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    meta = {"sources": ["Rosstat VPN-2020 vol. 5 municipal tables (compiled by pop-stat.mashke.org); subject totals = vol. 5 table 1",
                        "Rosstat VPN-2020 vol. 5 table 1 (sub-group splits)"],
            "unit_level": "municipal raion / okrug; Moscow and St Petersburg municipal districts; city districts of 60 cities",
            "boundaries": "OSM via Kontur Boundaries 2023-06-28 (admin_level 6, 8, 9); geoBoundaries RUS ADM2 for leftovers",
            "n_units": int(len(units)), "n_rest_units": n_rest, "pooled": info["pooled"],
            "source_total": float(counts["count"].sum())}
    return AdapterResult(counts=counts, units=units, meta=meta)


def run_subjects():
    import sys
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    from pipeline.model_tier4 import model_regions
    counts, pop = build_counts()
    units = subjects()
    missing = sorted(set(pop.index) ^ set(units.unit_id))
    if missing:
        raise ValueError(f"subjects without a match between table and boundaries: {missing}")
    units["admin_level"] = 1
    units["source_pop"] = units.unit_id.map(pop)
    res = model_regions(ISO3, units[["unit_id", "name", "admin_level", "source_pop", "geometry"]], counts, block_rows=256)
    res.meta.update({
        "sources": ["Rosstat VPN-2020 vol. 5 table 1 (mirror: Internet Archive capture via GitHub)"],
        "unit_level": "federal subject (83; Crimea and Sevastopol excluded)",
        "placement": "within-subject by GREG homelands (D-020)",
        "boundaries": "geoBoundaries RUS ADM1 (OSM 2017)", "source_total": int(pop.sum()),
        "not_stated": "unk.no_response, decision 6 default",
    })
    return res
