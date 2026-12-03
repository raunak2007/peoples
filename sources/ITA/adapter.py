"""Italy: ISTAT resident population on 1 January 2025 by comune and single citizenship (RCS), Tier 3.

Every resident is counted once by citizenship (DECISIONS D-008). Italian citizens are the residual
majority leaf (brief section 5). Foreign citizens get their citizenship country's ethnic mix from
this project's own build of that country (pipeline.origin.origin_mix), materialised in
crosswalk.csv by `python3 sources/ITA/adapter.py crosswalk`.

Citizenship, not country of birth, is used: the birth file counts ~1M Italians born abroad
(oriundi from Argentina, Brazil, Switzerland, Germany, Venezuela; Istrian and Libyan Italians)
as foreign-born, which would need diaspora overrides; citizenship leaves naturalised Italians
(about 1.6M since 2002) in the residual instead (stated in source.yaml).
Units: ISTAT generalised comune boundaries of 1 Jan 2025 (same vintage as the counts);
counts are matched to the grid per province (rescale_group, DECISIONS D-014).

Inside each comune (city detail audit, approach B, pipeline.finesplit): ISTAT "Censimento
permanente, dati per sezioni di censimento 2023" (31 Dec 2023) counts every census section's
Italians (IT1-IT3), EU foreigners (ST16) and non-EU foreigners (ST19); in the 14 metropolitan
capitals it adds each section's ten largest citizenships (CIT_n_<ISO3>). Each comune's counts are
split over its populated sections: Italians by Italians; a citizenship named in that capital by
its own column; other EU / non-EU citizenships by EU / non-EU foreigners (in the capitals, minus
the named ones). Comune totals are kept; the province stays the rescale_group. Polygons: ISTAT
basi territoriali 2021 (sections), populated sections only; each comune's unpopulated sections
are one polygon without counts. `python3 sources/ITA/adapter.py sections` builds the section
table and the boundary extracts (data/raw/ita/city/sez2023_table.parquet, sez21/R<nn>.parquet),
downloading each region's boundaries and deleting the archive afterwards (disk).
"""
from __future__ import annotations

import csv
import gettext
import sys
import unicodedata
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "ita"
ISO3 = "ITA"
SOURCE_ID = "ITA"
YEAR = 2025
MAJORITY = "seu.italian_people"
ITALY_CODE = "100"

# ISTAT names pycountry's Italian locale does not know.
NAME_ISO3 = {"Federazione russa": "RUS", "Moldova": "MDA", "Palestina": "PSE", "Kazakhstan": "KAZ",
             "Kosovo": "XKX", "Sud Sudan": "SSD", "Myanmar/Birmania": "MMR", "Brunei Darussalam": "BRN",
             "Timor Leste": "TLS", "Santa Lucia": "LCA"}
# Categories with no origin country, or origins with no build yet.
NO_ORIGIN = {"Apolide": "unk.foreign_unspecified", "Stato della Città del Vaticano": "unk.foreign_unspecified"}
FALLBACK = {
    "CHN": {"eas.han.unspecified": 1.0},
    "RUS": {"eeu.russian": 1.0},
    "USA": {"edn.american": 1.0},
    "CAN": {"edn.canadian": 1.0},
    # IBGE Censo 2022 national cor ou raça: pardo 45.3, branco 43.5, preto 10.2
    "BRA": {"mix.pardo_bra": 0.453, "edn.branco_bra": 0.435, "afd.afro_brazilian": 0.102},
    # INEI Censo 2017 self-identification (12+): mestizo 60.2, quechua 22.3, blanco 5.9, afro 3.6, aymara 2.4
    "PER": {"mix.mestizo_per": 0.602, "ind.quechua": 0.223, "edn.blanco_per": 0.059, "afd.afro_peruvian": 0.036, "ind.aymara": 0.024},
    # INEC Censo 2022: mestizo 77.5, montubio 7.7, indigena 7.7, afroecuatoriano 4.8, blanco 2.2
    "ECU": {"mix.mestizo_ecu": 0.775, "mix.montubio": 0.077, "ind.kichwa.unspecified": 0.077, "afd.afro_ecuadorian": 0.048, "edn.blanco_ecu": 0.022},
    # INE Censo 2018: ladino 56.0, maya 41.7, xinka 1.8 (Maya peoples not split: no leaf per Maya people yet)
    "GTM": {"mix.ladino_gtm": 0.56, "ind.central_american_indigenous_unspecified": 0.437},
}


