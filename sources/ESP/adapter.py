"""Spain: INE Estadística del Padrón Continuo, 1 January 2022, population by municipality and
nationality (principales nacionalidades), Tier 3.

Per municipality (8,131): Spanish nationals -> seu.spanish (residual, brief section 5; Basques,
Catalans, Galicians and Gitanos are not counted by any source, so rule 8 keeps them in the
residual). 30 named nationalities -> their country's ethnic mix (pipeline.origin.origin_mix).
The remainder of each continent (Europe, Africa, America, Asia minus the named countries) is split
by Eurostat migr_pop1ctz (ES, 1 Jan 2022, national detail); "Oceanía y apátridas" ->
unk.foreign_unspecified. Nationality (not birthplace) is used: the birthplace table counts some
800,000 Spaniards born in Latin America, France, etc.; naturalised Spaniards stay in the residual.
The padrón municipal tables with nationality detail stop at 2022 (the ECP replaced them).
Units: GISCO LAU 2022 (municipal boundaries of the same year), rescaled to the grid per province.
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
RAW = ROOT / "data" / "raw" / "esp"
ISO3 = "ESP"
SOURCE_ID = "ESP"
YEAR = 2022
MAJORITY = "seu.spanish"

NAMED = {"Alemania": "DEU", "Bulgaria": "BGR", "Francia": "FRA", "Italia": "ITA", "Polonia": "POL", "Portugal": "PRT",
         "Reino Unido": "GBR", "Rumanía": "ROU", "Rusia": "RUS", "Ucrania": "UKR", "Argelia": "DZA", "Marruecos": "MAR",
         "Nigeria": "NGA", "Senegal": "SEN", "Argentina": "ARG", "Bolivia": "BOL", "Brasil": "BRA", "Colombia": "COL",
         "Cuba": "CUB", "Chile": "CHL", "Ecuador": "ECU", "Paraguay": "PRY", "Perú": "PER",
         "República Dominicana": "DOM", "Uruguay": "URY", "Venezuela": "VEN", "China": "CHN", "Pakistán": "PAK"}
CONTINENT = {"Europa (sin España)": ["Alemania", "Bulgaria", "Francia", "Italia", "Polonia", "Portugal", "Reino Unido",
                                     "Rumanía", "Rusia", "Ucrania"],
             "De Africa": ["Argelia", "Marruecos", "Nigeria", "Senegal"],
             "De América": ["Argentina", "Bolivia", "Brasil", "Colombia", "Cuba", "Chile", "Ecuador", "Paraguay", "Perú",
                            "República Dominicana", "Uruguay", "Venezuela"],
             "De Asia": ["China", "Pakistán"]}
# Eurostat citizen code blocks (the API lists countries by continent): first and last code of each.
EUROSTAT_BLOCK = {"Europa (sin España)": ("BE", "RS_ME"), "De Africa": ("AO", "TG"), "De América": ("BM", "VE"),
                  "De Asia": ("KZ", "YE")}
ISO2_FIX = {"EL": "GRC", "UK": "GBR", "XK": "XKX", "RS_ME": "SRB", "AN": "CUW"}
FALLBACK = {
    "CHN": {"eas.han.unspecified": 1.0}, "RUS": {"eeu.russian": 1.0}, "USA": {"edn.american": 1.0},
    "CAN": {"edn.canadian": 1.0},
    "BRA": {"mix.pardo_bra": 0.453, "edn.branco_bra": 0.435, "afd.afro_brazilian": 0.102},
    "PER": {"mix.mestizo_per": 0.602, "ind.quechua": 0.223, "edn.blanco_per": 0.059, "afd.afro_peruvian": 0.036, "ind.aymara": 0.024},
    "ECU": {"mix.mestizo_ecu": 0.775, "mix.montubio": 0.077, "ind.kichwa.unspecified": 0.077, "afd.afro_ecuadorian": 0.048, "edn.blanco_ecu": 0.022},
    "GTM": {"mix.ladino_gtm": 0.56, "ind.central_american_indigenous_unspecified": 0.437},
}
REST_MIN = 0.001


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


def rest_mix(cont: str) -> tuple[dict[str, float], str]:
    import pycountry
    d = json.loads((RAW / "eurostat_migr_pop1ctz_ES_2022.json").read_text())
    idx = d["dimension"]["citizen"]["category"]["index"]
    order = sorted(idx, key=idx.get)
    a, b = EUROSTAT_BLOCK[cont]
    block = order[order.index(a): order.index(b) + 1]
    named_iso = {NAMED[n] for n in CONTINENT[cont]} | {"ESP"}
    w = {}
    for k in block:
        if len(k) != 2 and k != "RS_ME":
            continue
        iso = ISO2_FIX.get(k) or (pycountry.countries.get(alpha_2=k).alpha_3 if pycountry.countries.get(alpha_2=k) else None)
        v = float(d["value"].get(str(idx[k]), 0) or 0)
        if iso and iso not in named_iso and v > 0:
            w[iso] = w.get(iso, 0) + v
    tot = sum(w.values())
    out: dict[str, float] = {}
    for iso, v in w.items():
        m, _, _ = mix_for(iso)
        for g, s in m.items():
            out[g] = out.get(g, 0) + v / tot * s
    out = {g: v for g, v in out.items() if v >= REST_MIN}
    t2 = sum(out.values())
    top = sorted(w.items(), key=lambda x: -x[1])[:6]
    return {g: v / t2 for g, v in out.items()}, "Eurostat migr_pop1ctz ES 2022 split: " + ", ".join(f"{k} {v/tot:.2f}" for k, v in top)


def write_crosswalk() -> None:
    rows = []

    def add(src, label, mix, basis, conf, note):
        items = sorted(mix.items(), key=lambda x: -x[1])
        shares = [round(s, 8) for _, s in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        rows.extend([src, label, g, s, basis, conf, note] for (g, _), s in zip(items, shares))

    add("ES|Española", "Española", {MAJORITY: 1.0}, "residual", "medium", "brief section 5: majority residual")
    for name, iso in NAMED.items():
        m, note, conf = mix_for(iso)
        add(f"ES|{name}", name, m, "citizenship", conf, note)
    for cont in CONTINENT:
        m, note = rest_mix(cont)
        add(f"ES|{cont}|rest", f"{cont}: other nationalities", m, "citizenship", "low", note)
    add("ES|Oceanía y Apátridas", "Oceanía y apátridas", {"unk.foreign_unspecified": 1.0}, "citizenship", "low", "rule 7")
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def padron() -> pd.DataFrame:
    """Municipality x nationality counts from the 52 INE province tables (cached)."""
    cache = ROOT / "data" / "interim" / "ESP" / "padron_nacionalidad_2022.parquet"
    if cache.exists():
        return pd.read_parquet(cache)
    rows = []
    for f in sorted((RAW / "ine").glob("t*.json")):
        for s in json.loads(f.read_text()):
            md = {m["T3_Variable"]: (m["Nombre"], m["Codigo"]) for m in s["MetaData"]}
            if md.get("Sexo", ("",))[0] != "Total" or "Municipios" not in md or not s["Data"]:
                continue
            v = s["Data"][0]
            if v["Anyo"] != YEAR or v["Valor"] is None:
                continue
            rows.append((md["Municipios"][1], md["Municipios"][0], md["Nacionalidad"][0], float(v["Valor"])))
    d = pd.DataFrame(rows, columns=["mun", "name", "nat", "n"])
    cache.parent.mkdir(parents=True, exist_ok=True)
    d.to_parquet(cache, index=False)
    return d


def run():
    from pipeline.build import AdapterResult
    d = padron()
    p = d.pivot_table(index="mun", columns="nat", values="n", aggfunc="sum").fillna(0)
    rows = [pd.DataFrame({"unit": p.index, "source_code": "ES|Española", "n": p["Española"].to_numpy()})]
    for cont, names in CONTINENT.items():
        rest = (p[cont] - p[names].sum(axis=1)).clip(lower=0)
        rows.append(pd.DataFrame({"unit": p.index, "source_code": f"ES|{cont}|rest", "n": rest.to_numpy()}))
        for nme in names:
            rows.append(pd.DataFrame({"unit": p.index, "source_code": f"ES|{nme}", "n": p[nme].to_numpy()}))
    rows.append(pd.DataFrame({"unit": p.index, "source_code": "ES|Oceanía y Apátridas", "n": p["Oceanía y Apátridas"].to_numpy()}))
    long = pd.concat(rows, ignore_index=True)
    long = long[long.n > 0]
    xw = crosswalk()
    m = long.merge(xw[["source_code", "group_id", "share", "basis", "confidence"]], on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk.csv lacks {m[m.group_id.isna()].source_code.unique()[:5]}")
    m["count"] = m.n * m.share
    counts = m.groupby(["unit", "group_id"], as_index=False).agg(count=("count", "sum"), basis=("basis", "first"),
                                                                  confidence=("confidence", "first"))
    counts = counts.rename(columns={"unit": "unit_id"})
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    lau = gpd.read_file(RAW / "LAU_RG_01M_2022_4326.gpkg", where="CNTR_CODE = 'ES'")
    units = lau.rename(columns={"LAU_ID": "unit_id", "LAU_NAME": "name"}).to_crs(4326)
    units["admin_level"] = 4
    units["source_pop"] = units.unit_id.map(p["Total"]).fillna(0)
    units["rescale_group"] = units.unit_id.str[:2]
    gap = p["Total"] - p[["Española", "Extranjera"]].sum(axis=1)
    meta = {"sources": ["INE Padrón continuo 2022: población por municipios y nacionalidad (52 tablas provinciales)",
                        "Eurostat migr_pop1ctz ES 2022", "GISCO LAU 2022"],
            "unit_level": "municipio", "mix_level": "municipio (named nationalities); national (remainders)",
            "units": int(len(p)), "unmatched_units": sorted(set(p.index) - set(units.unit_id)),
            "population": float(p["Total"].sum()), "foreign": float(p["Extranjera"].sum()),
            "max_abs_total_gap": float(gap.abs().max())}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], meta=meta)


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
