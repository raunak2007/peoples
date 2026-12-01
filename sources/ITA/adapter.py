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
"""
from __future__ import annotations

import csv
import gettext
import sys
import unicodedata
from pathlib import Path

import geopandas as gpd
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


def run():
    from pipeline.build import AdapterResult
    d = load()
    d = d[d.n > 0]
    d["source_code"] = "IT|" + d.code
    xw = crosswalk()
    m = d.merge(xw[["source_code", "group_id", "share", "basis", "confidence"]], on="source_code", how="left")
    missing = m[m.group_id.isna()].source_code.unique()
    if len(missing):
        raise ValueError(f"crosswalk.csv lacks {list(missing)}; run `python3 sources/ITA/adapter.py crosswalk`")
    m["count"] = m.n * m.share
    counts = m.groupby(["com", "group_id"], as_index=False).agg(count=("count", "sum"), basis=("basis", "first"),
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
    meta = {"sources": ["ISTAT RCS popolazione residente per cittadinanza 1.1.2025", "ISTAT confini comunali 1.1.2025 (generalizzati)"],
            "unit_level": "comune", "units": int(len(pop)), "unmatched_units": unmatched,
            "population": float(pop.sum()), "foreign_citizens": float(foreign)}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], meta=meta)


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