CITY = RAW / "city"
SEZ_TABLE = CITY / "sez2023_table.parquet"
SEZ_CIT = CITY / "sez2023_capitals_cit.parquet"
SEZ_DIR = CITY / "sez21"
BASI_URL = "https://www.istat.it/storage/cartografia/basi_territoriali/2021/R{:02d}_21.zip"
SIMPLIFY_M = 3.0      # boundary simplification (metres, UTM 32N) for the section extracts
QUANTUM = 50          # people per chunk when a small count is split over many sections (finesplit)
FS_SEED = 20231231


def _xlsx_rows(z, name):
    import io
    from python_calamine import CalamineWorkbook
    w = CalamineWorkbook.from_filelike(io.BytesIO(z.read(name)))
    rows = w.get_sheet_by_name(w.sheet_names[0]).to_python()
    return pd.DataFrame(rows[1:], columns=rows[0])


def prepare_table() -> None:
    """Section table (all regions) and the capitals' top-10 citizenship columns, as Parquet."""
    import zipfile
    z = zipfile.ZipFile(CITY / "Dati_regionali_2023.zip")
    parts = []
    for n in sorted(x for x in z.namelist() if x.endswith("_sezioni.xlsx")):
        d = _xlsx_rows(z, n)
        d["IT"] = d.IT1 + d.IT2 + d.IT3
        parts.append(d[["PROCOM", "SEZ21_ID", "P1", "IT", "ST1", "ST16", "ST19"]])
        print(n, len(d), flush=True)
    t = pd.concat(parts, ignore_index=True)
    t["SEZ21_ID"] = t.SEZ21_ID.astype("int64")
    for c in ["P1", "IT", "ST1", "ST16", "ST19"]:
        t[c] = t[c].astype("int32")
    t.to_parquet(SEZ_TABLE, index=False)
    z = zipfile.ZipFile(CITY / "Comuni_2023.zip")
    cit = []
    for n in sorted(x for x in z.namelist() if x.endswith("_sezioni.xlsx")):
        d = _xlsx_rows(z, n)
        cc = [c for c in d.columns if c.startswith("CIT_")]
        x = d[["PROCOM", "SEZ21_ID"] + cc].melt(id_vars=["PROCOM", "SEZ21_ID"], var_name="col", value_name="count")
        x["iso3"] = x.col.str.split("_").str[-1]
        cit.append(x[["PROCOM", "SEZ21_ID", "iso3", "count"]])
        print(n, cc, flush=True)
    c = pd.concat(cit, ignore_index=True)
    c["SEZ21_ID"] = c.SEZ21_ID.astype("int64")
    c["count"] = c["count"].astype("int32")
    c.to_parquet(SEZ_CIT, index=False)


