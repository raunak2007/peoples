"""Portugal: Census 2021, place of birth in the Eurostat 1 km census grid, Tier 3.

The 2021 census grid (Eurostat, EU regulation 2018/1799; Portuguese cells supplied by INE) gives
per 1 km cell: total population, born in the reporting country, born in another EU member state,
born elsewhere. Born in the country -> the residual majority leaf (brief section 5). The two
foreign-born groups are split nationally by Eurostat migr_pop3ctb (population by country of birth,
1 January 2021) into countries, each mapped to its ethnic mix (pipeline.origin.origin_mix).
Cells under 50 people, or with no birthplace values, take the composition of their 10 km cell.
Portugal reports no country-of-birth detail to Eurostat, so the split uses foreign CITIZENS by country
(migr_pop1ctz, 1 Jan 2021) as the best available proxy for the foreign-born mix. Portuguese nationals
born in Angola, Mozambique, France, Venezuela etc. (retornados, emigrants' children) are inside the
foreign-born counts and receive the foreign mix: a known overstatement (NOTES.md).
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ISO3 = "PRT"
CC = "PT"
RAW = ROOT / "data" / "raw" / ISO3.lower()
SOURCE_ID = ISO3
YEAR = 2021
MAJORITY = "seu.portuguese"
MIX_FILE = f"eurostat_migr_pop1ctz_{CC}_2021.json"
MIX_DIM = "citizen"
MIX_BASIS = "birthplace"
SMALL = 50
REST_MIN = 0.0005
TINY = 0.1
EU = {"BE", "BG", "CZ", "DK", "DE", "EE", "IE", "EL", "ES", "FR", "HR", "IT", "CY", "LV", "LT", "LU", "HU", "MT", "NL",
      "AT", "PL", "PT", "RO", "SI", "SK", "FI", "SE"}
ISO2_FIX = {"EL": "GRC", "UK": "GBR", "XK": "XKX", "RS_ME": "SRB", "AN": "CUW"}
FALLBACK = {
    "CHN": {"eas.han.unspecified": 1.0}, "RUS": {"eeu.russian": 1.0}, "USA": {"edn.american": 1.0},
    "CAN": {"edn.canadian": 1.0},
    "BRA": {"mix.pardo_bra": 0.453, "edn.branco_bra": 0.435, "afd.afro_brazilian": 0.102},
    "PER": {"mix.mestizo_per": 0.602, "ind.quechua": 0.223, "edn.blanco_per": 0.059, "afd.afro_peruvian": 0.036, "ind.aymara": 0.024},
    "ECU": {"mix.mestizo_ecu": 0.775, "mix.montubio": 0.077, "ind.kichwa.unspecified": 0.077, "afd.afro_ecuadorian": 0.048, "edn.blanco_ecu": 0.022},
    "GTM": {"mix.ladino_gtm": 0.56, "ind.central_american_indigenous_unspecified": 0.437},
}


def mix_for(iso3: str) -> dict[str, float]:
    sys.path.insert(0, str(ROOT))
    from pipeline.origin import origin_mix
    m = origin_mix(iso3, destination=ISO3)
    if m:
        return m
    if iso3 in FALLBACK:
        fb = FALLBACK[iso3]
        return {g: v / sum(fb.values()) for g, v in fb.items()}
    return {"unk.foreign_unspecified": 1.0}


def national_counts() -> dict[str, float]:
    d = json.loads((RAW / MIX_FILE).read_text())
    idx = d["dimension"][MIX_DIM]["category"]["index"]
    return {k: float(d["value"].get(str(i), 0) or 0) for k, i in idx.items()}


def group_mix(eu: bool) -> tuple[dict[str, float], str]:
    import pycountry
    n = national_counts()
    w = {}
    for k, v in n.items():
        if (len(k) != 2 and k != "RS_ME") or k == CC or v <= 0 or (k in EU) != eu:
            continue
        iso = ISO2_FIX.get(k) or (pycountry.countries.get(alpha_2=k).alpha_3 if pycountry.countries.get(alpha_2=k) else None)
        if iso:
            w[iso] = w.get(iso, 0) + v
    tot = sum(w.values())
    out: dict[str, float] = {}
    for iso, v in w.items():
        for g, s in mix_for(iso).items():
            out[g] = out.get(g, 0) + v / tot * s
    out = {g: v for g, v in out.items() if v >= REST_MIN}
    t2 = sum(out.values())
    top = sorted(w.items(), key=lambda x: -x[1])[:8]
    return {g: v / t2 for g, v in out.items()}, f"Eurostat {MIX_FILE[:-5]} national split: " + ", ".join(f"{k} {v/tot:.2f}" for k, v in top)


def write_crosswalk() -> None:
    rows = []

    def add(src, label, mix, basis, conf, note):
        items = sorted(mix.items(), key=lambda x: -x[1])
        shares = [round(s, 8) for _, s in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        rows.extend([src, label, g, s, basis, conf, note] for (g, _), s in zip(items, shares))

    add(f"{CC}|NAT", "Born in the reporting country", {MAJORITY: 1.0}, "residual", "medium", "brief section 5: majority residual")
    m, note = group_mix(True)
    add(f"{CC}|EU_OTH", "Born in another EU member state", m, "birthplace", "low", note)
    m, note = group_mix(False)
    add(f"{CC}|OTH", "Born outside the EU", m, "birthplace", "low", note)
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def run():
    from pipeline.build import AdapterResult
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
    long = pd.DataFrame(n, columns=[f"{CC}|{c}" for c in cats]).assign(cell=g.cell.to_numpy(), k10=g.k10.to_numpy()).melt(
        id_vars=["cell", "k10"], var_name="source_code", value_name="n")
    long = long[long.n > 0]
    xw = crosswalk()[["source_code", "group_id", "share", "basis", "confidence"]]
    m = long.merge(xw, on="source_code")
    m["count"] = m.n * m.share
    agg = dict(count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
    # Rows under TINY people are pooled per 10 km cell and group and given to its most populous 1 km cell.
    tiny = m["count"] < TINY
    anchor = g.sort_values("T").groupby("k10").cell.last()
    sm = m[tiny].groupby(["k10", "group_id"], as_index=False).agg(**agg)
    sm["cell"] = sm.k10.map(anchor)
    counts = pd.concat([m[~tiny][["cell", "group_id", "count", "basis", "confidence"]], sm.drop(columns="k10")], ignore_index=True)
    counts = counts.groupby(["cell", "group_id"], as_index=False).agg(**agg).rename(columns={"cell": "unit_id"})
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    geom = shapely.box(g.x.to_numpy(), g.y.to_numpy(), g.x.to_numpy() + 1000, g.y.to_numpy() + 1000)
    units = gpd.GeoDataFrame({"unit_id": g.cell.to_numpy(), "name": g.cell.to_numpy(), "admin_level": 9,
                              "source_pop": g["T"].to_numpy(), "rescale_group": g.k10.to_numpy()}, geometry=geom, crs=3035).to_crs(4326)
    meta = {"sources": ["Eurostat Census 2021 1 km grid V3 (country file)", f"Eurostat {MIX_FILE[:-5]}"],
            "unit_level": "1 km census grid cell", "mix_level": "national (country of birth within EU / non-EU)",
            "units": int(len(g)), "population": float(g["T"].sum()),
            "born_abroad_share": float((n[:, 1:].sum()) / n.sum()), "cells_using_10km_mix": int(use10.sum())}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units, meta=meta)


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
