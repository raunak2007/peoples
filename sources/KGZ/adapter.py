"""Kyrgyzstan: Population and Housing Census 2022, Book III "Regions of the Kyrgyz Republic"
(National Statistical Committee, one volume per oblast and for Bishkek and Osh cities, 2023-24),
table 3.2 "population by the most numerous ethnic groups and territory": for every rayon and city
of oblast significance, the largest groups (persons) and "other".

Units: the 40 rayons and Tokmok (geoBoundaries KGZ ADM2, 2010, CC BY-SA 3.0; Ait-Matov rayon =
Kara-Buura) and the other 12 cities of oblast or republic significance, which have no polygons:
each is a circle around its GeoNames point with the area it would have at 4,000 people per km²
(drawn after the rayons, so it is cut out of its rayon). `rescale_group` is the oblast (Bishkek
with Chuy, Osh city with Osh oblast; D-014), so the census counts of the units are kept and the
grid only scales each oblast: dots of a city fill its circle even where the circle holds fewer
grid people than the city.

"Other" in a rayon is spread over the oblast's groups that the rayon does not list, in proportion
to what the oblast table has left of them after the rayons' listed counts (and the oblast's own
"other"); Bishkek's and Osh's "other" stay unk.other_unspecified. "Peoples of India and Pakistan"
(students) take the IND and PAK origin mixes 2:1 (assumption).
"""
from __future__ import annotations

import gzip
import re
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "kgz"
FINE = RAW / "fine"
ISO3 = "KGZ"
SOURCE_ID = "KGZ"
YEAR = 2022
DENSITY = 4000.0     # people per km² for the city circles
OTHER = ("другие", "другие этнические группы", "другие национальности")
# Book III volume (publication archive id) -> oblast / city
VOLUMES = {"2a645aed-5154-4518-b114-dc97239a3a83": "Bishkek", "6d075a2f-51ec-4cec-bf59-455c631ce39b": "Osh city",
           "390cc065-9ead-4ac7-9f6f-2ddfa38a8cbe": "Chuy", "8b892242-eaa9-446d-94b2-7ba7aadcb340": "Issyk-Kul",
           "ad52f290-cb14-4ff1-9179-d0ad0f38b09d": "Jalal-Abad", "d79c0e75-073d-4a50-92fe-3c735b1a2dfc": "Talas",
           "dfe4b339-3f9c-4bb7-887e-96e55e15dde0": "Batken", "e790d125-ecd1-471e-b31b-0eb9dc7c4894": "Naryn",
           "f76c9a54-0edf-4cfd-91df-8d01379a128b": "Osh"}
GROUP = {"Bishkek": "Chuy", "Osh city": "Osh"}            # rescale groups
# table 3.2 rayon name -> geoBoundaries ADM2 shapeName
RAYON = {"Аламудунский": "Alamudun", "Жайылский": "Jayyl", "Кеминский": "Kemin", "Московский": "Moskva",
         "Панфиловский": "Panfilov", "Сокулукский": "Sokuluk", "Чуйский": "Chuy", "Ысык-Атинский": "Ysyk-Ata",
         "Ак-Суйский": "Ak-Suu", "Жети-Огузский": "Jeti-Oguz", "Иссык-Кульский": "Issyk Kul", "Тонский": "Tong",
         "Тюпский": "Tup", "Аксыйский": "Aksy", "Ала-Букинский": "Ala-Buka", "Базар-Коргонский": "Bazar-Korgon",
         "Ноокенский": "Nooken", "Сузакский": "Suzak", "Тогуз-Тороуский": "Toguz-Toro", "Токтогульский": "Toktogul",
         "Чаткальский": "Chatkal", "Бакай-Атинский": "Bakay-Ata", "Айтматовский": "Kara-Buura", "Манасский": "Manas",
         "Таласский": "Talas", "Баткенский": "Batken", "Кадамжайский": "Kadamjay", "Лейлекский": "Leilek",
         "Ак-Талинский": "Ak-Talaa", "Ат-Башынский": "At-Bashy", "Жумгальский": "Jumgal", "Кочкорский": "Kochkor",
         "Нарынский": "Naryn", "Алайский": "Alay", "Араванский": "Aravan", "Кара-Кулжинский": "Kara-Kulja",
         "Кара-Сууский": "Kara-Suu", "Ноокатский": "Nookat", "Узгенский": "Uzgen", "Чон-Алайский": "Chong-Alay"}
