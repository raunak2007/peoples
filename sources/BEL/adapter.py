"""Belgium: Census 2021 place of birth (Eurostat 1 km grid), placed by statistical sector in Flanders
and Brussels, Tier 3.

Counts (kept): the 2021 census grid (Eurostat, EU regulation 2018/1799; Belgian cells supplied by
Statbel) gives per 1 km cell the population born in Belgium, in another EU state and elsewhere.
Born in Belgium -> the residual majority leaf (brief section 5). The foreign-born of each class are
split into countries of birth so that the national totals equal Eurostat migr_pop3ctb (1 January
2021); each country then takes its ethnic mix (pipeline.origin.origin_mix).

Where people live (city detail; docs/reports/city_detail/impl_bel.md):

1. Regions and communes. The grid cells are shared out over the 565 communes (2025 boundaries) by
   area. Which countries the foreign-born of a commune come from is set by iterative proportional
   fitting: rows = Flemish communes, Brussels communes and Wallonia as a whole (each row's EU-born
   and non-EU-born total from the grid), columns = the national country totals, seed = the
   commune's population by birth nationality (Flanders: Provincies in Cijfers, 218 countries,
   1 Jan 2026; Brussels: IBSA table 1.3.2.4, 70 countries + "other" per continent, 1 Jan 2026;
   Wallonia: the same IBSA table's Walloon row).
2. Inside Flemish and Brussels communes, each country's people are placed on statistical sectors
   (pipeline.finesplit.disaggregate) in proportion to:
   - Flanders (9,845 sectors): the sector's people of that birth nationality for the 50 largest
     origins, else of its group (14 groups: Maghreb, Turkish, other African, East-EU, ...);
     born in Belgium by population minus 0.8 x people with a foreign birth nationality
     (Provincies in Cijfers, 2026).
   - Brussels (724 sectors): the sector's people of that current-nationality group (IBSA Monitoring
     des quartiers 2025: EU-14, French, EU-13, Turkey, North Africa, sub-Saharan Africa, Latin
     America, other OECD, other); born in Belgium by the remainder (Belgians and rest of Europe).
   The commune is the rescale group, so the grid is matched per commune and the sector split kept.
3. Wallonia keeps the 1 km cells (cut to Wallonia), with the Walloon country split from step 1
   and the 10 km rescale group, as before. Cells under 50 people use their 10 km cell's EU / non-EU
   shares.

Statbel's own open-data portal (statbel.fgov.be, data.gov.be) answers automated clients with a
captcha, so the regional and city portals above are used instead (all official, open).
"""
from __future__ import annotations

import csv
import gettext
import json
import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ISO3 = "BEL"
CC = "BE"
RAW = ROOT / "data" / "raw" / ISO3.lower()
CITY = RAW / "city"
SOURCE_ID = ISO3
YEAR = 2021
MAJORITY = "nwe.belgian"
MIX_FILE = f"eurostat_migr_pop3ctb_{CC}_2021.json"
MIX_DIM = "c_birth"
SMALL = 50
LEAF_MIN = 0.001          # leaves under 0.1% of an origin country's mix are dropped (renormalised)
CLASS_MIN = 0.0005        # Walloon class mix: leaves under 0.05% dropped, as before
TINY = 0.1
QUANTUM = 1.0             # finesplit: (commune, country) rows under 1 person x sectors go in 1-person chunks
BLEND = 0.02              # IPF seed: 2% national country mix, so every origin can occur everywhere
BORN_ABROAD = 0.8         # share of people with a foreign birth nationality born abroad (BE: ~2.4 M foreign-born
                          # of ~3.0 M with a foreign birth nationality, 2026); sets the born-in-Belgium proxy
EU = {"BE", "BG", "CZ", "DK", "DE", "EE", "IE", "EL", "ES", "FR", "HR", "IT", "CY", "LV", "LT", "LU", "HU", "MT", "NL",
      "AT", "PL", "PT", "RO", "SI", "SK", "FI", "SE"}
ISO2_FIX = {"EL": "GRC", "UK": "GBR", "XK": "XKX", "RS_ME": "SRB", "AN": "CUW",
            "EX_SU": "SUN", "EX_YU": "YUG", "CZ_SK": "CSK"}
# Former states (Eurostat c_birth EX_SU, EX_YU, CZ_SK; Flemish and Brussels birth nationality):
# their people take the successor states' mixes, weighted by Belgium's own country-of-birth
# counts for those states.
SUCCESSORS = {
    "SUN": ["RUS", "UKR", "BLR", "MDA", "ARM", "GEO", "AZE", "KAZ", "UZB", "TKM", "KGZ", "TJK", "EST", "LVA", "LTU"],
    "YUG": ["SRB", "MNE", "BIH", "HRV", "SVN", "MKD", "XKX"],
    "CSK": ["CZE", "SVK"],
}
PSEUDO_EU = {"SUN": False, "YUG": False, "CSK": True}
FALLBACK = {
    "CHN": {"eas.han.unspecified": 1.0}, "RUS": {"eeu.russian": 1.0}, "USA": {"edn.american": 1.0},
    "CAN": {"edn.canadian": 1.0},
    "BRA": {"mix.pardo_bra": 0.453, "edn.branco_bra": 0.435, "afd.afro_brazilian": 0.102},
    "PER": {"mix.mestizo_per": 0.602, "ind.quechua": 0.223, "edn.blanco_per": 0.059, "afd.afro_peruvian": 0.036, "ind.aymara": 0.024},
    "ECU": {"mix.mestizo_ecu": 0.775, "mix.montubio": 0.077, "ind.kichwa.unspecified": 0.077, "afd.afro_ecuadorian": 0.048, "edn.blanco_ecu": 0.022},
    "GTM": {"mix.ladino_gtm": 0.56, "ind.central_american_indigenous_unspecified": 0.437},
}

