"""Austria: Census 2021, place of birth in the Eurostat 1 km census grid, Tier 3.

The 2021 census grid (Eurostat, EU regulation 2018/1799; Austrian cells supplied by Statistik Austria) gives
per 1 km cell: total population, born in the reporting country, born in another EU member state,
born elsewhere. Born in the country -> the residual majority leaf (brief section 5). The two
foreign-born groups are split nationally by Eurostat migr_pop3ctb (population by country of birth,
1 January 2021) into countries, each mapped to its ethnic mix (pipeline.origin.origin_mix).
Cells under 50 people, or with no birthplace values, take the composition of their 10 km cell.
A municipal country-of-birth mix (Statistik Austria) is not used yet; the split is national.

Vienna (city detail audit, approach C): the city's Registerzählung 2021 counts every Zählbezirk
(250 sub-districts, ~8,000 people) by country of birth in six groups: Austria; EU-14/EFTA; EU since
2004; former Yugoslavia outside the EU; Turkey; other. In the 1 km cells whose centre lies in
Vienna, born-in-another-EU is split into old EU (joined by 1995) and new EU (since 2004), and
born-outside-the-EU into ex-Yugoslavia (BA, RS, ME, MK, XK), Turkey and other, by the overlapping
Zählbezirke's counts (area-weighted). Cells elsewhere use the rest of Austria's split (national
migr_pop3ctb counts minus Vienna's). Each of the five buckets then gets the national country mix of
its own countries (crosswalk codes AT|EU_OLD, AT|EU_NEW, AT|OTH_YU, AT|OTH_TR, AT|OTH_REST), so
Turks and ex-Yugoslavs follow their own Vienna geography instead of the non-EU-born average.

Rest of Austria (city detail, Dec 2026; pipeline.nuts3mix): outside Vienna, each of the 34 other
NUTS 3 regions splits its born-in-another-EU and born-outside-the-EU cells into countries by its own
census 2021 country-of-birth table (Eurostat cens_21cob_r3; IPF to the regions' grid totals and to
the national table minus Vienna), so Germans concentrate in Tyrol, Salzburg and Vorarlberg, Turks in
Vorarlberg and Upper Austria, Hungarians and Slovaks in Burgenland. Each country takes its ethnic
mix from the crosswalk.csv blocks 'AT|C|<ISO3>'. Vienna keeps the Zählbezirk bucket split; each
bucket is now split into countries by Vienna's own census table (AT130) instead of the national one.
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
ISO3 = "AUT"
CC = "AT"
RAW = ROOT / "data" / "raw" / ISO3.lower()
SOURCE_ID = ISO3
YEAR = 2021
MAJORITY = "nwe.austrian"
MIX_FILE = f"eurostat_migr_pop3ctb_{CC}_2021.json"
MIX_DIM = "c_birth"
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


BUCKETS = {"EU_OLD": True, "EU_NEW": True, "OTH_YU": False, "OTH_TR": False, "OTH_REST": False}
EX_YU = {"BA", "RS", "ME", "MK", "XK", "RS_ME"}
OLD_EU = {"BE", "DK", "DE", "IE", "EL", "ES", "FR", "IT", "LU", "NL", "PT", "FI", "SE"}
VIENNA_COLS = {"EU_OLD": "DEM_GEBSTAAT_2", "EU_NEW": "DEM_GEBSTAAT_3", "OTH_YU": "DEM_GEBSTAAT_4",
               "OTH_TR": "DEM_GEBSTAAT_5", "OTH_REST": "DEM_GEBSTAAT_6"}


def bucket_of(k: str) -> str | None:
    """Eurostat c_birth code -> Vienna-compatible bucket (None for aggregates and Austria)."""
    if (len(k) != 2 and k != "RS_ME") or k == CC:
        return None
    if k in EU:
        return "EU_OLD" if k in OLD_EU else "EU_NEW"
    if k in EX_YU:
        return "OTH_YU"
    return "OTH_TR" if k == "TR" else "OTH_REST"


def bucket_mix(bucket: str) -> tuple[dict[str, float], str]:
    import pycountry
    w = {}
    for k, v in national_counts().items():
        if v <= 0 or bucket_of(k) != bucket:
            continue
        iso = ISO2_FIX.get(k) or (pycountry.countries.get(alpha_2=k).alpha_3 if pycountry.countries.get(alpha_2=k) else None)
        if iso:
            w[iso] = w.get(iso, 0) + v
    tot = sum(w.values())
    out: dict[str, float] = {}
    for iso, v in w.items():
        for g, sh in mix_for(iso).items():
            out[g] = out.get(g, 0) + v / tot * sh
    out = {g: v for g, v in out.items() if v >= REST_MIN}
    t2 = sum(out.values())
    top = sorted(w.items(), key=lambda x: -x[1])[:6]
    return {g: v / t2 for g, v in out.items()}, f"Eurostat {MIX_FILE[:-5]} national split of {bucket}: " + ", ".join(f"{k} {v/tot:.2f}" for k, v in top)


def vienna_shares(g: pd.DataFrame) -> tuple[pd.Series, pd.DataFrame, dict]:
    """Per 1 km cell in Vienna: bucket counts from the overlapping Zählbezirke (area-weighted); and the
    rest of Austria's bucket counts (national minus Vienna)."""
    z = pd.read_csv(RAW / "city" / "wien_registerzaehlung2021_zbz.csv", sep=";", encoding="latin-1", skiprows=1)
    z["ZBEZ"] = z.SUB_DISTRICT_CODE.astype(str).str[1:5]
    poly = gpd.read_file(RAW / "city" / "wien_zaehlbezirke_4326.geojson").to_crs(3035)
    poly = poly.merge(z[["ZBEZ", *VIENNA_COLS.values()]], on="ZBEZ", how="inner")
    poly["zarea"] = poly.area
    cells = gpd.GeoDataFrame({"cell": g.cell.to_numpy()},
                             geometry=shapely.box(g.x.to_numpy(), g.y.to_numpy(), g.x.to_numpy() + 1000, g.y.to_numpy() + 1000), crs=3035)
    city = poly.union_all()
    inside = cells[cells.geometry.centroid.within(city)]
    ov = gpd.overlay(inside, poly[["ZBEZ", "zarea", *VIENNA_COLS.values(), "geometry"]], how="intersection")
    f = ov.area / ov.zarea
    est = pd.DataFrame({b: ov[c] * f for b, c in VIENNA_COLS.items()}).assign(cell=ov.cell).groupby("cell").sum()
    nat = {b: 0.0 for b in BUCKETS}
    for k, v in national_counts().items():
        b = bucket_of(k)
        if b and v > 0:
            nat[b] += v
    vie = {b: float(z[c].sum()) for b, c in VIENNA_COLS.items()}
    rest = {b: max(nat[b] - vie[b], 0.0) for b in BUCKETS}
    info = {"vienna_cells": int(len(est)), "vienna_born_abroad_by_bucket": {b: round(v) for b, v in vie.items()},
            "national_by_bucket": {b: round(v) for b, v in nat.items()}}
    return pd.Series(rest), est, info