def prepare_region(r: int) -> None:
    """Download one region's 2021 section boundaries, keep the populated sections (simplified) and
    each comune's unpopulated area as one polygon, write sez21/R<nn>.parquet, delete the archive."""
    import hashlib
    import subprocess
    out = SEZ_DIR / f"R{r:02d}.parquet"
    if out.exists():
        return
    SEZ_DIR.mkdir(parents=True, exist_ok=True)
    z = CITY / "basi2021" / f"R{r:02d}_21.zip"
    z.parent.mkdir(parents=True, exist_ok=True)
    if not z.exists():
        subprocess.run(["curl", "-s", "-f", "-L", "-m", "1800", "-o", str(z), BASI_URL.format(r)], check=True)
    sha = hashlib.sha256(z.read_bytes()).hexdigest()
    g = gpd.read_file(f"zip://{z}!SHP/R{r:02d}_21_WGS84.shp", columns=["PRO_COM", "SEZ21_ID"])
    t = pd.read_parquet(SEZ_TABLE, columns=["SEZ21_ID", "P1"])
    pop = set(t.loc[t.P1 > 0, "SEZ21_ID"])
    g["SEZ21_ID"] = g.SEZ21_ID.astype("int64")
    g["populated"] = g.SEZ21_ID.isin(pop)
    g["geometry"] = g.geometry.simplify(SIMPLIFY_M, preserve_topology=True)
    a = g[g.populated][["SEZ21_ID", "PRO_COM", "geometry"]]
    b = g[~g.populated].dissolve(by="PRO_COM", as_index=False)[["PRO_COM", "geometry"]]
    b["SEZ21_ID"] = -1
    x = gpd.GeoDataFrame(pd.concat([a, b[["SEZ21_ID", "PRO_COM", "geometry"]]], ignore_index=True), crs=g.crs).to_crs(4326)
    x["PRO_COM"] = x.PRO_COM.astype(int).map(lambda v: f"{v:06d}")
    x.to_parquet(out, index=False, compression="zstd")
    (SEZ_DIR / f"R{r:02d}.sha256").write_text(f"{z.name} {sha} {BASI_URL.format(r)}\n")
    z.unlink()
    print(f"R{r:02d}: {len(a)} populated sections, {len(b)} unpopulated-area polygons, {out.stat().st_size / 1e6:.1f} MB", flush=True)


def _norm(s: str) -> str:
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().strip()


def name_to_iso3() -> dict[str, str]:
    import pycountry
    it = gettext.translation("iso3166-1", pycountry.LOCALES_DIR, languages=["it"])
    m = {}
    for c in pycountry.countries:
        for n in {c.name, getattr(c, "common_name", c.name), getattr(c, "official_name", c.name)}:
            m[_norm(it.gettext(n))] = c.alpha_3
    return m


def mix_for(iso3: str) -> tuple[dict[str, float], str, str]:
    sys.path.insert(0, str(ROOT))
    from pipeline.origin import origin_mix
    m = origin_mix(iso3, destination=ISO3)
    if m:
        return m, f"origin_mix({iso3})", "medium"
    if iso3 in FALLBACK:
        fb = FALLBACK[iso3]
        return {g: v / sum(fb.values()) for g, v in fb.items()}, f"fallback for {iso3} (no build yet)", "low"
    return {"unk.foreign_unspecified": 1.0}, f"no build for {iso3}", "low"


def load() -> pd.DataFrame:
    d = pd.read_csv(RAW / "x" / "Dati_cittadinanza_2025.csv", sep=";", dtype={"Codice Istat": str, "Codice stato di cittadinanza": str})
    d = d[d["Codice Istat"].str.len() == 6]  # comuni only (the file also has province/region totals)
    return d.rename(columns={"Codice Istat": "com", "Codice stato di cittadinanza": "code", "Stato di cittadinanza": "label", "Totale": "n"})