# Fine-data files (data/raw/bel/city/; URLs in docs/reports/city_detail/impl_bel.md)
SECTORS = CITY / "statbel_sectors.gpkg"                          # Statbel sectors (geo.api.vlaanderen.be), EPSG:31370
FL_SEC_GROUPS = CITY / "flanders" / "gnat14_statsec_2026.csv"    # sector x 14 birth-nationality groups
FL_GEM_GROUPS = CITY / "flanders" / "gnat14_gemeente_2026.csv"   # same by commune (fills suppressed sectors)
FL_SEC_TOP = CITY / "flanders" / "gnat_top50_statsec_2026.csv.gz"  # sector x 50 largest birth nationalities
FL_GEM_DETAIL = CITY / "flanders" / "gnat_detail_gemeente_2026.csv"  # commune x 218 birth nationalities
BX_XLSX = CITY / "ibsa" / "1.3_population_nationalites_20260826.xlsx"  # IBSA nationality tables
BX_SECTORS = CITY / "ibsa" / "mdq_ref_S.geojson"                 # Monitoring des quartiers sectors (EPSG:31370 coordinates)
BX_SEC_DIR = CITY / "ibsa" / "mdq_S2025"                         # sector shares (%), density
BX_DATASETS = {"EU14": 65584, "EU13": 65587, "OECD": 65590, "NAF": 65593, "TUR": 65596, "LAT": 65599,
               "SSA": 65602, "OTH": 65605, "FR": 65608}
BX_DENSITY = 65613
BX_COMMUNES = {"Anderlecht": "21001", "Auderghem": "21002", "Berchem-Sainte-Agathe": "21003", "Bruxelles": "21004",
               "Etterbeek": "21005", "Evere": "21006", "Forest": "21007", "Ganshoren": "21008", "Ixelles": "21009",
               "Jette": "21010", "Koekelberg": "21011", "Molenbeek-Saint-Jean": "21012", "Saint-Gilles": "21013",
               "Saint-Josse-ten-Noode": "21014", "Schaerbeek": "21015", "Uccle": "21016",
               "Watermael-Boitsfort": "21017", "Woluwe-Saint-Lambert": "21018", "Woluwe-Saint-Pierre": "21019",
               "Région wallonne": "WAL"}

FL_GROUP_COLS = {"belgischegeboortenationaliteit": "BE", "nederlandsegeboortenationaliteit": "NED",
                 "fransegeboortenationaliteit": "FRA", "zuid-europese(eu)geboortenationaliteit": "ZEU",
                 "noord/west-europese(eu)geboortenationaliteit": "NWE", "oost-europese(eu)geboortenationaliteit": "OEU",
                 "oost-europese(niet-eu)geboortenationaliteit": "ONE", "anderrijkoesolandgeboortenationaliteit": "RIJ",
                 "maghrebgeboortenationaliteit": "MAG", "turksegeboortenationaliteit": "TUR",
                 "andereafrikaansegeboortenationaliteit": "AFR", "andereaziatischegeboortenationaliteit": "AZI",
                 "anderecentraal/zuid-amerikaansegeboortenationaliteit": "CZA", "onbekendegeboortenationaliteit": "ONB"}
FL_POP_COL = "aantalinwonersvolgensrijksregister"

NL_FIX = {"Bezette Palestijnse gebieden": "PSE", "Bolivië": "BOL", "Brunei Darussalam": "BRN", "Centraal-Afrika": "CAF",
          "Democratische Republiek Congo": "COD", "Georgië": "GEO", "Guinea": "GIN", "Joegoslavië": "YUG",
          "Kirgistan": "KGZ", "Kosovo": "XKX", "Madagascar": "MDG", "Micronesië": "FSM", "Servië en Montenegro": "SRB",
          "Sint Lucia": "LCA", "Sovjet-Unie": "SUN", "Swaziland": "SWZ", "Tanzanië": "TZA", "Tsjecho-Slowakije": "CSK",
          "Vaticaanstad": "VAT", "Verenigd Koninkrijk (ET ander land van Azië)": "HKG", "onbepaald": None}
FR_FIX = {"Russie ou URSS": ("RUS", "SUN"), "Serbie et ex-Yougoslavie": ("SRB", "MNE", "YUG"), "Iraq": ("IRQ",),
          "République démocratique du Congo": ("COD",), "Macédoine du Nord": ("MKD",), "Tchéquie": ("CZE",)}

ZEU = {"ITA", "ESP", "PRT", "GRC", "MLT", "CYP"}
NWE = {"DEU", "AUT", "LUX", "IRL", "DNK", "SWE", "FIN"}
OEU = {"POL", "ROU", "BGR", "HUN", "CZE", "SVK", "SVN", "HRV", "EST", "LVA", "LTU", "CSK"}
RIJ = {"GBR", "CHE", "NOR", "ISL", "LIE", "USA", "CAN", "AUS", "NZL", "JPN", "KOR", "ISR"}
MAGHREB = {"MAR", "DZA", "TUN", "LBY", "MRT"}
EU14 = {"DEU", "AUT", "LUX", "NLD", "DNK", "ESP", "PRT", "FIN", "GRC", "IRL", "SWE", "ITA"}
EU13 = {"LVA", "LTU", "BGR", "MLT", "CYP", "POL", "EST", "CZE", "ROU", "SVK", "HUN", "SVN", "HRV", "CSK"}
OECD_OTHER = {"AUS", "CAN", "KOR", "USA", "JPN", "NZL", "ISR"}
NAF = {"DZA", "LBY", "TUN", "MAR", "EGY"}


