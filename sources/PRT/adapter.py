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

Regional mix (city detail, Dec 2026; pipeline.nuts3mix): each NUTS 3 region's born-in-another-EU and
born-outside-the-EU are split into countries by that region's own foreign citizens (Eurostat census
2021 cens_21ctz_r3; IPF to the national migr_pop1ctz counts and the region's grid totals), so
Lisbon gets its Brazilians, Cape Verdeans and South Asians and the Algarve its British and Germans.
Each country then takes its ethnic mix from crosswalk.csv blocks 'PT|C|<ISO3>'. Citizenship (not
birth country, also available per NUTS 3) is kept as the proxy, as before: birth country would
turn ~157,000 Angola-born and ~65,000 Mozambique-born retornados into Angolans and Mozambicans.
"""
from __future__ import annotations

import csv
import json
import sys
from functools import lru_cache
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
NUTS_KIND = "ctz"          # regional split by foreign citizens (see the module docstring)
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


def national_iso3() -> pd.Series:
    sys.path.insert(0, str(ROOT))
    from pipeline.nuts3mix import iso3_of
    n = pd.Series(national_counts())
    n = n[[iso3_of(k) is not None and k != CC for k in n.index]]
    n.index = [iso3_of(k) for k in n.index]
    return n.groupby(level=0).sum()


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
    isos = set(national_iso3().index) | {iso3_of(c) for c in table(CC, NUTS_KIND).columns}
    rows += origin_blocks(CC, isos, mix_for)
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def run_grid():
    """Previous method (1 km grid, born in PT / EU / elsewhere, NUTS 3 citizenship mix); kept for comparison."""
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
    from pipeline import nuts3mix as N
    g["region"] = N.cell_regions(CC, g.x.to_numpy(), g.y.to_numpy())
    rt = pd.DataFrame(n[:, 1:], columns=["EU_OTH", "OTH"]).groupby(g.region.to_numpy()).sum()
    shares = N.split(CC, rt, kind=NUTS_KIND, national=national_iso3())
    xwall = crosswalk()
    mixes = N.leaf_mixes(shares, N.block_mix(xwall, CC))
    anchor = g.sort_values("T").groupby("k10").cell.last()
    fb = pd.concat([pd.DataFrame({"cell": g.cell.to_numpy(), "k10": g.k10.to_numpy(), "region": g.region.to_numpy(),
                                  "cls": c, "n": n[:, i + 1]}) for i, c in enumerate(["EU_OTH", "OTH"])], ignore_index=True)
    fb = fb[fb.n > 0]
    counts = N.expand_cells(fb, mixes, TINY, anchor)
    counts["basis"] = "birthplace"
    counts["confidence"] = "low"
    nat = pd.DataFrame({"cell": g.cell.to_numpy(), "group_id": MAJORITY, "count": n[:, 0], "basis": "residual", "confidence": "medium"})
    counts = pd.concat([nat[nat["count"] > 0], counts], ignore_index=True)
    counts = counts.groupby(["cell", "group_id"], as_index=False).agg(
        count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first")).rename(columns={"cell": "unit_id"})
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    geom = shapely.box(g.x.to_numpy(), g.y.to_numpy(), g.x.to_numpy() + 1000, g.y.to_numpy() + 1000)
    units = gpd.GeoDataFrame({"unit_id": g.cell.to_numpy(), "name": g.cell.to_numpy(), "admin_level": 9,
                              "source_pop": g["T"].to_numpy(), "rescale_group": g.k10.to_numpy()}, geometry=geom, crs=3035).to_crs(4326)
    meta = {"sources": ["Eurostat Census 2021 1 km grid V3 (country file)", f"Eurostat {MIX_FILE[:-5]}",
                        f"Eurostat cens_21{NUTS_KIND}_r3 (NUTS 3)"],
            "unit_level": "1 km census grid cell", "mix_level": f"NUTS 3 ({NUTS_KIND}, IPF to the national {MIX_FILE[:-5]})",
            "regions": int(g.region.nunique()),
            "units": int(len(g)), "population": float(g["T"].sum()),
            "born_abroad_share": float((n[:, 1:].sum()) / n.sum()), "cells_using_10km_mix": int(use10.sum())}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units, meta=meta)


# ---------------------------------------------------------------- freguesia nationality (city detail, Dec 2026)

FINE = RAW / "fine"
FREG_FILE = FINE / "nationality_by_country_by_freguesia_2021.csv"
CAOP = FINE / "caop" / "freguesias_caop2025_s10m.parquet"
FREG_SOURCE_ID = "PRT_INE_census2021_freguesia_nationality"
# Share of the Portuguese nationals born in a country who are ethnic Portuguese (returnees from the
# colonies, emigrants' children born abroad); the rest are naturalised immigrants and take the
# country's ethnic mix. JUDGEMENT (NOTES.md): Angola 0.75 and Mozambique 0.9 (1975 retornados; Angola
# also has many naturalised Angolans: 125k Angola-born Portuguese against 61k Mozambique-born, about
# the 1975 settler ratio 335k : 200k would give 100k retornados); Brazil 0.3 (naturalised Brazilians
# and Luso-descendants); Venezuela 0.8 and South Africa 0.9 (Madeiran emigrant families); Goa,
# Daman and Diu 0.5; Cape Verde 0.1, Guinea-Bissau 0.1, São Tomé 0.2. France, Switzerland, Luxembourg,
# Andorra 1.0 and the rest of Western Europe 0.95 (emigrants' children); North America and Oceania 0.9,
# Argentina and Uruguay 0.7. Eastern Europe and the rest: 0.
PT_SHARE = {"FRA": 1.0, "CHE": 1.0, "LUX": 1.0, "AND": 1.0, "AGO": 0.75, "MOZ": 0.9, "BRA": 0.3, "VEN": 0.8, "ZAF": 0.9, "IND": 0.5, "MAC": 0.8, "TLS": 0.5,
            "CPV": 0.1, "GNB": 0.1, "STP": 0.2, "USA": 0.9, "CAN": 0.9, "AUS": 0.9, "NZL": 0.9, "ARG": 0.7,
            "URY": 0.7, "CHL": 0.5}
EAST = {"UKR", "MDA", "RUS", "ROU", "BGR", "BLR", "GEO", "ARM", "SRB", "ALB", "BIH", "MKD", "MNE", "XKX", "TUR",
        "POL", "LTU", "LVA", "EST", "CZE", "SVK", "HUN"}


def read_freguesias() -> pd.DataFrame:
    """INE indicator 0014632 (census 2021, geography 2025): the file's line breaks are written as
    literal '\\n' and the BOM as '\\ufeff'; the first line is a comment."""
    import io
    txt = FREG_FILE.read_text(encoding="utf-8").replace("\\n", "\n").replace("\\ufeff", "").lstrip("﻿")
    lines = [l for l in txt.split("\n") if l and not l.startswith("#")]
    d = pd.read_csv(io.StringIO("\n".join(lines)), dtype={"geocod": str})
    d = d[d.geocod.str.len() == 6].copy()
    d.columns = [c.split(" - ")[0] for c in d.columns]
    return d.set_index("geocod")


@lru_cache(maxsize=1)
def _continent() -> dict[str, str]:
    ne = gpd.read_file(ROOT / "data" / "raw" / "ne" / "ne_10m_admin_0_countries" / "ne_10m_admin_0_countries.shp",
                       ignore_geometry=True)
    iso = ne["ISO_A3"].where(ne["ISO_A3"] != "-99", ne["ADM0_A3"])
    out = dict(zip(iso, ne["CONTINENT"]))
    out.update({"FRA": "Europe", "NOR": "Europe", "XKX": "Europe", "CYP": "Europe"})
    return out


def _category_sets(cols: list[str]) -> dict[str, set | None]:
    """Freguesia column -> set of ISO3 for the 'other countries' columns (None for a single country)."""
    from pipeline.nuts3mix import iso3_of
    named = {iso3_of(c) for c in cols if iso3_of(c)}
    cont = _continent()
    allc = set(cont) - {"PRT"}
    eu = {iso3_of(c) for c in EU} - {"PRT"}
    def of(*cs):
        return {i for i in allc if cont.get(i) in cs} - named
    return {"ZZ": of("Europe") - eu, "2OP": of("Africa"), "3OP": of("North America", "South America"),
            "4OP": of("Asia") - eu, "5OP": of("Oceania")}


def _mixer():
    """iso3 -> leaf mix: the crosswalk's 'PT|C|<ISO3>' blocks, else origin_mix (mix_for)."""
    from pipeline.nuts3mix import block_mix
    xw = crosswalk()
    have = set(xw.source_code[xw.source_code.str.startswith(f"{CC}|C|")].str[len(CC) + 3:])
    bm = block_mix(xw, CC)
    cache: dict = {}
    def f(iso):
        if iso not in cache:
            cache[iso] = bm(iso) if iso in have else mix_for(iso)
        return cache[iso]
    return f


