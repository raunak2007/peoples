"""Bulgaria: Census 2021 (NSI), "Population by ethnic group, statistical regions, districts and
municipalities as of 07.09.2021" (Census2021_Ethnocultural characteristics_EN.xlsx, sheet 2).

Units: 265 municipalities (obshtini, EKATTE codes such as VID01), ~20 km across, used directly
with the district (oblast) as rescale_group (D-014). Boundaries: geoBoundaries BGR ADM2
(Wikimedia 2019, names only), assigned to districts by representative point in geoBoundaries
ADM1 and matched on (district, normalised name); remaining spelling differences are in ALIASES.

Columns: Bulgarian, Turkish, Roma, Other, Cannot determine, Don't want to answer, Unknown
("persons added from administrative sources", 7.2%). "Other" is itemised only nationally (sheet 1:
Russians, Pomaks, Bulgarian-Mohammedans, Armenians ...); at municipal level it stays
unk.other_unspecified (rule 8).
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import geopandas as gpd
import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "bgr"
XLSX = RAW / "Census2021_Ethnocultural_characteristics_EN.xlsx"
ISO3 = "BGR"
SOURCE_ID = "BGR"
YEAR = 2021
CATS = ["Bulgarian", "Turkish", "Roma", "Other", "Cannot determine", "Don't want to answer", "Unknown"]
# EKATTE district prefix -> geoBoundaries ADM1 shapeISO
DISTRICT = {"BLG": "BG-01", "BGS": "BG-02", "VAR": "BG-03", "VTR": "BG-04", "VID": "BG-05", "VRC": "BG-06",
            "GAB": "BG-07", "DOB": "BG-08", "KRZ": "BG-09", "KNL": "BG-10", "LOV": "BG-11", "MON": "BG-12",
            "PAZ": "BG-13", "PER": "BG-14", "PVN": "BG-15", "PDV": "BG-16", "RAZ": "BG-17", "RSE": "BG-18",
            "SLS": "BG-19", "SLV": "BG-20", "SML": "BG-21", "SOF": "BG-22", "SFO": "BG-23", "SZR": "BG-24",
            "TGV": "BG-25", "HKV": "BG-26", "SHU": "BG-27", "JAM": "BG-28"}
# "<district ISO>|<boundary name>" -> census code, where the boundary file spells it differently
ALIASES = {"BG-01|Strumyarni": "BLG49", "BG-03|Provadiya": "VAR24", "BG-05|Ruzhinsi": "VID33",
           "BG-06|Miziya": "VRC28", "BG-08|Dobrichka": "DOB15", "BG-12|Georgi Bamyanovo": "MON14",
           "BG-15|Dolna Mitropoliya": "PVN10", "BG-22|Stolichna": "SOF46", "BG-13|Velingrad": "PAZ08"}
# Census municipalities without their own polygon: Sarnitsa split from Velingrad in 2015 and the
# 2019 boundary file still has one Velingrad polygon.
MERGE = {"PAZ39": "PAZ08"}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s)


def read_table() -> tuple[pd.DataFrame, pd.DataFrame]:
    ws = openpyxl.load_workbook(XLSX, read_only=True)["2"]
    rows = list(ws.iter_rows(values_only=True))
    hdr = [str(c).rstrip("0123456789") for c in rows[3][3:10]]
    if hdr != CATS:
        raise ValueError(f"unexpected header {hdr}")
    out, munis = [], []
    for r in rows[4:]:
        code = str(r[0] or "")
        if not re.fullmatch(r"[A-Z]{3}\d{2}", code):
            continue
        vals = [0 if v in (None, "-", "") else int(v) for v in r[3:10]]
        if sum(vals) != int(r[2]):
            raise ValueError(f"{code}: groups {sum(vals)} vs total {r[2]}")
        munis.append((code, r[1], DISTRICT[code[:3]], int(r[2])))
        out += [(code, c, v) for c, v in zip(CATS, vals) if v > 0]
    t = pd.DataFrame(out, columns=["unit_id", "source_code", "n"])
    m = pd.DataFrame(munis, columns=["unit_id", "name", "district", "pop"])
    if m["pop"].sum() != 6519789:
        raise ValueError(f"municipalities sum to {m['pop'].sum()}")
    for a, b in MERGE.items():
        if m.loc[m.unit_id == b, "district"].iloc[0] != m.loc[m.unit_id == a, "district"].iloc[0]:
            raise ValueError(f"merge {a}->{b} crosses districts")
    names = m.set_index("unit_id")["name"]
    t["unit_id"] = t.unit_id.replace(MERGE)
    t = t.groupby(["unit_id", "source_code"], as_index=False).n.sum()
    m["unit_id"] = m.unit_id.replace(MERGE)
    m = m.groupby(["unit_id", "district"], as_index=False)["pop"].sum()
    m["name"] = m.unit_id.map(names) + [" (incl. Sarnitsa)" if u in MERGE.values() else "" for u in m.unit_id]
    return t, m


def boundaries(m: pd.DataFrame) -> tuple[gpd.GeoDataFrame, list]:
    g = gpd.read_file(RAW / "geoBoundaries-BGR-ADM2.geojson")[["shapeName", "geometry"]]
    g["geometry"] = g.geometry.make_valid()
    a = gpd.read_file(RAW / "geoBoundaries-BGR-ADM1.geojson")[["shapeISO", "geometry"]]
    rp = gpd.GeoDataFrame(geometry=g.geometry.representative_point(), crs=g.crs)
    j = gpd.sjoin(rp, a, how="left", predicate="within")
    g["district"] = j["shapeISO"].groupby(level=0).first().reindex(g.index)
    key = {(d, norm(n)): c for c, n, d in zip(m.unit_id, m.name, m.district)}
    g["unit_id"] = [ALIASES.get(f"{d}|{n}", key.get((d, norm(n)))) for d, n in zip(g.district, g.shapeName)]
    unmatched = sorted(f"{d}|{n}" for d, n, u in zip(g.district, g.shapeName, g.unit_id) if pd.isna(u))
    g = g[g.unit_id.notna()]
    return g.dissolve(by="unit_id", as_index=False)[["unit_id", "geometry"]], unmatched


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def run():
    from pipeline.build import AdapterResult
    t, mu = read_table()
    m = t.merge(crosswalk(), on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk lacks {sorted(m[m.group_id.isna()].source_code.unique())}")
    m["count"] = m.n * m.share
    counts = m[["unit_id", "group_id", "count", "basis", "confidence"]].copy()
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    u, unmatched = boundaries(mu)
    missing = sorted(set(mu.unit_id) - set(u.unit_id))
    if missing or unmatched:
        raise ValueError(f"census municipalities without boundary {missing}; boundary features unmatched {unmatched}")
    u = u.merge(mu, on="unit_id")
    u["admin_level"] = 2
    u["source_pop"] = u["pop"]
    u["rescale_group"] = u["district"]
    units = gpd.GeoDataFrame(u[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], crs=4326)
    return AdapterResult(counts=counts, units=units, meta={
        "sources": ["NSI Census 2021, ethnic group by municipality (Census2021_Ethnocultural characteristics_EN.xlsx, sheet 2)"],
        "unit_level": "municipality (265)", "boundaries": "geoBoundaries BGR ADM2 (Wikimedia 2019), matched by district and name",
        "source_total": int(mu["pop"].sum())})