# ---------------------------------------------------------------- countries

@lru_cache(maxsize=1)
def _groups() -> pd.DataFrame:
    return pd.read_csv(ROOT / "taxonomy" / "country_groups.csv", dtype=str, keep_default_na=False).set_index("iso3")


def _continent(iso3: str) -> str:
    if iso3 in SUCCESSORS:
        return "Europe"
    g = _groups()
    return g.at[iso3, "continent"] if iso3 in g.index else ""


def _europe(iso3: str) -> bool:
    if iso3 in SUCCESSORS:
        return True
    g = _groups()
    return iso3 in g.index and g.at[iso3, "europe"] == "1"


def fl_group(c: str) -> str:
    """Flemish 14-group scheme (Provincies in Cijfers birth-nationality groups) of an origin."""
    if c == "NLD":
        return "NED"
    if c == "FRA":
        return "FRA"
    if c in ZEU:
        return "ZEU"
    if c in NWE:
        return "NWE"
    if c in OEU:
        return "OEU"
    if c in RIJ:
        return "RIJ"
    if c in MAGHREB:
        return "MAG"
    if c == "TUR":
        return "TUR"
    if c in SUCCESSORS or _europe(c) or c in {"ARM", "GEO", "AZE"}:
        return "ONE"
    return {"Africa": "AFR", "Asia": "AZI", "Americas": "CZA", "Oceania": "RIJ"}.get(_continent(c), "ONB")


def bx_group(c: str) -> str:
    """Brussels Monitoring des quartiers nationality group used to place an origin's people. Rest of
    Europe has no sector series in 2025: western non-EU Europe follows EU-14, the rest EU-13."""
    if c == "FRA":
        return "FR"
    if c in EU14:
        return "EU14"
    if c in EU13:
        return "EU13"
    if c == "TUR":
        return "TUR"
    if c in NAF:
        return "NAF"
    if c in OECD_OTHER:
        return "OECD"
    if c in {"GBR", "CHE", "NOR", "ISL", "LIE", "AND", "MCO", "SMR", "VAT"}:
        return "EU14"
    if c in SUCCESSORS or _europe(c):
        return "EU13"
    return {"Africa": "SSA", "Americas": "LAT"}.get(_continent(c), "OTH")


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s)


@lru_cache(maxsize=None)
def _name_index(lang: str) -> dict[str, str]:
    import pycountry
    t = gettext.translation("iso3166-1", pycountry.LOCALES_DIR, languages=[lang])
    m = {}
    for c in pycountry.countries:
        for nm in {c.name, getattr(c, "common_name", c.name), getattr(c, "official_name", c.name)}:
            m[_norm(t.gettext(nm))] = c.alpha_3
    return m


def nl_country(name: str) -> str | None:
    if name in NL_FIX:
        return NL_FIX[name]
    base = re.sub(r"\s*\(ET .*\)$", "", name)          # overseas territories -> the parent state
    return _name_index("nl").get(_norm(base))


def national_counts() -> dict[str, float]:
    d = json.loads((RAW / MIX_FILE).read_text())
    idx = d["dimension"][MIX_DIM]["category"]["index"]
    return {k: float(d["value"].get(str(i), 0) or 0) for k, i in idx.items()}


@lru_cache(maxsize=1)
def national_by_country() -> pd.DataFrame:
    """Eurostat foreign-born, BE 2021, by origin (ISO3 or a former state), with the EU class."""
    import pycountry
    rows = []
    for k, v in national_counts().items():
        if v <= 0 or k == CC:
            continue
        if k in ISO2_FIX:
            iso = ISO2_FIX[k]
        elif len(k) == 2 and pycountry.countries.get(alpha_2=k):
            iso = pycountry.countries.get(alpha_2=k).alpha_3
        else:
            continue
        eu = PSEUDO_EU[iso] if iso in PSEUDO_EU else (k in EU)
        rows.append((iso, eu, v))
    d = pd.DataFrame(rows, columns=["iso3", "eu", "n"]).groupby(["iso3", "eu"], as_index=False)["n"].sum()
    return d.set_index("iso3")


def mix_for(iso3: str) -> dict[str, float]:
    sys.path.insert(0, str(ROOT))
    from pipeline.origin import origin_mix
    if iso3 in SUCCESSORS:
        nat = national_by_country()["n"]
        w = {s: float(nat.get(s, 0.0)) for s in SUCCESSORS[iso3]}
        tot = sum(w.values()) or 1.0
        out: dict[str, float] = {}
        for s, ws in w.items():
            for g, v in mix_for(s).items():
                out[g] = out.get(g, 0.0) + ws / tot * v
        return out
    m = origin_mix(iso3, destination=ISO3)
    if m:
        return m
    if iso3 in FALLBACK:
        fb = FALLBACK[iso3]
        return {g: v / sum(fb.values()) for g, v in fb.items()}
    return {"unk.foreign_unspecified": 1.0}


# ---------------------------------------------------------------- crosswalk

