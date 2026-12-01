"""Norway: SSB immigrants and Norwegian-born to immigrant parents by country background,
by municipality, 1 January 2024 (table 09817), Tier 3.

Country background (landbakgrunn) is the person's own country of birth for immigrants and the
parents' country of birth for Norwegian-born children of two immigrant parents, so the second
generation is counted (brief section 5). Everyone else in the municipality (population from SSB
table 07459) is the residual nwe.norwegian; Sámi and Kven/Norwegian Finns are not counted by any
register source (rule 8). SSB replaces 1s and 2s with 0 or 3 at municipality level, so country
counts are scaled to the municipality's published total of immigrants and their children.
Each background country gets its ethnic mix from this project's build (pipeline.origin.origin_mix).
Units: GISCO LAU 2024 (Norway's 357 municipalities after the 2024 reform; codes match 2024).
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
RAW = ROOT / "data" / "raw" / "nor"
ISO3 = "NOR"
SOURCE_ID = "NOR"
YEAR = 2024
MAJORITY = "nwe.norwegian"
LABEL_ISO = {"Bosnia-Herzegovina": "BIH", "Kosovo": "XKX", "Russia": "RUS", "Serbia and Montenegro": "SRB",
             "Vatican City State": "VAT", "Cape Verde": "CPV", "Congo-Brazzaville": "COG", "Côte d'Ivore": "CIV",
             "Saint Helena": "SHN", "Brunei": "BRN", "Palestine": "PSE", "Franske Antiller": "GLP",
             "Netherlands Antilles": "CUW", "Saint Martin": "MAF", "Sint Maarten": "SXM",
             "United States Virgin Islands": "VIR", "Falkland Islands": "FLK", "Wallis and Futuna Islands": "WLF"}
SPECIAL = {"980": ({"unk.foreign_unspecified": 1.0}, "stateless (rule 7)"),
           "990": ({"unk.unspecified": 1.0}, "unknown (rule 7)")}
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


def countries() -> dict[str, tuple[str, str | None]]:
    """SSB landbakgrunn code -> (label, ISO3 or None for SPECIAL)."""
    import pycountry
    names = {}
    for x in pycountry.countries:
        for n in {x.name, getattr(x, "common_name", x.name), getattr(x, "official_name", x.name)}:
            names[n.lower()] = x.alpha_3
    c = json.loads((RAW / "ssb09817_metadata.json").read_text())["dimension"]["Landbakgrunn"]["category"]
    out = {}
    for k in c["index"]:
        if not k.isdigit() or k == "999":
            continue
        lab = c["label"][k]
        out[k] = (lab, None if k in SPECIAL else LABEL_ISO.get(lab) or names[lab.lower()])
    return out


def write_crosswalk() -> None:
    rows = []

    def add(src, label, mix, basis, conf, note):
        items = sorted(mix.items(), key=lambda x: -x[1])
        shares = [round(s, 8) for _, s in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        rows.extend([src, label, g, s, basis, conf, note] for (g, _), s in zip(items, shares))

    add("NO|rest", "Rest of the population (not immigrants or Norwegian-born to two immigrant parents)", {MAJORITY: 1.0},
        "residual", "medium", "brief section 5: majority residual")
    for k, (lab, iso) in countries().items():
        if iso is None:
            m, note = SPECIAL[k]; conf = "low"
        else:
            m, note, conf = mix_for(iso)
        add(f"NO|{k}", lab, m, "birthplace", conf, note + "; own or parents' country of birth")
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def run():
    from pipeline.build import AdapterResult
    d = pd.read_csv(RAW / "ssb09817_2024.csv", dtype={"Region": str, "Landbakgrunn": str})
    d = d[d.Region.str.fullmatch(r"\d{4}")]
    d["v"] = pd.to_numeric(d["Personer1 2024"], errors="coerce").fillna(0)
    p = pd.read_csv(RAW / "ssb07459_2024.csv", dtype={"Region": str})
    pop = p.groupby("Region")["Personer1 2024"].sum()
    piv = d.pivot_table(index="Region", columns="Landbakgrunn", values="v", aggfunc="sum").fillna(0)
    piv = piv[piv.index.map(pop).fillna(0) > 0]
    codes = list(countries())
    tot = piv["999"]
    cs = piv[codes]
    f = (tot / cs.sum(axis=1).replace(0, np.nan)).fillna(0)
    cs = cs.mul(f, axis=0)
    long = cs.stack().rename("n").reset_index().rename(columns={"Region": "unit", "Landbakgrunn": "code"})
    long["source_code"] = "NO|" + long.code
    res = pd.DataFrame({"unit": piv.index, "source_code": "NO|rest", "n": (piv.index.map(pop) - tot).clip(lower=0)})
    long = pd.concat([long[["unit", "source_code", "n"]], res], ignore_index=True)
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
    units = gpd.read_file(RAW / "LAU_RG_01M_2024_4326.gpkg", where="CNTR_CODE = 'NO'").to_crs(4326)
    units["unit_id"] = units.GISCO_ID.str[3:]
    units = units.rename(columns={"LAU_NAME": "name"})
    units["admin_level"] = 2
    units["source_pop"] = units.unit_id.map(pop).fillna(0)
    meta = {"sources": ["SSB 09817 (2024)", "SSB 07459 (2024)", "GISCO LAU 2024"], "unit_level": "kommune",
            "units": int(len(piv)), "unmatched_units": sorted(set(piv.index) - set(units.unit_id)),
            "population": float(pop.loc[piv.index].sum()), "immigrants_and_children": float(tot.sum())}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units[["unit_id", "name", "admin_level", "source_pop", "geometry"]], meta=meta)


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
