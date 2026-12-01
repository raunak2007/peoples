"""Ethiopia: 2007 Population and Housing Census, Table 3.1 (population by ethnic group).

Counts: CSA regional Statistical Reports (Part I for Amhara, Oromia, SNNPR; single reports for the
other regions), Table 3.1 "Population by Urban-Rural Residence, Sex, and Ethnic Group: 2007",
printed for every zone and special wereda (Addis Ababa: every sub-city). Tigray's report on the
World Bank mirror is an empty file, so Tigray comes from the national report's regional panel.
The "Especial Enumeration Area" panel of the national report (96,754 people not assigned to a
region) is left out.

Boundaries: OCHA COD-AB woredas (HDX, current), dissolved back to 2007 zones with the mapping
below. Where a 2007 zone cannot be rebuilt from current woredas, 2007 units are merged.
Zones are hundreds of km across, so counts are placed inside each zone by GREG homelands
(pipeline.model_tier4.model_regions, DECISIONS D-020).
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "eth"
SOURCE_ID = "ETH"
YEAR = 2007
ISO3 = "ETH"

# report file (World Bank Microdata Library catalog 2747 resource id) -> region code
REPORTS = {"39212": "AA", "39213": "DD", "39214": "HR", "39215": "GA", "39216": "BG", "39217": "SO",
           "39219": "AF", "39220": "AM", "39224": "OR", "39229": "SN", "39211": "NAT"}
# Use these panels from the national report (no usable zone tables).
NATIONAL_PANELS = {"TIGRAY REGION": "TI"}
SKIP_PANELS = {"ESPECIAL ENUMERATION AREA", "COUNTRY TOTAL"}

# (region code, 2007 panel) -> unit id. Panels sharing a unit id are merged.
PANEL_UNIT = {
    ("TI", "TIGRAY REGION"): "TI",
    ("AF", "ZONE 1"): "AF-Z1", ("AF", "ZONE 2"): "AF-Z2", ("AF", "ZONE 3"): "AF-Z3", ("AF", "ZONE 4"): "AF-Z4", ("AF", "ZONE 5"): "AF-Z5",
    ("AM", "NORTH GONDAR ZONE"): "AM-NGON", ("AM", "SOUTH GONDAR ZONE"): "AM-SGON", ("AM", "NORTH WELLO ZONE"): "AM-NWEL",
    ("AM", "SOUTH WELLO ZONE"): "AM-SWEL", ("AM", "NORTH SHEWA ZONE"): "AM-NSHE", ("AM", "EAST GOJJAM ZONE"): "AM-EGOJ",
    ("AM", "WEST GOJJAM ZONE"): "AM-WGOJ", ("AM", "WAGHEMIRA ZONE"): "AM-WAGH", ("AM", "AWI-ZONE"): "AM-AWI",
    ("AM", "OROMIYA ZONE"): "AM-OROM", ("AM", "BAHIR DAR SPECIAL ZONE"): "AM-BDAR", ("AM", "ARGOBA SPECIAL ZONE"): "AM-ARGO",
    ("OR", "WEST WELLEGA ZONE"): "OR-WWEL", ("OR", "EAST WELLEGA ZONE"): "OR-EWEL", ("OR", "ILU ABA BORA ZONE"): "OR-ILUB",
    ("OR", "JIMMA ZONE"): "OR-JIMM", ("OR", "WEST SHEWA ZONE"): "OR-WSHE", ("OR", "NORTH SHEWA ZONE"): "OR-NSHE",
    ("OR", "EAST SHEWA ZONE"): "OR-ESHE", ("OR", "ARSI ZONE"): "OR-ARSI", ("OR", "WEST HARARGE ZONE"): "OR-WHAR",
    ("OR", "EAST HARARGE ZONE"): "OR-EHAR", ("OR", "BALE ZONE"): "OR-BALE", ("OR", "BORENA ZONE"): "OR-BORE",
    ("OR", "SOUTH WEST SHEWA ZONE"): "OR-SWSH", ("OR", "GUJI ZONE"): "OR-GUJI", ("OR", "ADAMA SPECIAL ZONE"): "OR-ADAM",
    ("OR", "JIMMA SPECIAL ZONE"): "OR-JIMT", ("OR", "WEST ARSI ZONE"): "OR-WARS", ("OR", "KELEM WELEGA ZONE"): "OR-KELE",
    ("OR", "HORO GUDRU WELEGA ZONE"): "OR-HORO", ("OR", "BURAYU SPECIAL ZONE"): "OR-BURA",
    ("SO", "SHINILE ZONE"): "SO-SHIN", ("SO", "JIJIGA ZONE"): "SO-JIJI", ("SO", "DEGEHABUR ZONE"): "SO-DEGE",
    ("SO", "WARDER ZONE"): "SO-WARD", ("SO", "KORAHE ZONE"): "SO-KORA", ("SO", "FIK ZONE"): "SO-FIK",
    ("SO", "GODE ZONE"): "SO-GODE", ("SO", "AFDER ZONE"): "SO-AFDE", ("SO", "LIBEN ZONE"): "SO-LIBE",
    ("BG", "METEKEL ZONE"): "BG-METE", ("BG", "ASOSSA ZONE"): "BG-ASOS", ("BG", "KEMASHI ZONE"): "BG-KEMA",
    ("BG", "PAWE SPECIAL WEREDA"): "BG-PAWE", ("BG", "MAO KOMO SPECIAL WEREDA"): "BG-MAOK",
    ("GA", "AGNEWAK ZONE"): "GA-AGNE", ("GA", "NUWER ZONE"): "GA-NUWE", ("GA", "MEZHENGER ZONE"): "GA-MEZH",
    ("GA", "ETANG SPECIAL WEREDA"): "GA-ETAN",
    ("SN", "GURAGE ZONE"): "SN-GURA", ("SN", "HADIYA ZONE"): "SN-HADI", ("SN", "KEMBATA TIMBARO ZONE"): "SN-KEMB",
    ("SN", "SIDAMA ZONE"): "SN-SIDA", ("SN", "GEDEO ZONE"): "SN-GEDE", ("SN", "WOLYITA ZONE"): "SN-WOLA",
    ("SN", "SOUTH OMO ZONE"): "SN-SOMO", ("SN", "SHEKA ZONE"): "SN-SHEK", ("SN", "KEFFA ZONE"): "SN-KEFA",
    ("SN", "GAMO GOFA ZONE"): "SN-GAMO", ("SN", "BENCH MAJI ZONE"): "SN-BENC", ("SN", "YEM SPECIAL WEREDA"): "SN-YEM",
    ("SN", "AMARO SPECIAL WEREDA"): "SN-AMAR", ("SN", "BURJI SPECIAL WEREDA"): "SN-BURJ",
    ("SN", "KONSO SPECIAL WEREDA"): "SN-KODE", ("SN", "DERASHE SPECIAL WEREDA"): "SN-KODE",  # merged (Alle split from both)
    ("SN", "DAWURO ZONE"): "SN-DAWU", ("SN", "BASKETO SPECIAL WEREDA"): "SN-BASK", ("SN", "KONTA SPECIAL WEREDA"): "SN-KONT",
    ("SN", "SILTI ZONE"): "SN-SILT", ("SN", "ALABA SPECIAL WEREDA"): "SN-ALAB",
    ("SN", "HAWASSA CITY ADMINISTRATION-ZONE"): "SN-HAWA",
    ("HR", "HARARI REGION"): "HR", ("DD", "DIRE DAWA CITY ADMINISTRATION"): "DD",
    ("AA", "AKAKI KALITI SUB CITY"): "AA-AKAK", ("AA", "NEFAS SILK-LAFTO SUB CITY"): "AA-NEFA",
    ("AA", "KOLFE KERANIYO SUB CITY"): "AA-KOLF", ("AA", "GULELE SUB CITY"): "AA-GULE", ("AA", "LIDETA SUB CITY"): "AA-LIDE",
    ("AA", "KIRKOS SUB CITY"): "AA-KIRK", ("AA", "ARADA SUB CITY"): "AA-ARAD", ("AA", "ADDIS KETEMA SUB CITY"): "AA-ADKE",
    ("AA", "YEKA SUB CITY"): "AA-BOYE", ("AA", "BOLE SUB CITY"): "AA-BOYE",  # Lemi Kura (2020) was cut from both
}

# Current COD-AB zone (adm2_pcode) -> 2007 unit. Woreda overrides below take precedence.
ADM2_UNIT = {
    # Tigray (whole region; contested areas 1-3 were Tigray in 2007)
    **{p: "TI" for p in ["ET0101", "ET0102", "ET0103", "ET0104", "ET0106", "ET0107", "ET9901", "ET9902", "ET9903"]},
    "ET0201": "AF-Z1", "ET0202": "AF-Z2", "ET0203": "AF-Z3", "ET0204": "AF-Z4", "ET0205": "AF-Z5",
    "ET0301": "AM-NGON", "ET0311": "AM-NGON", "ET0312": "AM-NGON", "ET0302": "AM-SGON", "ET0303": "AM-NWEL",
    "ET0304": "AM-SWEL", "ET0305": "AM-NSHE", "ET0306": "AM-EGOJ", "ET0307": "AM-WGOJ", "ET0313": "AM-WGOJ",
    "ET0314": "AM-WGOJ", "ET0308": "AM-WAGH", "ET0309": "AM-AWI", "ET0310": "AM-OROM",
    "ET0401": "OR-WWEL", "ET0402": "OR-EWEL", "ET0403": "OR-ILUB", "ET0416": "OR-ILUB", "ET0404": "OR-JIMM",
    "ET0405": "OR-WSHE", "ET0406": "OR-NSHE", "ET0407": "OR-ESHE", "ET0408": "OR-ARSI", "ET0409": "OR-WHAR",
    "ET0410": "OR-EHAR", "ET0411": "OR-BALE", "ET0421": "OR-BALE", "ET0412": "OR-BORE", "ET0413": "OR-SWSH",
    "ET0414": "OR-GUJI", "ET0417": "OR-WARS", "ET0418": "OR-KELE", "ET0419": "OR-HORO",
    "ET0501": "SO-SHIN", "ET0502": "SO-JIJI", "ET0503": "SO-DEGE", "ET0507": "SO-WARD", "ET0505": "SO-KORA",
    "ET0510": "SO-FIK", "ET0504": "SO-FIK", "ET0506": "SO-GODE", "ET0508": "SO-AFDE", "ET0509": "SO-LIBE", "ET0511": "SO-LIBE",
    "ET0602": "BG-METE", "ET0603": "BG-ASOS", "ET0604": "BG-KEMA", "ET0605": "BG-MAOK",
    "ET1202": "GA-AGNE", "ET1201": "GA-NUWE", "ET1203": "GA-MEZH", "ET1204": "GA-ETAN",
    "ET0701": "SN-GURA", "ET0704": "SN-GURA", "ET0700": "SN-GURA", "ET0725": "SN-GURA", "ET0702": "SN-HADI",
    "ET0703": "SN-KEMB", "ET0726": "SN-KEMB", "ET0714": "SN-ALAB", "ET0720": "SN-SILT", "ET0724": "SN-YEM",
    "ET1602": "SN-SIDA", "ET1603": "SN-SIDA", "ET1604": "SN-SIDA", "ET1605": "SN-SIDA", "ET1601": "SN-HAWA",
    "ET0811": "SN-GEDE", "ET0801": "SN-WOLA", "ET0812": "SN-SOMO", "ET0805": "SN-SOMO", "ET0804": "SN-BASK",
    "ET0808": "SN-AMAR", "ET0810": "SN-BURJ", "ET0809": "SN-KODE", "ET0807": "SN-KODE", "ET0806": "SN-KODE",
    "ET0802": "SN-GAMO", "ET0803": "SN-GAMO", "ET1103": "SN-BENC", "ET1105": "SN-BENC", "ET1102": "SN-KEFA",
    "ET1101": "SN-SHEK", "ET1104": "SN-DAWU", "ET1106": "SN-KONT",
    "ET1301": "HR", "ET1501": "DD", "ET1502": "DD",
}
# (adm2_pcode, adm3_name) -> unit: towns that were 2007 special zones/weredas, and woredas of zones
# created after 2007 that came from two 2007 zones.
ADM3_UNIT = {
    ("ET0314", "Bahir Dar town"): "AM-BDAR", ("ET0304", "Argoba"): "AM-ARGO",
    ("ET0407", "Adama town"): "OR-ADAM", ("ET0404", "Jimma town"): "OR-JIMT", ("ET0602", "Pawe"): "BG-PAWE",
    ("ET0420", "Burayu"): "OR-BURA",
    # Afar Mahi/Zone 6 (created after 2007): by area overlap with the 2016 zones
    ("ET0206", "Gerani"): "AF-Z1", ("ET0206", "Kilalu"): "AF-Z3", ("ET0206", "Sibaybi"): "AF-Z3", ("ET0206", "Yangudi"): "AF-Z3",
    ("ET0504", "Salahad"): "SO-GODE",
    # Oromia East Borena and West Guji (created after 2007) back to Borena, Guji and Bale
    ("ET0422", "Arero"): "OR-BORE", ("ET0422", "Dhas"): "OR-BORE", ("ET0422", "Wachile"): "OR-BORE",
    ("ET0422", "Gora Dola"): "OR-GUJI", ("ET0422", "Gumi Idalo"): "OR-GUJI", ("ET0422", "Liben"): "OR-GUJI",
    ("ET0422", "Negele town"): "OR-GUJI", ("ET0422", "Meda Welabu"): "OR-BALE", ("ET0422", "West Welabu"): "OR-BALE",
    ("ET0415", "Abaya"): "OR-BORE", ("ET0415", "Bule Hora"): "OR-BORE", ("ET0415", "Bule Hora town"): "OR-BORE",
    ("ET0415", "Dugda Dawa"): "OR-BORE", ("ET0415", "Gelana (West Guji)"): "OR-BORE", ("ET0415", "Melka Soda"): "OR-BORE",
    ("ET0415", "Suro Berguda"): "OR-BORE", ("ET0415", "Birbirsa Kojowa"): "OR-GUJI", ("ET0415", "Hambela Wamena"): "OR-GUJI",
    ("ET0415", "Kercha"): "OR-GUJI", ("ET0415", "Kercha town"): "OR-GUJI",
}
ADDIS_SUBCITY = {"Akaki Kality Sub City": "AA-AKAK", "Nifas Silk Lafto Sub City": "AA-NEFA", "Kolfe Keraniyo Sub City": "AA-KOLF",
                 "Gulele Sub City": "AA-GULE", "Lideta Sub City": "AA-LIDE", "Kirkos Sub City": "AA-KIRK", "Arada Sub City": "AA-ARAD",
                 "Addis Ketema Sub City": "AA-ADKE", "Yeka Sub City": "AA-BOYE", "Bole Sub City": "AA-BOYE", "Lemi Kura Sub City": "AA-BOYE"}
# Shager City (2022) woredas other than Burayu came from the Shewa zones around Addis Ababa:
# each goes to the 2007 Shewa zone it shares the longest border with.
SHAGER = "ET0420"
SHEWA = ["OR-WSHE", "OR-NSHE", "OR-ESHE", "OR-SWSH"]

NUM = r"(?:[\d,]+|-)"
ROW = re.compile(r"^\s*(.*?)\s+" + r"\s+".join(["(" + NUM + ")"] * 9) + r"\s*$")
CAPS = re.compile(r"^[A-Z][A-Z0-9 .'/()&-]+$")


def report_text(rid: str) -> str:
    txt = RAW / "txt" / f"{rid}.txt"
    if not txt.exists():
        txt.parent.mkdir(exist_ok=True)
        subprocess.run(["pdftotext", "-layout", str(RAW / f"{rid}.pdf"), str(txt)], check=True)
    return txt.read_text()


def parse_table31(text: str) -> list[tuple[str, str, int]]:
    """(panel, ethnic group label, total both sexes) for every row of every Table 3.1 panel."""
    out = []
    intable = False; lastcaps = None; panel = None; pending = ""
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("Table 3.1 Population by Urban-Rural"):
            intable = True; pending = ""; continue
        if re.match(r"^Table \d", s):
            intable = False; continue
        if (not intable or not s or re.fullmatch(r"\d+", s) or s.startswith("---") or "URBAN + RURAL" in s
                or s.startswith("Both") or s.startswith("Ethnic Group")):
            continue
        m = ROW.match(ln)
        if m:
            name = (pending + " " + m.group(1)).strip(); pending = ""
            v = [0 if x == "-" else int(x.replace(",", "")) for x in m.groups()[1:]]
            if name.lower().startswith("all groups"):
                panel = lastcaps
            out.append((panel, name, v[0]))
        elif CAPS.match(s) and len(s) > 3:
            lastcaps = s; pending = ""
        else:
            pending = (pending + " " + s).strip()
    return out


def census_table() -> pd.DataFrame:
    """unit_id, panel, label, count; checks every panel's rows against its 'All Groups' line."""
    rows = []
    for rid, reg in REPORTS.items():
        for panel, label, n in parse_table31(report_text(rid)):
            if rid == "39211":
                if panel not in NATIONAL_PANELS:
                    continue
                reg_p = NATIONAL_PANELS[panel]
            else:
                reg_p = reg
                if (reg_p, panel) not in PANEL_UNIT:
                    if panel.endswith("REGION") or panel.endswith("CITY ADMINISTRATION") or panel in SKIP_PANELS:
                        continue  # regional panels (zone panels are used)
                    raise ValueError(f"unmapped panel {panel!r} in report {rid}")
            rows.append((PANEL_UNIT[(reg_p, panel)], f"{reg_p}|{panel}", label, n))
    d = pd.DataFrame(rows, columns=["unit_id", "panel", "label", "count"])
    allg = d[d.label.str.lower().str.startswith("all groups")].groupby("panel")["count"].sum()
    body = d[~d.label.str.lower().str.startswith("all groups")]
    chk = body.groupby("panel")["count"].sum()
    bad = (chk - allg).abs()
    if (bad > 0).any():
        raise ValueError(f"panel totals do not add up: {bad[bad > 0].to_dict()}")
    return body