# cities without polygons: GeoNames id, lon, lat
CITIES = {"Бишкек": (1528675, 74.59, 42.87), "Ош": (1527534, 72.7985, 40.52828), "Каракол": (1528121, 78.39197, 42.49047),
          "Балыкчы": (1527004, 76.18709, 42.46017), "Джалал-Абад": (1528249, 72.99313, 40.94498),
          "Кара-Куль": (1528124, 72.67027, 41.62828), "Майлуу-Суу": (11153720, 72.4559, 41.24916),
          "Таш-Кумыр": (1527260, 72.21707, 41.34612), "Талас": (1527299, 72.2417, 42.52256),
          "Баткен": (1528735, 70.81929, 40.0604), "Кызыл-Кия": (1527719, 72.12793, 40.25684),
          "Сулюкта": (1222562, 69.56779, 39.93652), "Нарын": (1527592, 75.9957, 41.4283)}

NUM = r"(\d[\d ]*|-)"
ROW = re.compile(r"^(.+?)\s{2,}" + NUM + r"\s{2,}" + NUM + r"\s{2,}" + NUM + r"\s{2,}([\d,]+|-)\s*$")


def _num(x: str) -> int:
    return 0 if x.strip() == "-" else int(x.replace(" ", ""))


def parse_volume(path: Path) -> list[dict]:
    """Blocks of table 3.2 (pdftotext -layout text): [{'name', 'total', 'groups'}], the first being the
    oblast or city; urban/rural sub-blocks and 'without villages' subsets are skipped."""
    s = gzip.open(path, "rt", encoding="utf-8", errors="replace").read()
    starts = [m.start() for m in re.finditer(r"\n\s*3\.2\.?\s+Распределение (постоянного )?населения (по )?наиболее многочисленн", s)]
    s = s[starts[-1]:]
    end = re.search(r"\n\s*3\.3\.?\s", s)
    s = s[:end.start()] if end else s
    blocks, cur, skip, prev = [], None, False, None
    for ln in s.split("\n"):
        t = ln.strip()
        if not t:
            continue
        m = ROW.match(t)
        if t.startswith(("Городское население", "Сельское население")):
            skip = True
            continue
        if m:
            label = m.group(1).strip()
            if "без пгт" in label or "без сел" in label:
                cur, skip = None, True
                continue
            if label.startswith("Все население"):
                cur = {"name": prev, "total": _num(m.group(2)), "groups": {}}
                blocks.append(cur)
                skip = False
            elif re.search(r"район|^г\.|^город", label):
                cur = {"name": label, "total": _num(m.group(2)), "groups": {}}
                blocks.append(cur)
                skip = False
            elif cur is not None and not skip:
                key = label.lower().replace("корейлер", "корейцы")
                cur["groups"][key] = cur["groups"].get(key, 0) + _num(m.group(2))
            continue
        if not re.search(r"\d", t) and not re.search(r"том числе|Численность|ности|пола|населению|Продолжение|группы|"
                                                     r"территори|переписи|процентах|человек", t):
            prev = t
    return blocks


def read_tables() -> pd.DataFrame:
    """Long table: unit (rayon / city name), oblast, source_code, n. 'Other' in rayons is spread
    over the oblast's unlisted groups (module docstring)."""
    rows = []
    for vid, obl in VOLUMES.items():
        b = parse_volume(FINE / f"census2022_book3_{vid}.txt.gz")
        if obl in ("Bishkek", "Osh city"):
            units, top = [b[0]], None
        else:
            top, units = b[0], [x for x in b[1:] if "Бишкек" not in str(x["name"])]
            if sum(u["total"] for u in units) != top["total"]:
                raise ValueError(f"{obl}: rayons and cities do not add up to the oblast")
        listed = {}
        for u in units:
            g = dict(u["groups"])
            other = sum(v for k, v in g.items() if k in OTHER) + (u["total"] - sum(g.values()))   # page-split shortfall
            g = {k: v for k, v in g.items() if k not in OTHER}
            u["g"], u["other"] = g, other
            for k, v in g.items():
                listed[k] = listed.get(k, 0) + v
        if top is not None:
            left = {k: max(0, v - listed.get(k, 0)) for k, v in top["groups"].items() if k not in OTHER}
            left["другие"] = sum(v for k, v in top["groups"].items() if k in OTHER)
        for u in units:
            name = re.sub(r"\s+", " ", u["name"]).replace("г.", "г. ").replace("г.  ", "г. ").strip()
            for k, v in u["g"].items():
                rows.append((name, obl, k, float(v)))
            if u["other"] > 0:
                w = {k: v for k, v in (left or {}).items() if k not in u["g"] and v > 0} if top is not None else {}
                if not w:
                    w = {"другие": 1.0}
                tw = sum(w.values())
                rows += [(name, obl, k, u["other"] * v / tw) for k, v in w.items()]
    return pd.DataFrame(rows, columns=["unit", "oblast", "source_code", "n"])


