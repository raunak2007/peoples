"""Russia below the federal subject: VPN-2020 (2021) nationality by municipality and city district.

Rosstat publishes volume 5's municipal tables ("Национальный состав населения по муниципальным
образованиям") only on the regional statistics sites (NN.rosstat.gov.ru), which this machine cannot
reach. They are compiled, one page per subject, by pop-stat.mashke.org (Tim Bespyatov). The pages
were fetched once, with each row's level kept from the HTML markup (`fetch_popstat` below):

    S  federal subject (also the former okrugs inside Irkutsk, Kamchatka, Perm, Zabaykalsky)
    M  municipal raion / municipal okrug / urban okrug (Moscow: administrative okrug; St Petersburg:
       administrative district); the M rows of a subject sum to the subject exactly
    B  settlement (Moscow: New Moscow poseleniye)      A  town or city
    I  city district (внутригородской / административный район of a big city)
    V  village; in Moscow the municipal districts, in St Petersburg the municipal okrugs and towns

Every subject total and every "stated nationality" total equals Rosstat's own volume 5 table 1
(Tom5_tab1_VPN-2020.xlsx) exactly (83 of 83). Nationality columns are the census's top-level
nationalities (sub-groups folded in) and count people who gave two nationalities twice (+0.03%
for Russians), so each unit's nationality columns are scaled to its "stated" total. Sub-groups
(Kryashens, Siberian Tatars, Andi peoples, Cossacks ...) are split from their parent with the
subject's own table 1 shares.

Units (2026 boundaries from OpenStreetMap, via Kontur Boundaries 2023-06-28, ODbL):
- M rows -> OSM admin_level 6 polygons, matched by name inside the subject; leftovers -> the
  geoBoundaries ADM2 polygon (OSM 2017) of the same name, minus the area already used; manual
  pairs where names differ (MANUAL); what is still left is pooled into one unit per subject.
- Moscow: 125 districts and 21 New Moscow poseleniya (+ Zelenograd's 5) -> OSM admin_level 8.
- St Petersburg: 111 municipal okrugs, towns and poselki -> OSM admin_level 8.
- City districts (I rows) of 60 cities -> OSM admin_level 9 polygons inside the city's M polygon.
  Where a city's districts do not cover its M unit, the rest of the M unit keeps M minus districts.
"""
from __future__ import annotations

import re
import difflib
import unicodedata
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "rus"
LEVELS = RAW / "fine" / "popstat_vpn2021_levels"
KONTUR = RAW / "fine" / "kontur" / "kontur_ru_sel.parquet"
GB_ADM2 = RAW / "fine" / "geo" / "adm2_simplified.geojson"

SUBJ_FIX = {"Корякский округ": None, "Усть-Ордынский Бурятский округ": None, "Агинский Бурятский округ": None,
            "Коми-Пермяцкий округ": None,       # former okrugs: rows belong to the parent subject
            "Республика Северная Осетия-Алания": "RU-SE", "Ханты-Мансийский автономный округ - Югра": "RU-KHM",
            "Ямало-Ненецкий автономный округ": "RU-YAN", "Ненецкий автономный округ": "RU-NEN",
            "Архангельская область (без учета НАО)": "RU-ARK", "Тюменская область (без учета ХМАО и ЯНАО)": "RU-TYU",
            "Кемеровская область – Кузбасс": "RU-KEM"}
# census M row -> polygon names (Kontur OSM-6 'k:' or geoBoundaries ADM2 'g:') where the names differ
MANUAL = {
    ("RU-KR", "Городской округ г. Петрозаводск"): ["g:Petroskoi District"],
    ("RU-KR", "Прионежский муниципальный район"): ["g:Äänisenranta District"],
    ("RU-LEN", "Кингисеппский муниципальный район"): ["g:Jaama District"],
    ("RU-KDA", "Городской округ Сириус"): [],          # carved out of Sochi in 2020: pooled with Sochi below
    ("RU-CHU", "Городской округ Эгвекинот"): ["g:Iultinsky District‎"],
    ("RU-PER", "Городской округ \"Город Губаха\""): ["k:Губахинский муниципальный округ"],
    ("RU-PER", "Гремячинский городской округ"): [],
    ("RU-IRK", "Муниципальное образование города Бодайбо и района"): ["k:Бодайбинский район"],
}
MERGE_INTO = {("RU-KDA", "Городской округ Сириус"): "Городской округ город-курорт Сочи",
              ("RU-PER", "Гремячинский городской округ"): "Городской округ \"Город Губаха\""}