def write_crosswalk() -> None:
    """One row per (origin country, leaf): BE|C|<ISO3> -> the origin's mix; BE|NAT -> majority."""
    nat = national_by_country()
    rows = []

    def add(src, label, mix, basis, conf, note):
        mix = {g: v for g, v in mix.items() if v >= LEAF_MIN} or mix
        s = sum(mix.values())
        items = sorted(((g, v / s) for g, v in mix.items()), key=lambda x: -x[1])
        shares = [round(v, 8) for _, v in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        rows.extend([src, label, g, sh, basis, conf, note] for (g, _), sh in zip(items, shares))

    add(f"{CC}|NAT", "Born in the reporting country", {MAJORITY: 1.0}, "residual", "medium", "brief section 5: majority residual")
    for iso, r in nat.sort_values("n", ascending=False).iterrows():
        cls = "EU" if r["eu"] else "non-EU"
        if iso in SUCCESSORS:
            note = (f"former state: successors {', '.join(SUCCESSORS[iso])} weighted by their BE 2021 "
                    f"country-of-birth counts; {int(r['n'])} born there ({cls})")
        else:
            note = f"origin_mix({iso}); Eurostat migr_pop3ctb BE 2021: {int(r['n'])} born there ({cls})"
        add(f"{CC}|C|{iso}", f"Born in {iso} ({cls})", mix_for(iso), "birthplace",
            "low" if iso in SUCCESSORS else "medium", note)
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


# ---------------------------------------------------------------- fine tables

def _num(x) -> float:
    """Swing table cell: '1.234' -> 1234; 'x' (suppressed, 1-4 people) -> NaN; '-', '' -> 0."""
    if not isinstance(x, str):
        return 0.0 if x is None or (isinstance(x, float) and np.isnan(x)) else float(x)
    x = x.strip()
    if x in ("x", "?"):
        return np.nan
    if x in ("-", "", "."):
        return 0.0
    return float(x.replace(".", "").replace(",", "."))


def _impute(sec: pd.DataFrame, gem: pd.Series) -> np.ndarray:
    """Fill suppressed sector cells ('x', 1-4 people) with the commune remainder shared equally,
    clipped to [1, 4]; 2 where the commune value is unknown too. sec: nis, key, value (NaN = x);
    gem: (nis, key) -> commune value."""
    sec = sec.copy()
    gem = gem.groupby(level=[0, 1]).sum(min_count=1)
    miss = sec["value"].isna()
    if not miss.any():
        return sec["value"].to_numpy()
    known = sec[~miss].groupby(["nis", "key"])["value"].sum()
    nmiss = sec[miss].groupby(["nis", "key"]).size()
    rem = (gem.reindex(nmiss.index) - known.reindex(nmiss.index).fillna(0)) / nmiss
    fill = rem.clip(1, 4).fillna(2.0)
    idx = pd.MultiIndex.from_frame(sec.loc[miss, ["nis", "key"]])
    sec.loc[miss, "value"] = fill.reindex(idx).to_numpy()
    return sec["value"].to_numpy()


@lru_cache(maxsize=1)
def fl_commune_detail() -> pd.DataFrame:
    """Flemish communes x origin (ISO3 / former state), birth nationality 1 Jan 2026."""
    d = pd.read_csv(FL_GEM_DETAIL, dtype=str, keep_default_na=False)
    d = d[d["geo_code"].str.startswith("gemeente_")]
    d["nis"] = d["geo_code"].str.replace("gemeente_", "", regex=False)
    d = d[~d["nis"].str.startswith("21")]                       # Brussels: '?' (not covered)
    m = d.drop(columns=["geo_code", "gemeente"]).melt(id_vars="nis", var_name="name", value_name="raw")
    m["key"] = m["name"].map(nl_country)
    m["value"] = m["raw"].map(_num).fillna(2.0)
    m = m[m["key"].notna() & (m["value"] > 0)]
    return m.groupby(["nis", "key"], as_index=False)["value"].sum()


@lru_cache(maxsize=1)
def fl_sector_table() -> pd.DataFrame:
    """Flemish fine table (finesplit format): fine_id = sector, parent_id = commune, fcat, count.
    fcat: 'g:<group>' (14 birth-nationality groups; g:BE = Belgian), 'c:<ISO3>' (the 50 largest
    origins), '_T' (population, Rijksregister)."""
    g = pd.read_csv(FL_SEC_GROUPS, dtype=str, keep_default_na=False)
    g = g[~g["geo"].str.startswith("#")]
    g["sector"] = g["geo"].str.extract(r"\(([0-9A-Z-]{9})\)\s*$")[0]
    g = g[g["sector"].notna() & ~g["sector"].fillna("").str.endswith("ZZZZ")]
    sec2nis = sector_commune()
    g["nis"] = g["sector"].map(sec2nis).fillna(g["sector"].str[:5])   # 2025 mergers: new commune code
    g = g[~g["nis"].str.startswith("21")]
    gm = pd.read_csv(FL_GEM_GROUPS, dtype=str, keep_default_na=False)
    gm = gm[~gm["geo"].str.startswith("#")]
    det = pd.read_csv(FL_GEM_DETAIL, dtype=str, keep_default_na=False, usecols=["geo_code", "gemeente"])
    name2nis = dict(zip(det["gemeente"], det["geo_code"].str.replace("gemeente_", "", regex=False)))
    gm["nis"] = gm["geo"].map(name2nis)
    gm = gm[gm["nis"].notna()]
    cols = list(FL_GROUP_COLS) + [FL_POP_COL]
    keymap = {**FL_GROUP_COLS, FL_POP_COL: "_T"}
    sec = g[["sector", "nis"] + cols].melt(id_vars=["sector", "nis"], var_name="col", value_name="raw")
    sec["key"] = sec["col"].map(keymap)
    sec["value"] = sec["raw"].map(_num)
    gml = gm[["nis"] + cols].melt(id_vars="nis", var_name="col", value_name="raw")
    gml["key"] = gml["col"].map(keymap)
    gem = gml.assign(value=gml["raw"].map(_num)).set_index(["nis", "key"])["value"]
    sec["value"] = _impute(sec[["nis", "key", "value"]], gem)
    sec["fcat"] = np.where(sec["key"] == "_T", "_T", "g:" + sec["key"])
    # born in Belgium ~ population minus the foreign-born; the foreign-born are about BORN_ABROAD
    # of the people with a foreign birth nationality (the rest are Belgium-born children)
    wide = sec.pivot_table(index=["sector", "nis"], columns="key", values="value", aggfunc="sum").fillna(0.0)
    natp = (wide["_T"] - BORN_ABROAD * (wide["_T"] - wide["BE"]).clip(lower=0)).clip(lower=0)
    natp = natp.rename("value").reset_index().assign(fcat="g:NAT")
    out = [sec[["sector", "nis", "fcat", "value"]], natp[["sector", "nis", "fcat", "value"]]]
    t = pd.read_csv(FL_SEC_TOP, dtype=str, keep_default_na=False)
    t["codsec"] = t["codsec"].str.replace("_", "-", regex=False)   # Swing item codes write '-' as '_'
    t = t[~t["codsec"].str.endswith("ZZZZ")]
    t["nis"] = t["codsec"].map(sec2nis).fillna(t["codsec"].str[:5])
    t = t[~t["nis"].str.startswith("21")]
    t["key"] = t["country"].map(nl_country)
    t = t[t["key"].notna()].copy()
    t["value"] = t["value"].map(_num)
    cd = fl_commune_detail().set_index(["nis", "key"])["value"]
    t["value"] = _impute(t[["nis", "key", "value"]], cd)
    t = t.groupby(["codsec", "nis", "key"], as_index=False)["value"].sum()
    t["fcat"] = "c:" + t["key"]
    out.append(t.rename(columns={"codsec": "sector"})[["sector", "nis", "fcat", "value"]])
    f = pd.concat(out, ignore_index=True)
    f = f[f["value"] > 0]
    return f.rename(columns={"sector": "fine_id", "nis": "parent_id", "value": "count"}).reset_index(drop=True)


@lru_cache(maxsize=1)
def bx_commune_detail() -> pd.DataFrame:
    """IBSA table 1.3.2.4 (birth nationality, 1 Jan 2026): Brussels communes and the Walloon region
    x origin (ISO3 / former state). 'Autres pays' of a continent and 'Océanie' are spread over the
    origins not listed, by their national counts."""
    import openpyxl
    wb = openpyxl.load_workbook(BX_XLSX, read_only=True)
    rows = list(wb["1.3.2.4"].iter_rows(values_only=True))
    r3, r4, head = rows[3], rows[4], rows[6]
    cont_map = {"Europe": "Europe", "Afrique": "Africa", "Asie": "Asia", "Amérique": "Americas"}
    fr = _name_index("fr")
    nat = national_by_country()
    universe = set(nat.index)
    cont, sub, spec, listed = None, None, [], set()
    for j in range(1, len(head)):
        if r3[j]:
            cont = str(r3[j]).split(" (")[0].strip()
        if r4[j]:
            sub = str(r4[j]).strip()
        nm = head[j]
        if nm is None:
            if r3[j] and str(r3[j]).startswith("Océanie"):
                spec.append((j, "Oceania", None))
            continue
        nm = str(nm).strip()
        if "(total)" in nm or "\n" in nm:
            continue
        if nm == "Autres pays":
            spec.append((j, "EuropeRest" if (cont == "Europe" and sub and sub.startswith("Reste")) else cont_map.get(cont, cont), None))
            continue
        codes = FR_FIX.get(nm) or ((fr[_norm(nm)],) if _norm(nm) in fr else ())
        listed.update(codes)
        spec.append((j, cont, codes))

    def others(section):
        if section == "EuropeRest":
            return sorted(c for c in universe - listed if _europe(c) and not nat.at[c, "eu"] and c != "TUR")
        return sorted(c for c in universe - listed if _continent(c) == section and not (_europe(c) and section != "Asia"))

    out = []
    for r in rows[7:]:
        name = str(r[0]).strip() if r[0] else ""
        if name not in BX_COMMUNES:
            continue
        acc: dict[str, float] = {}
        for j, section, codes in spec:
            v = float(r[j] or 0)
            if v <= 0:
                continue
            cs = list(codes) if codes is not None else others(section)
            w = np.array([float(nat["n"].get(c, 0.0)) for c in cs])
            if not len(cs) or w.sum() <= 0:
                continue
            for c, wc in zip(cs, w):
                acc[c] = acc.get(c, 0.0) + v * wc / w.sum()
        out.extend((BX_COMMUNES[name], c, v) for c, v in acc.items())
    return pd.DataFrame(out, columns=["nis", "key", "value"])


@lru_cache(maxsize=1)
def bx_sector_table() -> tuple[pd.DataFrame, gpd.GeoDataFrame]:
    """Brussels fine table (IBSA Monitoring des quartiers, 2025): sector x nationality group,
    counts = share x population (density x area), and the 724 sector polygons (EPSG:31370)."""
    sec = gpd.read_file(BX_SECTORS)
    sec = sec.set_crs(31370, allow_override=True)          # coordinates are Belgian Lambert 72
    sec["sector"] = sec["code"].astype(str)
    sec["name"] = sec["name"].map(lambda d: d.get("fr") if isinstance(d, dict) else str(d))
    sec["area_km2"] = sec.geometry.area / 1e6
    ids = dict(zip(sec["id"].astype(int), sec["sector"]))

    def ds(i):
        d = json.loads((BX_SEC_DIR / f"{i}.json").read_text())
        return pd.Series({ids[e["id"]]: (e["value"] if e["flag"] != "GM" else np.nan)
                          for e in d["entries"] if e["id"] in ids}).reindex(sec["sector"])

    pop = (ds(BX_DENSITY).fillna(0.0).to_numpy() * sec["area_km2"].to_numpy())
    sec["pop"] = pop.round(1)
    fr = ds(BX_DATASETS["FR"]).fillna(0.0).to_numpy() / 100.0
    fine, ssum = [], np.zeros(len(sec))
    for k, i in BX_DATASETS.items():
        sh = ds(i).fillna(0.0).to_numpy() / 100.0
        if k == "EU14":
            sh = np.clip(sh - fr, 0, None)
        ssum += sh
        fine.append(pd.DataFrame({"fine_id": sec["sector"].to_numpy(), "fcat": f"g:{k}", "count": sh * pop}))
    fine.append(pd.DataFrame({"fine_id": sec["sector"].to_numpy(), "fcat": "g:BE", "count": np.clip(1 - ssum, 0, 1) * pop}))
    fine.append(pd.DataFrame({"fine_id": sec["sector"].to_numpy(), "fcat": "_T", "count": pop}))
    fine = pd.concat(fine, ignore_index=True)
    fine["parent_id"] = fine["fine_id"].str[:5]
    return fine[fine["count"] > 0].reset_index(drop=True), sec


# ---------------------------------------------------------------- geography

@lru_cache(maxsize=1)
def sectors() -> gpd.GeoDataFrame:
    s = gpd.read_file(SECTORS)
    fl = s["NISCODE"].str[0].isin(list("1347")) | s["NISCODE"].str[:2].isin(["23", "24"])
    s["region"] = np.where(s["NISCODE"].str.startswith("21"), "BXL", np.where(fl, "FL", "WAL"))
    return s


@lru_cache(maxsize=1)
def sector_commune() -> dict[str, str]:
    """Sector code -> commune (2025 NIS code; merged communes keep their old sector codes)."""
    s = sectors()
    return dict(zip(s["CODSEC"], s["NISCODE"]))


@lru_cache(maxsize=1)
def communes() -> gpd.GeoDataFrame:
    s = sectors()[["NISCODE", "region", "geometry"]].copy()
    s["geometry"] = s.geometry.buffer(0)
    c = s.dissolve(by="NISCODE", as_index=False, aggfunc={"region": "first"})
    return c.rename(columns={"NISCODE": "nis"})[["nis", "region", "geometry"]]


def grid() -> pd.DataFrame:
    g = pd.read_csv(RAW / f"census_grid_2021_{CC}_birthplace.csv")
    g = g[g.SPATIAL.str.contains("CRS3035RES1000m") & (g["T"] > 0)].copy()
    g["cell"] = g.SPATIAL.str.split("_").str[-1]
    g["y"] = g.cell.str.extract(r"N(\d+)E")[0].astype(int)
    g["x"] = g.cell.str.extract(r"E(\d+)$")[0].astype(int)
    g["k10"] = "N" + (g.y // 10000).astype(str) + "E" + (g.x // 10000).astype(str)
    cats = ["NAT", "EU_OTH", "OTH"]
    s = g[cats].clip(lower=0).to_numpy(float)
    rs = s.sum(axis=1, keepdims=True)
    t10 = g.groupby("k10")[cats].sum().clip(lower=0)
    t10 = t10.div(t10.sum(axis=1).replace(0, np.nan), axis=0).reindex(g.k10).to_numpy()
    use10 = ((g["T"].to_numpy() < SMALL) | (rs[:, 0] <= 0)) & ~np.isnan(t10).any(axis=1)
    sh = np.where(use10[:, None], t10, np.divide(s, rs, out=np.zeros_like(s), where=rs > 0))
    sh = np.nan_to_num(sh)
    sh[sh.sum(axis=1) == 0, 0] = 1.0
    n = sh / sh.sum(axis=1, keepdims=True) * g["T"].to_numpy()[:, None]
    for i, c in enumerate(cats):
        g[c] = n[:, i]
    g = g.reset_index(drop=True)
    g.attrs["cells_using_10km_mix"] = int(use10.sum())
    return g


def cell_pieces(g: pd.DataFrame) -> gpd.GeoDataFrame:
    """Each 1 km cell cut by the communes; frac = piece area / the cell's area inside Belgium."""
    geom = shapely.box(g.x.to_numpy(), g.y.to_numpy(), g.x.to_numpy() + 1000, g.y.to_numpy() + 1000)
    cells = gpd.GeoDataFrame({"cell": g["cell"].to_numpy()}, geometry=geom, crs=3035).to_crs(31370)
    com = communes()
    p = gpd.overlay(cells, com, how="intersection", keep_geom_type=True)
    p["area"] = p.geometry.area
    p["frac"] = p["area"] / p.groupby("cell")["area"].transform("sum")
    lost = cells[~cells["cell"].isin(p["cell"])]
    if len(lost):  # cells touching no commune (coast, border): the nearest commune takes them whole
        nn = gpd.sjoin_nearest(lost, com, how="left").drop_duplicates("cell")
        nn["frac"] = 1.0
        p = pd.concat([p, nn[["cell", "nis", "region", "frac", "geometry"]]], ignore_index=True)
    return gpd.GeoDataFrame(p, geometry="geometry", crs=31370)


# ---------------------------------------------------------------- country split (IPF)

def ipf(seed: pd.DataFrame, rows: pd.Series, cols: pd.Series, iters: int = 500) -> pd.DataFrame:
    """seed: units x countries (>= 0); rows: unit totals; cols: country totals (same sum)."""
    x = seed.to_numpy(float).copy()
    r = rows.reindex(seed.index).to_numpy(float)
    c = cols.reindex(seed.columns).fillna(0).to_numpy(float)
    for _ in range(iters):
        rs = x.sum(axis=1)
        x *= np.divide(r, rs, out=np.zeros_like(r), where=rs > 0)[:, None]
        cs = x.sum(axis=0)
        x *= np.divide(c, cs, out=np.zeros_like(c), where=cs > 0)[None, :]
        if np.abs(x.sum(axis=1) - r).max() < 1e-6 * max(r.max(), 1.0):
            break
    return pd.DataFrame(x, index=seed.index, columns=seed.columns)


def country_split(units: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """units: index = commune NIS or 'WAL'; columns EU_OTH, OTH (grid counts). Returns long
    (unit, iso3, eu, count): each row's foreign-born split by origin, national totals kept."""
    nat = national_by_country()
    local = pd.concat([fl_commune_detail(), bx_commune_detail()], ignore_index=True)
    local = local.pivot_table(index="nis", columns="key", values="value", aggfunc="sum", fill_value=0.0)
    out, info = [], {}
    for eu, cls in ((True, "EU_OTH"), (False, "OTH")):
        cs = nat[nat["eu"] == eu]["n"]
        R = units[cls].astype(float)
        M = cs / cs.sum() * R.sum()
        natshare = cs / cs.sum()
        loc = local.reindex(index=units.index, columns=cs.index).fillna(0.0)
        tot = loc.sum(axis=1)
        sh = loc.div(tot.replace(0, np.nan), axis=0)
        sh = sh.apply(lambda r: r if r.notna().all() else natshare, axis=1).fillna(0.0)
        seed = ((1 - BLEND) * sh + BLEND * natshare).mul(R, axis=0)
        x = ipf(seed, R, M)
        l = x.stack().rename("count").reset_index()
        l.columns = ["unit", "iso3", "count"]
        l["eu"] = eu
        out.append(l[l["count"] > 0])
        info[cls] = {"rows": int(len(R)), "rows_without_local_data": int((tot <= 0).sum()),
                     "max_row_err": round(float((x.sum(axis=1) - R).abs().max()), 3),
                     "max_col_err": round(float((x.sum(axis=0) - M).abs().max()), 3)}
    return pd.concat(out, ignore_index=True), info


# ---------------------------------------------------------------- run

def run():
    sys.path.insert(0, str(ROOT))
    from pipeline.build import AdapterResult
    from pipeline.finesplit import check_invariant, disaggregate
    g = grid()
    p = cell_pieces(g)
    cats = ["NAT", "EU_OTH", "OTH"]
    gv = g.set_index("cell")
    for c in cats + ["T"]:
        p[c] = p["cell"].map(gv[c]).to_numpy() * p["frac"].to_numpy()
    p["k10"] = p["cell"].map(gv["k10"])
    fine_reg = p["region"].isin(["FL", "BXL"]).to_numpy()
    com_tot = p[fine_reg].groupby("nis")[cats + ["T"]].sum()
    wal_tot = p[~fine_reg][cats + ["T"]].sum().rename("WAL").to_frame().T
    rows = pd.concat([com_tot, wal_tot])
    split, ipf_info = country_split(rows[["EU_OTH", "OTH"]])
    xw = crosswalk()[["source_code", "group_id", "share", "basis", "confidence"]]

    # Flanders + Brussels: commune x origin -> statistical sectors
    fl_fine = fl_sector_table()
    bx_fine, bx_sec = bx_sector_table()
    fine = pd.concat([fl_fine, bx_fine[["fine_id", "parent_id", "fcat", "count"]]], ignore_index=True)
    cc = split[split["unit"] != "WAL"].rename(columns={"unit": "unit_id"}).copy()
    cc["source_code"] = f"{CC}|C|" + cc["iso3"]
    is_bx = cc["unit_id"].str.startswith("21").to_numpy()
    cc["fcat"] = np.where(is_bx, "g:" + cc["iso3"].map(bx_group),
                          "c:" + cc["iso3"] + "|g:" + cc["iso3"].map(fl_group))
    natc = com_tot["NAT"].rename("count").rename_axis("unit_id").reset_index()
    natc["source_code"] = f"{CC}|NAT"
    natc["fcat"] = "g:NAT|g:BE"
    coarse = pd.concat([cc[["unit_id", "source_code", "count", "fcat"]], natc], ignore_index=True)
    coarse = coarse[coarse["count"] > 0].reset_index(drop=True)
    fsplit = disaggregate(coarse, fine, quantum=QUANTUM, seed=20261203)
    check_invariant(coarse.drop(columns="fcat"), fsplit, ["source_code"], tol=1e-6)
    used = fsplit.groupby(fsplit["fcat_used"].str.split(":").str[0])["count"].sum()
    fm = fsplit.merge(xw, on="source_code")
    fm["count"] = fm["count"] * fm["share"]
    fm = fm.rename(columns={"parent_id": "rg"})[["unit_id", "rg", "group_id", "count", "basis", "confidence"]]

    # Wallonia: 1 km cells cut to Wallonia, with the Walloon country split
    wal = split[split["unit"] == "WAL"]
    mixes = [pd.DataFrame({"cls": ["NAT"], "group_id": [MAJORITY], "share": [1.0], "basis": ["residual"], "confidence": ["medium"]})]
    wal_top = {}
    for eu, cls in ((True, "EU_OTH"), (False, "OTH")):
        w = wal[wal["eu"] == eu].set_index("iso3")["count"]
        w = w / w.sum()
        wal_top[cls] = {k: round(float(v), 3) for k, v in w.sort_values(ascending=False).head(8).items()}
        m = xw[xw["source_code"].isin(f"{CC}|C|" + w.index)].copy()
        m["w"] = m["source_code"].str.split("|").str[-1].map(w) * m["share"]
        mix = m.groupby("group_id")["w"].sum()
        mix = mix[mix >= CLASS_MIN]
        mix = mix / mix.sum()
        mixes.append(pd.DataFrame({"cls": cls, "group_id": mix.index, "share": mix.to_numpy(),
                                   "basis": "birthplace", "confidence": "low"}))
    wmix = pd.concat(mixes, ignore_index=True)
    wp = p[~fine_reg][["cell", "k10", "NAT", "EU_OTH", "OTH", "T", "geometry"]]
    wp = wp.dissolve(by="cell", as_index=False, aggfunc={"NAT": "sum", "EU_OTH": "sum", "OTH": "sum", "T": "sum", "k10": "first"})
    wp["unit_id"] = wp["cell"]
    wl = wp[["unit_id", "k10"] + cats].melt(id_vars=["unit_id", "k10"], var_name="cls", value_name="n")
    wl = wl[wl["n"] > 0].merge(wmix, on="cls")
    wl["count"] = wl["n"] * wl["share"]
    wl = wl.rename(columns={"k10": "rg"})[["unit_id", "rg", "group_id", "count", "basis", "confidence"]]

    # rows under TINY people are pooled per rescale group into its most populous unit (as before)
    m = pd.concat([fm, wl], ignore_index=True)
    agg = dict(count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
    m = m.groupby(["unit_id", "rg", "group_id"], as_index=False).agg(**agg)
    upop = m.groupby("unit_id")["count"].sum()
    ur = m[["unit_id", "rg"]].drop_duplicates()
    ur["pop"] = ur["unit_id"].map(upop)
    anchor = ur.sort_values("pop").groupby("rg")["unit_id"].last()
    tiny = m["count"] < TINY
    sm = m[tiny].groupby(["rg", "group_id"], as_index=False).agg(**agg)
    sm["unit_id"] = sm["rg"].map(anchor)
    counts = pd.concat([m[~tiny], sm], ignore_index=True).groupby(["unit_id", "group_id"], as_index=False).agg(**agg)
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR

    # units: Flemish Statbel sectors and Brussels MdQ sectors (rescale group = commune), Walloon cells
    s = sectors()
    fls = s[s["region"] == "FL"].rename(columns={"CODSEC": "unit_id", "NISCODE": "rescale_group", "SECNAAM": "name"})
    flpop = fl_fine[fl_fine["fcat"] == "_T"].set_index("fine_id")["count"]
    fls["source_pop"] = fls["unit_id"].map(flpop).fillna(0.0)
    fls["admin_level"] = 10
    bxs = bx_sec.rename(columns={"sector": "unit_id", "pop": "source_pop"})
    bxs["rescale_group"] = bxs["unit_id"].str[:5]
    bxs["admin_level"] = 10
    wpu = wp.rename(columns={"k10": "rescale_group", "T": "source_pop"})
    wpu["name"] = wpu["unit_id"]
    wpu["admin_level"] = 9
    cols = ["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]
    units = gpd.GeoDataFrame(pd.concat([fls[cols], bxs[cols], wpu[cols]], ignore_index=True), geometry="geometry", crs=31370)
    units = units[units.geometry.notna() & ~units.geometry.is_empty].to_crs(4326)
    lost = set(counts["unit_id"]) - set(units["unit_id"])
    meta = {"sources": ["Eurostat Census 2021 1 km grid V3 (country file)", f"Eurostat {MIX_FILE[:-5]}",
                        "Provincies in Cijfers (provincies.incijfers.be): birth nationality by statistical sector and commune, 1 Jan 2026",
                        "IBSA 1.3 Population - nationalites (1 Jan 2026); IBSA Monitoring des quartiers sector series (2025)",
                        "Statbel statistical sectors (geo.api.vlaanderen.be, StatistischeSectoren)"],
            "unit_level": "statistical sector (Flanders, Brussels); 1 km census grid cell (Wallonia)",
            "mix_level": "commune (Flanders, Brussels) / region (Wallonia) country split by IPF to national country-of-birth totals; "
                         "sector placement by birth nationality (Flanders) or nationality group (Brussels)",
            "units": int(len(units)), "population": float(g["T"].sum()),
            "born_abroad_share": float(g[["EU_OTH", "OTH"]].to_numpy().sum() / g[cats].to_numpy().sum()),
            "cells_using_10km_mix": g.attrs.get("cells_using_10km_mix"),
            "ipf": ipf_info, "wallonia_country_split_top": wal_top,
            "finesplit_people_by_fcat_kind": {(k or "none"): round(float(v)) for k, v in used.items()},
            "counts_for_units_without_polygon": len(lost)}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units, meta=meta)


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