def units() -> gpd.GeoDataFrame:
    gdb = next(RAW.glob("hdx/*.gdb"))
    w = gpd.read_file(gdb, layer="eth_admin3")[["adm1_name", "adm2_name", "adm2_pcode", "adm3_name", "adm3_pcode", "geometry"]]
    w["unit_id"] = w.adm2_pcode.map(ADM2_UNIT)
    ov = pd.Series([ADM3_UNIT.get((a, b)) for a, b in zip(w.adm2_pcode, w.adm3_name)], index=w.index)
    w.loc[ov.notna(), "unit_id"] = ov[ov.notna()]
    aa = w.adm2_pcode == "ET1401"
    w.loc[aa, "unit_id"] = w.loc[aa, "adm3_name"].map(ADDIS_SUBCITY)
    w["geometry"] = w.geometry.make_valid()
    # Shager City: longest shared border with a 2007 Shewa zone
    m = w.to_crs(32637)
    shewa = m[m.unit_id.isin(SHEWA)].dissolve("unit_id")
    for i in m.index[(m.adm2_pcode == SHAGER) & m.unit_id.isna()]:
        b = m.geometry[i].boundary
        lens = {u: b.intersection(g.buffer(50)).length for u, g in shewa.geometry.items()}
        w.loc[i, "unit_id"] = max(lens, key=lens.get) if max(lens.values()) > 0 else "OR-WSHE"
    missing = w[w.unit_id.isna()]
    if len(missing):
        raise ValueError(f"woredas without a 2007 unit: {missing[['adm2_name', 'adm3_name']].values.tolist()[:10]}")
    u = w[["unit_id", "geometry"]].dissolve("unit_id").reset_index()
    u["admin_level"] = [1 if x in ("TI", "HR", "DD") else 2 for x in u.unit_id]
    return gpd.GeoDataFrame(u, crs=w.crs).to_crs(4326)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def run():
    from pipeline.build import AdapterResult  # noqa: F401
    from pipeline.model_tier4 import model_regions
    tab = census_table()
    xw = crosswalk()
    c = tab.merge(xw, left_on="label", right_on="source_code", how="left")
    miss = sorted(c[c.group_id.isna()].label.unique())
    if miss:
        raise ValueError(f"crosswalk.csv lacks {miss}")
    c["count"] = c["count"] * c["share"]
    c = c[c["count"] > 0]
    counts = c.groupby(["unit_id", "group_id"], as_index=False).agg(count=("count", "sum"), basis=("basis", "first"),
                                                                    confidence=("confidence", "first"))
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    u = units()
    names = tab.groupby("unit_id").panel.apply(lambda s: " + ".join(sorted(set(p.split("|")[1].title() for p in s))))
    pop = tab.groupby("unit_id")["count"].sum()
    u["name"] = u.unit_id.map(names)
    u["source_pop"] = u.unit_id.map(pop)
    nounit = sorted(set(pop.index) - set(u.unit_id)); nogeo = sorted(set(u.unit_id) - set(pop.index))
    if nounit or nogeo:
        raise ValueError(f"census units without boundaries {nounit}; boundaries without counts {nogeo}")
    u = u[["unit_id", "name", "admin_level", "source_pop", "geometry"]]
    res = model_regions(ISO3, u, counts)
    res.meta.update({"sources": ["CSA 2007 Population and Housing Census, Table 3.1 (regional reports; Tigray from the national report)"],
                     "units_2007": int(len(u)), "census_pop_used": int(pop.sum()), "stale": True,
                     "placement": "within-zone placement modelled from GREG homelands (D-020)"})
    return res