def split_buckets(long: pd.DataFrame, g: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """AT|EU_OTH and AT|OTH rows -> the five buckets (Vienna: local shares; elsewhere: rest of Austria)."""
    rest, est, info = vienna_shares(g)
    parts = [long[long.source_code == f"{CC}|NAT"]]
    for src, bs in ((f"{CC}|EU_OTH", ["EU_OLD", "EU_NEW"]), (f"{CC}|OTH", ["OTH_YU", "OTH_TR", "OTH_REST"])):
        x = long[long.source_code == src]
        loc = est.reindex(x.cell)[bs].to_numpy()
        tot = loc.sum(axis=1, keepdims=True)
        rs = rest[bs].to_numpy() / rest[bs].sum()
        sh = np.where(tot > 0, np.divide(loc, tot, out=np.zeros_like(loc), where=tot > 0), rs)
        for i, b in enumerate(bs):
            parts.append(x.assign(source_code=f"{CC}|{b}", n=x.n.to_numpy() * sh[:, i]))
    out = pd.concat(parts, ignore_index=True)
    return out[out.n > 0], info


def write_crosswalk() -> None:
    sys.path.insert(0, str(ROOT))
    from pipeline.nuts3mix import origin_blocks, table, iso3_of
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
    labels = {"EU_OLD": "Born in an EU member state that joined by 1995", "EU_NEW": "Born in an EU member state that joined in 2004 or later",
              "OTH_YU": "Born in former Yugoslavia outside the EU", "OTH_TR": "Born in Turkey", "OTH_REST": "Born elsewhere outside the EU"}
    for b in BUCKETS:
        m, note = bucket_mix(b)
        add(f"{CC}|{b}", labels[b], m, "birthplace", "low", note)
    rows += origin_blocks(CC, {iso3_of(c) for c in table(CC, "cob").columns}, mix_for)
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
    long, vinfo = split_buckets(long, g)
    # outside Vienna: NUTS 3 country-of-birth split instead of the rest-of-Austria buckets
    from pipeline import nuts3mix as N
    g["region"] = N.cell_regions(CC, g.x.to_numpy(), g.y.to_numpy())
    vienna_cells = set(vienna_shares(g)[1].index)
    out_v = ~g.cell.isin(vienna_cells).to_numpy()
    long = long[long.cell.isin(vienna_cells) | (long.source_code == f"{CC}|NAT")]
    rt = pd.DataFrame(n[out_v, 1:], columns=["EU_OTH", "OTH"]).groupby(g.region.to_numpy()[out_v]).sum()
    t3 = N.table(CC, "cob")
    t3 = t3[t3.index != "AT130"]
    nat_rest = t3.sum()
    nat_rest.index = [N.iso3_of(k) for k in nat_rest.index]
    shares = N.split(CC, rt, kind="cob", national=nat_rest.groupby(level=0).sum())
    xwall = crosswalk()
    mixes = N.leaf_mixes(shares, N.block_mix(xwall, CC))
    anchor = g.sort_values("T").groupby("k10").cell.last()
    gv = g[out_v]
    fb = pd.concat([pd.DataFrame({"cell": gv.cell.to_numpy(), "k10": gv.k10.to_numpy(), "region": gv.region.to_numpy(),
                                  "cls": c, "n": n[out_v, i + 1]}) for i, c in enumerate(["EU_OTH", "OTH"])], ignore_index=True)
    rest = N.expand_cells(fb[fb.n > 0], mixes, TINY, anchor).assign(basis="birthplace", confidence="low")
    # Vienna: each bucket split into countries by Vienna's own census table (NUTS 3 AT130), so that
    # national totals add up (64% of the Poland-born, 47% of the Serbia-born live in Vienna)
    tv = N.table(CC, "cob").loc[["AT130"]]
    vsh = {}
    for b in BUCKETS:
        cols = [c for c in tv.columns if bucket_of(c) == b]
        x = tv[cols].copy()
        x.columns = [N.iso3_of(c) for c in cols]
        vsh[b] = x.T.groupby(level=0).sum().T
    vmix = N.leaf_mixes(vsh, N.block_mix(xwall, CC))
    lv = long[long.source_code != f"{CC}|NAT"].assign(cls=lambda d: d.source_code.str.split("|").str[1], region="AT130")
    vien = N.expand_cells(lv[["cell", "k10", "region", "cls", "n"]], vmix, TINY, anchor).assign(basis="birthplace", confidence="low")
    natv = long[long.source_code == f"{CC}|NAT"].assign(group_id=MAJORITY, basis="residual", confidence="medium").rename(columns={"n": "count"})
    agg = dict(count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
    counts = pd.concat([natv[["cell", "group_id", "count", "basis", "confidence"]], vien, rest], ignore_index=True)
    counts = counts.groupby(["cell", "group_id"], as_index=False).agg(**agg).rename(columns={"cell": "unit_id"})
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    geom = shapely.box(g.x.to_numpy(), g.y.to_numpy(), g.x.to_numpy() + 1000, g.y.to_numpy() + 1000)
    units = gpd.GeoDataFrame({"unit_id": g.cell.to_numpy(), "name": g.cell.to_numpy(), "admin_level": 9,
                              "source_pop": g["T"].to_numpy(), "rescale_group": g.k10.to_numpy()}, geometry=geom, crs=3035).to_crs(4326)
    meta = {"sources": ["Eurostat Census 2021 1 km grid V3 (country file)", f"Eurostat {MIX_FILE[:-5]}",
                        "Stadt Wien Registerzählung 2021 by Zählbezirk (country of birth, 6 groups)",
                        "Eurostat cens_21cob_r3 (country of birth by NUTS 3, census 2021)"],
            "unit_level": "1 km census grid cell",
            "mix_level": "Vienna: national country mix within 5 birth buckets, bucket shares by Zählbezirk; elsewhere: NUTS 3 country of birth",
            "vienna": vinfo,
            "units": int(len(g)), "population": float(g["T"].sum()),
            "born_abroad_share": float((n[:, 1:].sum()) / n.sum()), "cells_using_10km_mix": int(use10.sum())}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units, meta=meta)


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