TR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
              ["a", "b", "v", "g", "d", "e", "e", "zh", "z", "i", "y", "k", "l", "m", "n", "o", "p", "r", "s", "t",
               "u", "f", "kh", "ts", "ch", "sh", "shch", "", "y", "", "e", "yu", "ya"]))
STOPW = {"муниципальный", "муниципального", "район", "округ", "городской", "городского", "город", "г", "зато",
         "закрытое", "административно-территориальное", "образование", "муниципальное", "поселок", "посёлок",
         "рабочий", "сельское", "поселение", "городское", "районное", "улус", "кожуун", "аймак", "национальный",
         "автономный", "им", "имени", "курорт", "город-курорт", "муниципальные", "образования", "административный",
         "внутригородской", "территория", "внутригородская", "муниципального", "района", "и"}
STOP_EN = r"\b(district|rayon|raion|rajon|urban|okrug|municipal|region|city|of|the|town|municipality|county|area|ulus|kozhuun|zato|closed|administrative)\b"


def _skel(s: str) -> str:
    s = s.lower()
    s = re.sub(r"(skiy|skii|sky|skij|ski|skaya|skoe|skoye|skogo)\b", "sk", s)
    for a, b in (("kh", "h"), ("sch", "s"), ("ch", "c"), ("sh", "s"), ("zh", "z"), ("ts", "c"), ("tz", "c"), ("j", "y"),
                 ("ya", "a"), ("yu", "u"), ("ye", "e"), ("yo", "o"), ("ie", "e"), ("iy", "y"), ("w", "v"), ("ck", "k"),
                 ("x", "ks"), ("y", "i")):
        s = s.replace(a, b)
    s = re.sub(r"(.)\1+", r"\1", s)
    return re.sub(r"[^a-z0-9]", "", s)


def key(n) -> str:
    n = n if isinstance(n, str) else ""
    if re.search("[а-яА-ЯёЁ]", n):
        n = n.lower().replace("ё", "е")
        toks = [t for t in re.split(r"[\s\.\(\)«»\"№]+", n.replace("n ", " ")) if t and t not in STOPW]
        return _skel("".join(TR.get(ch, ch) for ch in " ".join(toks)))
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    return _skel(re.sub(STOP_EN, " ", n))


def match(a: pd.DataFrame, b: pd.DataFrame, cutoff: float = 0.75) -> list[tuple]:
    """Greedy one-to-one name matching. a, b: DataFrames with 'key' (b optionally 'kpop', a 'pop')."""
    sc = []
    for i, ka in a["key"].items():
        for j, kb in b["key"].items():
            if not ka or not kb:
                continue
            r = difflib.SequenceMatcher(None, ka, kb).ratio()
            if (ka in kb or kb in ka) and min(len(ka), len(kb)) >= 4:
                r = max(r, 0.9)
            if "kpop" in b and "pop" in a and b.at[j, "kpop"] > 0:
                q = a.at[i, "pop"] / b.at[j, "kpop"]
                if q > 3 or q < 1 / 3:
                    r -= 0.2
            sc.append((r, i, j))
    sc.sort(key=lambda x: -x[0])
    ui, uj, out = set(), set(), []
    for r, i, j in sc:
        if r < cutoff:
            break
        if i in ui or j in uj:
            continue
        ui.add(i); uj.add(j); out.append((i, j, r))
    return out


# ---------------------------------------------------------------- census rows

def read_levels(slug: str) -> pd.DataFrame:
    t = pd.read_csv(LEVELS / f"{slug}.tsv.gz", sep="\t", dtype=str, keep_default_na=False)
    t = t[t.level.isin(list("SMBAIV"))].reset_index(drop=True)
    cols = t.columns[2:]
    v = t[cols].apply(lambda s: pd.to_numeric(s.str.replace(" ", "").replace({"-": "0", "": "0", "–": "0"}),
                                              errors="coerce")).fillna(0).astype("int64")
    return t[["level", "name"]].join(v)