def write_crosswalk() -> None:
    d = load()
    names = d[["code", "label"]].drop_duplicates().sort_values("code")
    iso = name_to_iso3()
    rows = []
    for code, label in names.itertuples(index=False):
        src = f"IT|{code}"
        if code == ITALY_CODE:
            rows.append([src, label, MAJORITY, 1.0, "residual", "medium", "Italian citizens: majority residual (brief section 5)"])
            continue
        if label in NO_ORIGIN:
            rows.append([src, label, NO_ORIGIN[label], 1.0, "citizenship", "low", "no origin country (rule 7)"])
            continue
        o = NAME_ISO3.get(label) or iso.get(_norm(label))
        if o is None:
            raise ValueError(f"no ISO3 for {label!r}")
        mix, note, conf = mix_for(o)
        items = sorted(mix.items(), key=lambda x: -x[1])
        shares = [round(s, 8) for _, s in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        rows += [[src, label, g, s, "citizenship", conf, note] for (g, _), s in zip(items, shares)]
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def fine_chain(code: str, label: str, iso: dict, named: set) -> str:
    """Fine categories to try for one RCS citizenship (pipeline.finesplit chain). Citizenships
    named in no capital share one chain, so counts rows are not multiplied by origin."""
    if code == ITALY_CODE:
        return "IT"
    if label == "Apolide":
        return "FOR"
    o = NAME_ISO3.get(label) or iso.get(_norm(label))
    from pipeline.finesplit import origin_group
    rest = "EU_REST|EU|FOR" if origin_group(o, "eu27_2020") == "1" else "NEU_REST|NEU|FOR"
    return f"CIT_{o}|{rest}" if o in named else rest


def read_sections(com25: "gpd.GeoDataFrame") -> tuple[pd.DataFrame, "gpd.GeoDataFrame"]:
    """Section table in long form (fine_id, parent_id, fcat, count) and section polygons, parent = 2025 comune."""
    from pipeline.finesplit import assign_parent, origin_group
    t = pd.read_parquet(SEZ_TABLE)
    t = t[t.P1 > 0]
    files = sorted(SEZ_DIR.glob("R*.parquet"))
    geo = gpd.GeoDataFrame(pd.concat([gpd.read_parquet(f) for f in files], ignore_index=True), crs=4326)
    sec = geo[geo.SEZ21_ID >= 0]
    t = t[t.SEZ21_ID.isin(set(sec.SEZ21_ID))]          # regions whose boundaries are extracted
    # parent comune (2025): the section's comune code where it still exists, else by location (mergers)
    c25 = set(com25.unit_id)
    geo["parent_id"] = geo.PRO_COM.where(geo.PRO_COM.isin(c25))
    lost = geo.parent_id.isna()
    if lost.any():
        geo.loc[lost, "parent_id"] = assign_parent(geo[lost], com25).values
    par = geo[geo.SEZ21_ID >= 0].set_index("SEZ21_ID").parent_id
    t["parent_id"] = t.SEZ21_ID.map(par)
    t["fine_id"] = t.SEZ21_ID.astype(str)
    long = t.rename(columns={"P1": "_T", "ST16": "EU", "ST19": "NEU", "ST1": "FOR"}).melt(
        id_vars=["fine_id", "parent_id"], value_vars=["_T", "IT", "EU", "NEU", "FOR"], var_name="fcat", value_name="count")
    # 14 metropolitan capitals: ten named citizenships, and EU / non-EU minus the named ones
    c = pd.read_parquet(SEZ_CIT)
    c["iso3"] = c.iso3.replace({"KOS": "XKX"})
    c = c[c.SEZ21_ID.isin(set(t.SEZ21_ID))]
    c["fine_id"] = c.SEZ21_ID.astype(str)
    c["parent_id"] = c.SEZ21_ID.map(par)
    c["eu"] = c.iso3.map(lambda o: origin_group(o, "eu27_2020") == "1")
    named = c.groupby(["fine_id", "eu"])["count"].sum().unstack(fill_value=0).reindex(columns=[False, True], fill_value=0)
    tt = t.set_index("fine_id")
    rest = pd.DataFrame({"EU_REST": (tt.ST16 - named[True].reindex(tt.index, fill_value=0)).clip(lower=0),
                         "NEU_REST": (tt.ST19 - named[False].reindex(tt.index, fill_value=0)).clip(lower=0)})
    rest = rest[tt.index.isin(set(c.fine_id))]
    rest["parent_id"] = tt.parent_id.reindex(rest.index)
    rest = rest.reset_index().melt(id_vars=["fine_id", "parent_id"], var_name="fcat", value_name="count")
    cit = c.assign(fcat="CIT_" + c.iso3)[["fine_id", "parent_id", "fcat", "count"]]
    fine = pd.concat([long, rest, cit], ignore_index=True)
    fine = fine[fine["count"] > 0]
    geo["unit_id"] = np.where(geo.SEZ21_ID >= 0, geo.SEZ21_ID.astype(str), geo.parent_id + "~rest")
    geo["fine_id"] = geo["unit_id"]
    geo["name"] = np.where(geo.SEZ21_ID >= 0, "sezione " + geo.SEZ21_ID.astype(str), "unpopulated sections " + geo.parent_id)
    geo["source_pop"] = geo.unit_id.map(tt.P1).fillna(0)
    dup = geo.unit_id.duplicated(keep=False)
    if dup.any():          # two merged comuni's unpopulated areas -> one polygon
        geo = pd.concat([geo[~dup], geo[dup].dissolve(by="unit_id", as_index=False)], ignore_index=True)
    return fine, geo[["fine_id", "parent_id", "name", "source_pop", "geometry"]]


def run():
    from pipeline.build import AdapterResult
    from pipeline import finesplit as FS
    d = load()
    d = d[d.n > 0]
    d["source_code"] = "IT|" + d.code
    xw = crosswalk()
    m = d.merge(xw[["source_code", "group_id", "share", "basis", "confidence"]], on="source_code", how="left")
    missing = m[m.group_id.isna()].source_code.unique()
    if len(missing):
        raise ValueError(f"crosswalk.csv lacks {list(missing)}; run `python3 sources/ITA/adapter.py crosswalk`")
    m["count"] = m.n * m.share
    iso = name_to_iso3()
    named = set(pd.read_parquet(SEZ_CIT, columns=["iso3"]).iso3.replace({"KOS": "XKX"})) if SEZ_CIT.exists() else set()
    chains = {c: fine_chain(c, l, iso, named) for c, l in d[["code", "label"]].drop_duplicates().itertuples(index=False)}
    m["fcat"] = m.code.map(chains)
    counts = m.groupby(["com", "group_id", "fcat"], as_index=False).agg(count=("count", "sum"), basis=("basis", "first"),
                                                                         confidence=("confidence", "first"))
    counts = counts.rename(columns={"com": "unit_id"})
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    pop = d.groupby("com").n.sum()
    units = gpd.read_file(RAW / "lim" / "Com01012025_g" / "Com01012025_g_WGS84.shp").to_crs(4326)
    units = units.rename(columns={"PRO_COM_T": "unit_id", "COMUNE": "name"})
    units["admin_level"] = 3
    units["source_pop"] = units.unit_id.map(pop).fillna(0)
    units["rescale_group"] = "P" + units["COD_UTS"].astype(str)
    unmatched = sorted(set(pop.index) - set(units.unit_id))
    foreign = d[d.code != ITALY_CODE].n.sum()
    units = units[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]]
    meta = {"sources": ["ISTAT RCS popolazione residente per cittadinanza 1.1.2025", "ISTAT confini comunali 1.1.2025 (generalizzati)"],
            "unit_level": "comune", "units": int(len(pop)), "unmatched_units": unmatched,
            "population": float(pop.sum()), "foreign_citizens": float(foreign)}
    if SEZ_TABLE.exists() and any(SEZ_DIR.glob("R*.parquet")):
        fine, geo = read_sections(units)
        split = set(fine.parent_id) & set(units.unit_id)
        out = FS.disaggregate(counts, fine[fine.parent_id.isin(split)], quantum=QUANTUM, seed=FS_SEED)
        FS.check_invariant(counts, out, ["group_id"])
        counts = out
        units = FS.replace_units(units, geo[geo.parent_id.isin(split)], clip=False)
        meta["sources"].append("ISTAT Censimento permanente, dati per sezioni di censimento 2023 (fine split)")
        meta["sources"].append("ISTAT basi territoriali 2021 (sections)")
        meta["unit_level"] = "comune, split into populated census sections (2023 data, 2021 sections)"
        meta["comuni_split"] = len(split)
        meta["sections"] = int((units.admin_level == 4).sum())
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units, meta=meta)


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
    elif sys.argv[1:2] == ["sections"]:
        if not SEZ_TABLE.exists() or not SEZ_CIT.exists():
            prepare_table()
        for r in [int(x) for x in sys.argv[2:]] or range(1, 21):
            prepare_region(r)