def run():
    """Census 2021 nationality by freguesia (3,259, geography 2025) on CAOP 2025 polygons.

    - Foreign nationals (64 categories): each country -> its ethnic mix (crosswalk blocks 'PT|C|<ISO3>',
      i.e. pipeline.origin.origin_mix with diaspora overrides). 'Other countries' columns are split into
      countries by the NUTS 3 region's own census citizenship table (Eurostat cens_21ctz_r3).
    - Portuguese nationals: ethnic Portuguese (residual), except the naturalised: per NUTS 3 region and
      country, census-born-there minus citizens-of (cens_21cob_r3 - cens_21ctz_r3) = Portuguese nationals
      born in that country; the non-Portuguese share of them (1 - PT_SHARE) take the country's mix and are
      placed in the region's freguesias by that country's nationals (80%) and all foreigners (20%).
    - Units: freguesias, rescale group = municipality (D-014); counts 2021, scaled to the 2025 grid.
    Overlays then add the 2021-2025 newcomers (growth_since_census.csv) and Roma (minorities.csv)."""
    from pipeline.build import AdapterResult
    from pipeline import nuts3mix as N
    F = read_freguesias()
    G = gpd.read_parquet(CAOP).set_index("dtmnfr")
    miss = sorted(set(F.index) - set(G.index))
    if miss:
        raise ValueError(f"PRT: freguesias without a CAOP polygon: {miss[:10]}")
    G = G.loc[F.index]
    # NUTS 3 (2021) of each freguesia, for the Eurostat tables
    nuts = gpd.read_file(N.NUTS3)
    nuts = nuts[nuts.CNTR_CODE == CC].to_crs(3763)
    rp = gpd.GeoDataFrame(geometry=G.geometry.to_crs(3763).representative_point(), index=G.index)
    j = gpd.sjoin_nearest(rp, nuts[["NUTS_ID", "geometry"]], how="left")
    reg = j[~j.index.duplicated()]["NUTS_ID"].reindex(F.index)
    ctz, cob = N.table(CC, "ctz"), N.table(CC, "cob")
    for t in (ctz, cob):
        t.columns = [N.iso3_of(c) for c in t.columns]
    ctz = ctz.T.groupby(level=0).sum().T
    cob = cob.T.groupby(level=0).sum().T
    leaf_cols = [c for c in F.columns if c not in {"geodsg", "T", "PT", "EST", "1", "1XG", "1OP", "2", "3", "4", "5"}]
    sets = _category_sets(leaf_cols)
    mixf = _mixer()
    # region x category -> origin weights -> leaf mix
    def origin_w(col, r):
        if col == "APA":
            return {"_stateless": 1.0}
        if col in sets:
            S = [i for i in sets[col] if i in ctz.columns]
            w = ctz.loc[r, S] if r in ctz.index else ctz[S].sum()
            if w.sum() <= 0:
                w = ctz[S].sum()
            w = w[w > 0]
            return (w / w.sum()).to_dict()
        return {N.iso3_of(col): 1.0}
    leaf_rows = []                                   # (freguesia, leaf, count, basis)
    for r, fr in F.groupby(reg):
        for col in leaf_cols:
            n = fr[col].astype(float)
            n = n[n > 0]
            if not len(n):
                continue
            mix: dict = {}
            for iso, w in origin_w(col, r).items():
                m = {"unk.foreign_unspecified": 1.0} if iso == "_stateless" else mixf(iso)
                for g, s in m.items():
                    mix[g] = mix.get(g, 0.0) + w * s
            for g, s in mix.items():
                leaf_rows.append(pd.DataFrame({"unit_id": n.index, "group_id": g, "count": n.to_numpy() * s}))
    foreign = pd.concat(leaf_rows, ignore_index=True)
    foreign["basis"] = "citizenship"
    # naturalised (Portuguese nationals born abroad, not of Portuguese descent)
    est = F["EST"].astype(float)
    col_of = {N.iso3_of(c): c for c in leaf_cols if N.iso3_of(c)}
    nat_rows, natz = [], pd.Series(0.0, index=F.index)
    for r in cob.index:
        fr = F.index[reg.to_numpy() == r]
        if not len(fr):
            continue
        d = (cob.loc[r] - ctz.loc[r].reindex(cob.columns, fill_value=0.0)).clip(lower=0)
        for iso, n in d.items():
            share = PT_SHARE.get(iso, 0.95 if (_continent().get(iso) == "Europe" and iso not in EAST) else 0.0)
            k = n * (1 - share)
            if k < 1:
                continue
            wf = est[fr] / est[fr].sum() if est[fr].sum() > 0 else pd.Series(1 / len(fr), index=fr)
            c = col_of.get(iso)
            if c is not None and F.loc[fr, c].sum() > 0:
                w = 0.8 * F.loc[fr, c] / F.loc[fr, c].sum() + 0.2 * wf
            else:
                w = wf
            add = w * k
            natz = natz.add(add, fill_value=0.0)
            for g, s in mixf(iso).items():
                nat_rows.append(pd.DataFrame({"unit_id": add.index, "group_id": g, "count": add.to_numpy() * s}))
    nat = pd.concat(nat_rows, ignore_index=True)
    pt = F["PT"].astype(float)
    cap = (0.5 * pt / natz.where(natz > 0, 1.0)).clip(upper=1.0)        # at most half of the nationals
    nat["count"] = nat["count"] * nat.unit_id.map(cap).to_numpy()
    nat["basis"] = "modelled"
    natz = (natz * cap).reindex(F.index, fill_value=0.0)   # Series.add returns a sorted union index
    # T = PT + EST + APA (stateless, counted above as foreign)
    res = (F["T"].astype(float) - est - F["APA"].astype(float) - natz).reindex(F.index).clip(lower=0)
    port = pd.DataFrame({"unit_id": F.index, "group_id": MAJORITY, "count": res.to_numpy(), "basis": "residual"})
    counts = pd.concat([port, foreign, nat], ignore_index=True)
    counts = counts.groupby(["unit_id", "group_id", "basis"], as_index=False)["count"].sum()
    # rows under half a person are pooled per (municipality, group) on the municipality's largest freguesia
    mun = counts.unit_id.str[:4]
    big = F["T"].groupby(F.index.str[:4]).idxmax()
    small = counts["count"] < 0.5
    sm = counts[small].groupby([mun[small], "group_id", "basis"], as_index=False)["count"].sum()
    sm = sm.rename(columns={"unit_id": "mun"}) if "unit_id" in sm else sm
    sm["unit_id"] = sm.iloc[:, 0].map(big)
    counts = pd.concat([counts[~small], sm[["unit_id", "group_id", "basis", "count"]]], ignore_index=True)
    counts = counts.groupby(["unit_id", "group_id", "basis"], as_index=False)["count"].sum()
    counts["confidence"] = np.where(counts.basis == "modelled", "low", np.where(counts.basis == "citizenship", "medium", "high"))
    counts["source_id"] = FREG_SOURCE_ID
    counts["year"] = YEAR
    units = gpd.GeoDataFrame({"unit_id": F.index, "name": F["geodsg"].to_numpy(), "admin_level": 8,
                              "source_pop": F["T"].astype(float).to_numpy(), "rescale_group": F.index.str[:4]},
                             geometry=G.geometry.to_numpy(), crs=4326)
    meta = {"sources": ["INE Censos 2021, indicator 0014632 (nationality by freguesia, geography 2025)",
                        "Eurostat cens_21ctz_r3 / cens_21cob_r3 (NUTS 3), for 'other countries' and the naturalised",
                        "DGT CAOP 2025 freguesias"],
            "unit_level": "freguesia (3,259, CAOP 2025)", "population": float(F["T"].sum()),
            "foreign_nationals": float(est.sum()), "naturalised_estimate": float(natz.sum()),
            "regions": int(reg.nunique())}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units, meta=meta)


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