def census_rows(subjects: dict[str, str]) -> pd.DataFrame:
    """One row per M row and per fine row, with subject code, kind, parent M and all columns.

    kind: 'M'; 'mow' / 'spb' (fine rows of Moscow and St Petersburg); 'city' (city districts, with
    the city name)."""
    out = []
    for f in sorted(LEVELS.glob("*.tsv.gz")):
        slug = f.name[:-7]
        t = read_levels(slug)
        subj = m = city = None
        for i, r in enumerate(t.to_dict("records")):
            lv, name = r["level"], r["name"]
            if lv == "S":
                if name in SUBJ_FIX and SUBJ_FIX[name] is None:
                    continue
                subj = SUBJ_FIX.get(name) or subjects.get(name)
                if subj is None:
                    raise ValueError(f"{slug}: unknown subject {name}")
                m = None
                continue
            if lv == "M":
                m, city = name, None
                out.append(dict(r, subj=subj, kind="M", m=name, city=None, slug=slug, row=i))
                continue
            if m is None:
                continue
            if slug == "moskva":
                newm = "Новомосковского" in m or "Троицкого" in m
                if (newm and lv == "B") or (not newm and lv == "V"):
                    out.append(dict(r, subj=subj, kind="mow", m=m, city=None, slug=slug, row=i))
            elif slug == "sankt-peterburg":
                if lv == "V":
                    out.append(dict(r, subj=subj, kind="spb", m=m, city=None, slug=slug, row=i))
            else:
                if lv == "A":
                    city = name
                elif lv == "I" and city:
                    out.append(dict(r, subj=subj, kind="city", m=m, city=city, slug=slug, row=i))
                elif lv == "B":
                    city = None
    d = pd.DataFrame(out)
    d["pop"] = d["Всего"]
    return d


def fetch_popstat(out_dir: Path = LEVELS) -> None:   # pragma: no cover - one-off download, kept for the record
    """Re-fetch the pop-stat pages keeping the row level (see the module docstring)."""
    import gzip, hashlib, subprocess, time
    row_re = re.compile(r"<tr[^>]*>(.*?)(?=<tr|</table|$)", re.S)
    cell_re = re.compile(r"<t([hd])([^>]*)>(.*?)(?=<t[hd][ >]|$)", re.S)
    clean = lambda x: re.sub(r"<[^>]+>", "", x).replace("&nbsp;", " ").strip()
    for slug in sorted(p.name[:-7] for p in out_dir.glob("*.tsv.gz")):
        url = f"https://pop-stat.mashke.org/russia-census-2021-ethnic/{slug}.htm"
        b = subprocess.run(["curl", "-sL", "-m", "300", url], capture_output=True, check=True).stdout
        rows, hdr = [], None
        for m in row_re.finditer(b.decode("utf-8", "replace")):
            cells = cell_re.findall(m.group(1))
            if not cells:
                continue
            kind, attr, first = cells[0]
            if "class=bt" in attr:
                hdr = hdr or [clean(c[2]) for c in cells if clean(c[2])]
                continue
            lev = ("S" if "<a" in first else "M") if kind == "h" else \
                  "B" if "<b>" in first else "A" if "<a" in first else "I" if "<i>" in first else "V"
            rows.append("\t".join([lev, clean(first)] + [clean(c[2]) for c in cells[1:]]))
        with gzip.open(out_dir / f"{slug}.tsv.gz", "wt", encoding="utf-8") as g:
            g.write("\t".join(["level", "name"] + hdr) + "\n" + "\n".join(rows) + "\n")
        print(slug, hashlib.sha256(b).hexdigest())
        time.sleep(1)


# ---------------------------------------------------------------- polygons

