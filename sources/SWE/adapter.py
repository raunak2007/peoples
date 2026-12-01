"""Sweden: SCB population register, 31 December 2025 (table year 2025), country of birth, Tier 3.

Two-level proxy (DECISIONS D-011):
- DeSO 2025 (6,160 demographic statistical areas, 700-2,700 people): born in Sweden, born in
  Europe outside Sweden, born in the rest of the world (incl. unknown) (SCB BE0101Y/FolkmDesoLandKon).
- Kommun (290): population by ~185 countries of birth (SCB BE0101E/FolkmRegFlandKCKM). Each DeSO's
  European-born are split by its kommun's European countries of birth, the rest-of-world-born by its
  kommun's other countries of birth. Values SCB suppresses ("..") count as zero; a kommun with no
  published country in a group uses the national split.
Born in Sweden -> nwe.swedish (residual, brief section 5); the second generation is invisible,
and Sámi and Sweden Finns born in Sweden are not counted (rule 8).
Each country of birth gets that country's ethnic mix (pipeline.origin.origin_mix).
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
RAW = ROOT / "data" / "raw" / "swe"
ISO3 = "SWE"
SOURCE_ID = "SWE"
YEAR = 2025
MAJORITY = "nwe.swedish"

EUROPE = {"AL", "AD", "AT", "BY", "BE", "BA", "BG", "HR", "CY", "CZ", "DK", "EE", "FO", "FI", "FR", "DE", "GI", "GR",
          "HU", "IS", "IE", "IT", "LV", "LI", "LT", "LU", "MT", "MD", "MC", "ME", "NL", "MK", "NO", "PL", "PT", "RO",
          "RU", "SM", "RS", "SK", "SI", "ES", "CH", "UA", "GB", "VA", "XK", "YU", "CS", "SU", "QT"}
SPECIAL = {"YU": ({"eeu.slavic_unspecified": 1.0}, "former Yugoslavia, not split (rule 8)"),
           "CS": ({"eeu.serb": 1.0}, "Serbia and Montenegro (former state)"),
           "SU": ({"eeu.unspecified": 1.0}, "former Soviet Union, not split (rule 8)"),
           "QT": ({"eeu.slavic_unspecified": 1.0}, "former Czechoslovakia, not split (rule 8)"),
           "XK": (None, "XKX"),
           "ÖOF": ({"unk.unspecified": 1.0}, "unknown country of birth (rule 7)"),
           "OVFOD": ({"unk.foreign_unspecified": 1.0}, "other countries (rule 7)")}
FALLBACK = {
    "CHN": {"eas.han.unspecified": 1.0}, "RUS": {"eeu.russian": 1.0}, "USA": {"edn.american": 1.0},
    "CAN": {"edn.canadian": 1.0},
    "BRA": {"mix.pardo_bra": 0.453, "edn.branco_bra": 0.435, "afd.afro_brazilian": 0.102},
    "PER": {"mix.mestizo_per": 0.602, "ind.quechua": 0.223, "edn.blanco_per": 0.059, "afd.afro_peruvian": 0.036, "ind.aymara": 0.024},
    "ECU": {"mix.mestizo_ecu": 0.775, "mix.montubio": 0.077, "ind.kichwa.unspecified": 0.077, "afd.afro_ecuadorian": 0.048, "edn.blanco_ecu": 0.022},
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


def code_mix(code: str) -> tuple[dict[str, float], str, str]:
    if code in SPECIAL:
        m, note = SPECIAL[code]
        if m is None:
            return mix_for(note)
        return m, note, "low"
    import pycountry
    return mix_for(pycountry.countries.get(alpha_2=code).alpha_3)


def birth_codes() -> dict[str, str]:
    f = json.loads((RAW / "scb_FolkmRegFlandKCKM_fodelseregion.json").read_text())
    return dict(zip(f["valueTexts"], f["values"]))


def write_crosswalk() -> None:
    rows = []

    def add(src, label, mix, basis, conf, note):
        items = sorted(mix.items(), key=lambda x: -x[1])
        shares = [round(s, 8) for _, s in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        rows.extend([src, label, g, s, basis, conf, note] for (g, _), s in zip(items, shares))

    add("SE|sv", "Born in Sweden", {MAJORITY: 1.0}, "residual", "medium", "brief section 5: majority residual")
    for label, code in birth_codes().items():
        if code in ("TOTfod", "SE"):
            continue
        m, note, conf = code_mix(code)
        add(f"SE|{code}", label, m, "birthplace", conf, note)
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def run():
    from pipeline.build import AdapterResult
    d = pd.read_csv(RAW / "scb_FolkmDesoLandKon_2025.csv", encoding="latin-1", dtype={"region": str})
    d = d.pivot_table(index="region", columns="region of birth", values="Number 2025", aggfunc="sum")
    d.columns = ["eu" if c.startswith("Europe") else "ov" if c.startswith("rest") else "sv" if c == "Sweden" else "tot" for c in d.columns]
    k = pd.read_csv(RAW / "scb_FolkmRegFlandKCKM_2025.csv", encoding="latin-1", na_values=[".."])
    k["kom"] = k.region.str[:4]
    k["code"] = k["region of birth"].map(birth_codes())
    if k.code.isna().any():
        raise ValueError(f"unknown birth countries {k[k.code.isna()]['region of birth'].unique()}")
    k = k[~k.code.isin(["TOTfod", "SE"])].fillna({"Number 2025": 0})
    k["grp"] = np.where(k.code.isin(EUROPE), "eu", "ov")
    piv = k.pivot_table(index="kom", columns="code", values="Number 2025", aggfunc="sum").fillna(0)
    nat = piv.sum()
    rows = [pd.DataFrame({"unit": d.index, "source_code": "SE|sv", "n": d.sv.to_numpy()})]
    for grp in ("eu", "ov"):
        codes = sorted(k[k.grp == grp].code.unique())
        sh = piv[codes]
        tot = sh.sum(axis=1)
        sh = sh.div(tot.replace(0, np.nan), axis=0)
        sh.loc[tot <= 0] = (nat[codes] / nat[codes].sum()).to_numpy()
        s = sh.reindex(d.index.str[:4]).to_numpy()
        n = d[grp].to_numpy()[:, None] * s
        for j, c in enumerate(codes):
            rows.append(pd.DataFrame({"unit": d.index, "source_code": f"SE|{c}", "n": n[:, j]}))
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
    units = pd.concat([gpd.read_file(f) for f in sorted(RAW.glob("deso_2025_p*.geojson"))], ignore_index=True)
    units = gpd.GeoDataFrame(units, geometry="geometry", crs=3006).to_crs(4326)
    units = units.rename(columns={"desokod": "unit_id"})
    units["name"] = units.unit_id
    units["admin_level"] = 5
    units["source_pop"] = units.unit_id.map(d.tot).fillna(0)
    units["rescale_group"] = units.kommunkod.astype(str)
    meta = {"sources": ["SCB FolkmDesoLandKon 2025 (DeSO)", "SCB FolkmRegFlandKCKM 2025 (kommun)", "SCB DeSO 2025 boundaries (WFS)"],
            "unit_level": "DeSO 2025", "mix_level": "kommun", "units": int(len(d)),
            "unmatched_units": sorted(set(d.index) - set(units.unit_id)), "population": float(d.tot.sum())}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], meta=meta)


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
