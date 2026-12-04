"""Finland (mainland): Statistics Finland population 31 December 2025 by municipality, origin and
background country (StatFin 11rv) and by language (StatFin 11rm), Tier 3.

Background country is the parents' country of birth (the mother's if both are known and differ,
Statistics Finland's definition), so the second generation is counted. Persons of foreign
background -> the background country's ethnic mix (pipeline.origin.origin_mix).
Persons of Finnish background are split by the municipality's registered mother tongue among the
national languages (Finnish / Swedish / Sámi): Swedish -> nwe.finland_swede, Sámi -> nwe.sami_people,
Finnish -> nwe.finnish (basis language; the register's language is self-reported and is the only
source that counts Finland Swedes and Sámi). This assumes foreign-background residents are not
concentrated among national-language speakers, which slightly overstates Finland Swedes where
Swedes live (Ostrobothnia, Helsinki).
Åland is a separate WorldPop country (ALA) and its 16 municipalities are left out.
Units: GISCO LAU 2024 municipalities.

Helsinki (city detail audit, approach B, pipeline.finesplit): the municipality's counts are split
over its 147 osa-alueet (sub-districts) by Helsinki Region Infoshare "Aluesarjat" population by
mother tongue, 1 January 2025 (WFS layer avoindata:Aluesarjat_vaestorakenne_vr_2025): Finnish- and
Sámi-speaking Finns follow Finnish+Sámi speakers, Finland Swedes and Sweden-background residents
follow Swedish speakers, every other foreign background follows "other mother tongue". The
municipality total is kept and is the rescale_group (D-014).
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "fin"
ISO3 = "FIN"
SOURCE_ID = "FIN"
YEAR = 2025
ALAND = {"035", "043", "060", "062", "065", "076", "170", "295", "318", "417", "438", "478", "736", "766", "771", "941"}
AGGREGATES = {"SSS", "ULK", "EUR", "AFR", "AME", "AAS", "OSE"}
SPECIAL = {"890": ({"eeu.slavic_unspecified": 1.0}, "former Yugoslavia (rule 8)"),
           "810": ({"eeu.unspecified": 1.0}, "former Soviet Union (rule 8)"),
           "891": ({"eeu.serb": 1.0}, "former Serbia and Montenegro"),
           "200": ({"eeu.slavic_unspecified": 1.0}, "former Czechoslovakia (rule 8)"),
           "530": (None, "CUW"), "X": ({"unk.unspecified": 1.0}, "unknown (rule 7)")}
LANG_LEAF = {"Finnish": "nwe.finnish", "Swedish": "nwe.finland_swede", "Sami": "nwe.sami_people"}
FALLBACK = {
    "CHN": {"eas.han.unspecified": 1.0}, "RUS": {"eeu.russian": 1.0}, "USA": {"edn.american": 1.0},
    "CAN": {"edn.canadian": 1.0},
    "BRA": {"mix.pardo_bra": 0.453, "edn.branco_bra": 0.435, "afd.afro_brazilian": 0.102},
    "PER": {"mix.mestizo_per": 0.602, "ind.quechua": 0.223, "edn.blanco_per": 0.059, "afd.afro_peruvian": 0.036, "ind.aymara": 0.024},
    "ECU": {"mix.mestizo_ecu": 0.775, "mix.montubio": 0.077, "ind.kichwa.unspecified": 0.077, "afd.afro_ecuadorian": 0.048, "edn.blanco_ecu": 0.022},
    "GTM": {"mix.ladino_gtm": 0.56, "ind.central_american_indigenous_unspecified": 0.437},
}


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


def meta_map(table: str, i: int) -> dict[str, str]:
    v = json.loads((RAW / f"statfin_{table}_meta.json").read_text())["variables"][i]
    return dict(zip(v["valueTexts"], v["values"]))


def write_crosswalk() -> None:
    import pycountry
    rows = []

    def add(src, label, mix, basis, conf, note):
        items = sorted(mix.items(), key=lambda x: -x[1])
        shares = [round(s, 8) for _, s in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        rows.extend([src, label, g, s, basis, conf, note] for (g, _), s in zip(items, shares))

    for lang, leaf in LANG_LEAF.items():
        add(f"FI|246|{lang}", f"Finnish background, mother tongue {lang}", {leaf: 1.0}, "language", "medium",
            "Finnish-background residual split by the municipality's national-language shares")
    for label, code in meta_map("11rv", 1).items():
        if code in AGGREGATES or code == "246":
            continue
        if code in SPECIAL and SPECIAL[code][0] is not None:
            m, note = SPECIAL[code]; conf = "low"
        else:
            iso = SPECIAL[code][1] if code in SPECIAL else pycountry.countries.get(numeric=code).alpha_3
            m, note, conf = mix_for(iso)
        add(f"FI|{code}", label, m, "birthplace", conf, note + "; own or parents' country of birth")
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


CITY = RAW / "city"
HELSINKI = "091"
MERGED_2025 = {"588": "507"}


def helsinki_fine() -> tuple[pd.DataFrame, "gpd.GeoDataFrame"]:
    g = gpd.read_file(CITY / "hel_aluesarjat_vaestorakenne_vr_2025.geojson").drop_duplicates("kokotun")
    g["fine_id"] = "091-" + g.kokotun.astype(str)
    g["parent_id"] = HELSINKI
    g["name"] = "Helsinki, " + g.nimi
    for c in ["vr_vakiy", "vr_kiel_su_sa", "vr_kiel_ru", "vr_kiel_vier"]:
        g[c] = pd.to_numeric(g[c], errors="coerce").fillna(0)
    g["source_pop"] = g.vr_vakiy
    f = g.rename(columns={"vr_vakiy": "_T", "vr_kiel_su_sa": "FI_SA", "vr_kiel_ru": "SV", "vr_kiel_vier": "OTHER"}).melt(
        id_vars=["fine_id", "parent_id"], value_vars=["_T", "FI_SA", "SV", "OTHER"], var_name="fcat", value_name="count")
    return f, g[["fine_id", "parent_id", "name", "source_pop", "geometry"]].to_crs(4326)


# Espoo and Vantaa (city detail audit 2, approach B as for Helsinki): Helsinki Region Infoshare Aluesarjat
# 004p, population by mother tongue (Finnish+Sámi / Swedish / other) by area, 31 December 2025 (already in
# data/raw/fin/city/hel_004p_2025.csv), with HSY's seutukartta 2021 area polygons (CC BY 4.0): Espoo by its
# 88 pienalueet, Vantaa by its 61 tilastoalueet. Rows "Muut" (no area) are left out of the shares.
# Kauniainen (10,000 people) has only its total in 004p and stays one unit.
FINE = RAW / "fine"
CAPITAL = {"049": ("Espoo", "pien"), "092": ("Vantaa", "tila")}
LANG_FCAT = {"Yhteensä": "_T", "Suomi ja saame": "FI_SA", "Ruotsi": "SV", "Muu kieli": "OTHER"}


def capital_fine() -> tuple[pd.DataFrame, "gpd.GeoDataFrame"]:
    d = pd.read_csv(CITY / "hel_004p_2025.csv", dtype=str, encoding="latin-1")
    m = json.loads((CITY / "hel_004p_metadata.json").read_text())["variables"][0]
    d["code"] = d.Alue.map(dict(zip(m["valueTexts"], m["values"])))
    d = d[d["Ikä"] == "Yhteensä"]
    d["count"] = pd.to_numeric(d[d.columns[3]], errors="coerce").fillna(0)
    d["fcat"] = d["Äidinkieli"].map(LANG_FCAT)
    fs, gs = [], []
    for kunta, (name, level) in CAPITAL.items():
        g = gpd.read_file(FINE / f"hsy_seutukartta_{level}_2021.geojson")
        g = g[g.kunta.astype(str) == kunta].copy()
        g["kokotun"] = g.kokotun.astype(str)
        x = d[d.code.isin(set(g.kokotun))]
        f = x.assign(fine_id=kunta + "-" + x.code, parent_id=kunta)[["fine_id", "parent_id", "fcat", "count"]]
        names = x.drop_duplicates("code").set_index("code").Alue.str.replace(r"^\d+ \d+ ", "", regex=True)
        g["fine_id"] = kunta + "-" + g.kokotun
        g["parent_id"] = kunta
        g["name"] = name + ", " + g.kokotun.map(names).fillna(g.kokotun)
        g["source_pop"] = g.fine_id.map(f[f.fcat == "_T"].set_index("fine_id")["count"]).fillna(0)
        g = g.dissolve(by="fine_id", as_index=False, aggfunc="first")
        fs.append(f)
        gs.append(g[["fine_id", "parent_id", "name", "source_pop", "geometry"]].to_crs(4326))
    return pd.concat(fs, ignore_index=True), gpd.GeoDataFrame(pd.concat(gs, ignore_index=True), geometry="geometry", crs=4326)


def fine_cat(code: str) -> str:
    if code in ("FI|246|Finnish", "FI|246|Sami"):
        return "FI_SA"
    if code in ("FI|246|Swedish", "FI|752"):
        return "SV"
    return "OTHER"


def run():
    from pipeline.build import AdapterResult
    from pipeline import finesplit as FS
    area = meta_map("11rv", 0)
    d = pd.read_csv(RAW / "statfin_11rv_2025.csv", encoding="utf-8-sig")
    d.columns = ["area", "ctry", "n"]
    d["unit"] = d.area.map(area).str[2:]
    d["code"] = d.ctry.map(meta_map("11rv", 1))
    d = d[d.unit.str.fullmatch(r"\d{3}", na=False) & ~d.unit.isin(ALAND)]
    d["n"] = pd.to_numeric(d.n, errors="coerce").fillna(0)
    pop = d[d.code == "SSS"].set_index("unit").n
    lang = pd.read_csv(RAW / "statfin_11rm_2025.csv", encoding="utf-8-sig")
    lang.columns = ["area", "lang", "sex", "year", "n"]
    lang["unit"] = lang.area.map(area).str[2:]
    lang["n"] = pd.to_numeric(lang.n, errors="coerce").fillna(0)
    lp = lang.pivot_table(index="unit", columns="lang", values="n", aggfunc="sum")[list(LANG_LEAF)].fillna(0)
    ls = lp.div(lp.sum(axis=1).replace(0, np.nan), axis=0).fillna({"Finnish": 1.0}).fillna(0)
    fin = d[d.code == "246"].set_index("unit").n
    rows = [pd.DataFrame({"unit": fin.index, "source_code": f"FI|246|{l}", "n": (fin * ls.reindex(fin.index)[l]).to_numpy()})
            for l in LANG_LEAF]
    f = d[~d.code.isin(AGGREGATES | {"246"})]
    rows.append(pd.DataFrame({"unit": f.unit, "source_code": "FI|" + f.code, "n": f.n}))
    long = pd.concat(rows, ignore_index=True)
    long = long[long.n > 0]
    xw = crosswalk()
    m = long.merge(xw[["source_code", "group_id", "share", "basis", "confidence"]], on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk.csv lacks {m[m.group_id.isna()].source_code.unique()[:5]}")
    m["count"] = m.n * m.share
    m["fcat"] = m.source_code.map(fine_cat)
    counts = m.groupby(["unit", "group_id", "fcat"], as_index=False).agg(count=("count", "sum"), basis=("basis", "first"),
                                                                          confidence=("confidence", "first"))
    counts = counts.rename(columns={"unit": "unit_id"})
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    units = gpd.read_file(RAW / "LAU_RG_01M_2024_4326.gpkg", where="CNTR_CODE = 'FI'").to_crs(4326)
    units["unit_id"] = units.GISCO_ID.str[3:]
    units = units[~units.unit_id.isin(ALAND)].rename(columns={"LAU_NAME": "name"})
    # Pertunmaa (588) joined Mäntyharju (507) on 1 Jan 2025; GISCO LAU 2024 still has it
    units["unit_id"] = units.unit_id.replace(MERGED_2025)
    units = units.dissolve(by="unit_id", as_index=False, aggfunc="first")
    units["admin_level"] = 2
    units["source_pop"] = units.unit_id.map(pop).fillna(0)
    fine, geo = helsinki_fine()
    fine2, geo2 = capital_fine()
    fine = pd.concat([fine, fine2], ignore_index=True)
    geo = gpd.GeoDataFrame(pd.concat([geo, geo2], ignore_index=True), geometry="geometry", crs=4326)
    out = FS.disaggregate(counts, fine)
    FS.check_invariant(counts, out, ["group_id"])
    counts = out
    units = FS.replace_units(units[["unit_id", "name", "admin_level", "source_pop", "geometry"]], geo)
    meta = {"sources": ["Statistics Finland StatFin 11rv (2025)", "Statistics Finland StatFin 11rm (2025)", "GISCO LAU 2024",
                        "Helsinki Region Infoshare Aluesarjat vr_2025 (Helsinki osa-alueet by mother tongue)",
                        "Helsinki Region Infoshare Aluesarjat 004p 2025 (Espoo, Vantaa areas by mother tongue)",
                        "HSY seutukartta pienalueet / tilastoalueet 2021"],
            "unit_level": "kunta (mainland); Helsinki split into 147 osa-alueet, Espoo into 88 pienalueet, Vantaa into 61 tilastoalueet", "units": int(len(pop)),
            "unmatched_units": sorted(set(pop.index) - set(units.unit_id)), "population": float(pop.sum()),
            "foreign_background": float(pop.sum() - fin.sum())}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], meta=meta)


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