def crosswalk() -> pd.DataFrame:
    """crosswalk.csv with 'origin:XXX' rows expanded to that origin's mix (pipeline.origin)."""
    from pipeline.build import leaf_table
    from pipeline.origin import origin_mix
    xw = pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))
    lt = leaf_table()
    rows = []
    for r in xw.itertuples(index=False):
        m = re.match(r"origin:([A-Z]{3})", r.note)
        mix = (origin_mix(m.group(1), destination=ISO3) or {}) if m else {}
        mix = {g: s for g, s in mix.items() if g in lt.index and lt.at[g, "leaf"]}
        if not mix:
            mix = {r.group_id: 1.0}
        t = sum(mix.values())
        rows += [(r.source_code, g, r.share * s / t, r.basis, r.confidence) for g, s in mix.items()]
    return pd.DataFrame(rows, columns=["source_code", "group_id", "share", "basis", "confidence"])


def units() -> gpd.GeoDataFrame:
    a = gpd.read_file(RAW / "geoBoundaries-KGZ-ADM2.geojson")[["shapeName", "geometry"]]
    a1 = gpd.read_file(RAW / "geoBoundaries-KGZ-ADM1.geojson")[["shapeName", "geometry"]].rename(columns={"shapeName": "adm1"})
    a["geometry"] = a.geometry.make_valid()
    rp = a.set_geometry(a.geometry.representative_point())
    a["adm1"] = gpd.sjoin(rp, a1, predicate="within").adm1.reindex(a.index)
    return a


def run():
    from pipeline.build import AdapterResult
    t = read_tables()
    xw = crosswalk()
    m = t.merge(xw, on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk lacks {sorted(m[m.group_id.isna()].source_code.unique())}")
    a = units()
    rows, pop = [], t.groupby("unit").n.sum()
    for unit, obl in t.groupby("unit").oblast.first().items():
        rayon = RAYON.get(re.sub(r" район$", "", unit))
        city = re.sub(r"^г\. ?", "", unit) if unit.startswith("г.") else None
        if rayon:
            geom = a[a.shapeName == rayon].geometry.union_all()
            uid = f"KG-R-{rayon}"
        elif city == "Токмок":
            geom = a[a.shapeName == "City of Tomok"].geometry.union_all()
            uid = "KG-C-Tokmok"
        elif city in CITIES:
            gid, lon, lat = CITIES[city]
            r_km = float(np.sqrt(pop[unit] / (np.pi * DENSITY)))
            geom = gpd.GeoSeries(gpd.points_from_xy([lon], [lat]), crs=4326).to_crs(3857).buffer(r_km * 1000 / np.cos(np.radians(lat))).to_crs(4326).iloc[0]
            uid = f"KG-C-{gid}"
        else:
            raise ValueError(f"no polygon for {unit}")
        rows.append((uid, unit, 3 if rayon else 4, float(pop[unit]), GROUP.get(obl, obl), geom))
    u = gpd.GeoDataFrame(pd.DataFrame(rows, columns=["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]),
                         geometry="geometry", crs=4326)
    u = u.sort_values("admin_level", kind="stable").reset_index(drop=True)   # city circles last: they win overlaps
    missing = set(RAYON.values()) - set(a.shapeName) | set(RAYON.values()) - {x[5:] for x in u.unit_id if x.startswith("KG-R-")}
    if missing:
        raise ValueError(f"rayons without counts or polygons: {sorted(missing)}")
    uid = dict(zip(u.name, u.unit_id))
    m["unit_id"] = m.unit.map(uid)
    m["count"] = m.n * m.share
    counts = m[["unit_id", "group_id", "count", "basis", "confidence"]].copy()
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    meta = {"sources": ["NSC Kyrgyz Republic, Population and Housing Census 2022, Book III (9 regional volumes), table 3.2",
                        "geoBoundaries KGZ ADM2/ADM1 (2010, CC BY-SA 3.0)", "GeoNames (city points, CC BY 4.0)"],
            "unit_level": "rayon (40) + Tokmok + 12 cities as circles; rescale group = oblast",
            "source_total": int(round(pop.sum()))}
    return AdapterResult(counts=counts, units=u, meta=meta)