def polygons(rows: pd.DataFrame, adm1: gpd.GeoDataFrame) -> tuple[gpd.GeoDataFrame, dict]:
    """Units: unit_id, name, subj, kind, geometry, and the census row indices each unit sums."""
    K = gpd.read_parquet(KONTUR)
    K["lvl"] = K.osm_admin_level.astype(str)
    K["key"] = K.name.map(key)
    K["kpop"] = K.population.fillna(0.0)
    G = gpd.read_file(GB_ADM2).drop(columns=["shapeISO"], errors="ignore")
    rp = G[["geometry"]].copy()
    rp["geometry"] = G.geometry.representative_point()
    j = gpd.sjoin(rp, adm1[["unit_id", "geometry"]], predicate="within", how="left")
    G["subj"] = j[~j.index.duplicated()]["unit_id"]
    G["key"] = G.shapeName.map(key)
    info = {"M_by": {}, "pooled": []}
    units = []
    M = rows[rows.kind == "M"].copy()
    M["key"] = M.name.map(key)
    sub_geom = adm1.set_index("unit_id").geometry
    for subj, cm in M.groupby("subj"):
        cm = cm.copy()
        if subj in ("RU-MOW", "RU-SPE"):
            units.append(dict(unit_id=subj, name=subj, subj=subj, kind="M", rows=list(cm.index), geometry=sub_geom[subj]))
            info["M_by"][subj] = "subject (fine units below)"
            continue
        assigned: dict[int, list] = {}
        k6 = K[(K.lvl == "6") & (K.subj == subj)]
        g2 = G[G.subj == subj]
        for i, r in cm.iterrows():
            names = MANUAL.get((subj, r["name"]))
            if names is None:
                continue
            geoms = [k6[k6.name == n[2:]].geometry for n in names if n.startswith("k:")] + \
                    [g2[g2.shapeName == n[2:]].geometry for n in names if n.startswith("g:")]
            geoms = [g.union_all() for g in geoms if len(g)]
            if geoms:
                assigned[i] = geoms
        merged = {i: MERGE_INTO[(subj, r["name"])] for i, r in cm.iterrows() if (subj, r["name"]) in MERGE_INTO}
        free = cm[~cm.index.isin(list(assigned) + list(merged))]
        used_k = set()
        for i, jj, sc in match(free, k6):
            assigned[i] = [k6.at[jj, "geometry"]]
            used_k.add(jj)
        left = free[~free.index.isin(assigned)]
        if len(left):
            taken = gpd.GeoSeries([g for gs in assigned.values() for g in gs], crs=4326).union_all() if assigned else None
            for i, jj, sc in match(left, g2):
                geom = g2.at[jj, "geometry"]
                if taken is not None:
                    geom = geom.difference(taken)
                if not geom.is_empty and geom.area > 0:
                    assigned[i] = [geom]
        nk = sum(1 for i in assigned)
        info["M_by"][subj] = f"{nk}/{len(cm)}"
        name2i = {r["name"]: i for i, r in cm.iterrows()}
        for i, geoms in assigned.items():
            rows_i = [i] + [m for m, tgt in merged.items() if tgt == cm.at[i, "name"]]
            units.append(dict(unit_id=f"{subj}:{cm.at[i, 'name']}", name=cm.at[i, "name"], subj=subj, kind="M",
                              rows=rows_i, geometry=gpd.GeoSeries(geoms, crs=4326).union_all()))
        rest = [i for i in cm.index if i not in assigned and not (i in merged and name2i.get(merged[i]) in assigned)]
        if rest:
            taken = gpd.GeoSeries([u["geometry"] for u in units if u["subj"] == subj], crs=4326).union_all()
            geom = sub_geom[subj].difference(taken)
            info["pooled"].append((subj, [cm.at[i, "name"] for i in rest], int(cm.loc[rest, "pop"].sum()),
                                   round(float(geom.area / max(sub_geom[subj].area, 1e-12)), 4)))
            units.append(dict(unit_id=f"{subj}:pooled", name=f"{subj} pooled", subj=subj, kind="M", rows=rest, geometry=geom))
    U = gpd.GeoDataFrame(units, geometry="geometry", crs=4326)
    U["geometry"] = U.geometry.make_valid()

    # fine units
    fine = []
    fr = rows[rows.kind != "M"].copy()
    fr["key"] = fr.name.map(key)
    finfo = {}
    for (subj, kind, parent), cf in fr.groupby(["subj", "kind", fr.city.fillna(fr.m)]):
        if kind in ("mow", "spb"):
            pu = U[U.unit_id == subj].iloc[0]
            cand = K[(K.lvl == "8") & (K.subj == subj)]
        else:
            mname = cf.m.iloc[0]
            pu = U[(U.subj == subj) & (U.name == mname)]
            if not len(pu):
                continue
            pu = pu.iloc[0]
            cand = K[K.lvl == "9"]
            cand = cand[cand.geometry.representative_point().within(pu.geometry.buffer(0.01))]
        if not len(cand):
            continue
        m = match(cf, cand, cutoff=0.8)
        for i, jj, sc in m:
            g = cand.at[jj, "geometry"].intersection(pu.geometry)
            if g.is_empty:
                continue
            fine.append(dict(unit_id=f"{subj}:{cf.at[i, 'm']}:{cf.at[i, 'name']}", name=cf.at[i, "name"], subj=subj,
                             kind=kind, parent=pu.unit_id, rows=[i], geometry=g))
        finfo[f"{subj} {parent}"] = (len(m), len(cf), round(float(cf.loc[[i for i, _, _ in m], "pop"].sum() / max(cf["pop"].sum(), 1)), 3))
    info["fine"] = finfo
    Fn = gpd.GeoDataFrame(fine, geometry="geometry", crs=4326)
    return U, Fn, info
