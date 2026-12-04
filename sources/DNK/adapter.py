"""Denmark: Statistics Denmark FOLK1C, population 1 January 2025 by municipality and country of
origin (oprindelsesland), Tier 3.

Country of origin is the person's own country of birth for immigrants and the parents' country for
descendants (second generation counted). "Persons of Danish origin" (country of origin Denmark)
are the residual nwe.danish (brief section 5). Each origin country gets its ethnic mix from this
project's build (pipeline.origin.origin_mix); Greenland and the Faroe Islands get their own builds
(Kalaallit, Faroese). Former states and "not stated" regions go to explicit unspecified leaves.
Units: GISCO LAU 2024 (98 municipalities, unchanged since 2007).

Copenhagen (city detail audit, approach B, pipeline.finesplit): Københavns Kommune's own
statistikbank table KKBEF3 (population by rode, sex, age and citizenship, 2025K1) counts each of
the city's 400 roder (statistical districts, ~1,700 people) by citizenship: Danish / Western /
non-Western (Statistics Denmark's country list, taxonomy/country_groups.csv dst_western). The
kommune's counts are split over the roder: persons of Danish origin by Danish citizens, Western
origins by Western citizens, non-Western origins by non-Western citizens. Citizenship stands in
for origin (naturalised immigrants and most descendants are Danish citizens), so this places the
foreign-origin groups where their compatriots without Danish citizenship live. Rode polygons:
kbhkort WFS k101:rode. Statistics Denmark's parish table KMSTA001 (sogn x herkomst, all of
Denmark) needs parish polygons from Dataforsyningen, which require a token, so it is not used.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "dnk"
ISO3 = "DNK"
SOURCE_ID = "DNK"
YEAR = 2025
MAJORITY = "nwe.danish"
NAME_ISO = {"Kosovo": "XKX", "Northern Ireland": "GBR", "Russia": "RUS", "Serbia and Montenegro": "SRB",
            "Yugoslavia, Federal Republic": "SRB", "Turkey": "TUR", "Vatican City State": "VAT", "GDR": "DEU",
            "Congo, Democratic Republic": "COD", "Congo, Republic": "COG", "Ivory Coast": "CIV", "Gambia, The": "GMB",
            "Cape Verde": "CPV", "Reunion": "REU", "Saint Helena": "SHN", "Southwest Africa": "NAM",
            "Equatorial Guinea ": "GNQ", "USA": "USA", "Curacao": "CUW", "Falkland Islands": "FLK",
            "Netherlands Antilles": "CUW", "French West Indies": "GLP", "Abu Dhabi": "ARE", "Dubai": "ARE",
            "Trucial Oman": "ARE", "Brunei": "BRN", "Gaza": "PSE", "West Bank": "PSE", "West bank and Gaza": "PSE",
            "East Jerusalem": "PSE", "Palestine": "PSE", "North Yemen": "YEM", "Sikkim": "IND", "East Timor": "TLS",
            "French territories in the Pacific": "PYF"}
UNSPEC = {"Yugoslavia": "eeu.slavic_unspecified", "Soviet Union": "eeu.unspecified",
          "Czechoslovakia": "eeu.slavic_unspecified", "Europe not stated": "nwe.european_unspecified",
          "Spanish territories in Africa": "unk.african_unspecified", "Africa not stated": "unk.african_unspecified",
          "North America not stated": "unk.foreign_unspecified", "British West Indies": "afd.unspecified",
          "West Indies": "afd.unspecified", "South and central America not stated": "unk.foreign_unspecified",
          "Indochina": "msea.unspecified", "Middle East not stated": "mena.unspecified",
          "Asia not stated": "unk.asian_unspecified", "Pacific Islands": "aun.pacific_islander_unspecified",
          "Stateless": "unk.foreign_unspecified", "Not stated": "unk.unspecified"}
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


def info() -> dict:
    return {v["id"]: v for v in json.loads((RAW / "statbank_FOLK1C_tableinfo.json").read_text())["variables"]}


def write_crosswalk() -> None:
    import pycountry
    names = {}
    for x in pycountry.countries:
        for n in {x.name, getattr(x, "common_name", x.name), getattr(x, "official_name", x.name)}:
            names[n.lower()] = x.alpha_3
    rows = []

    def add(src, label, mix, basis, conf, note):
        items = sorted(mix.items(), key=lambda x: -x[1])
        shares = [round(s, 8) for _, s in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        rows.extend([src, label, g, s, basis, conf, note] for (g, _), s in zip(items, shares))

    for c in info()["IELAND"]["values"]:
        t = c["text"]
        if t == "Total":
            continue
        if t == "Denmark":
            add(f"DK|{t}", "Persons of Danish origin", {MAJORITY: 1.0}, "residual", "medium", "brief section 5: majority residual")
        elif t in UNSPEC:
            add(f"DK|{t}", t, {UNSPEC[t]: 1.0}, "birthplace", "low", "former state or region not stated (rule 7)")
        else:
            m, note, conf = mix_for(NAME_ISO.get(t) or names[t.lower()])
            add(f"DK|{t}", t, m, "birthplace", conf, note + "; own or parents' country of birth")
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


CITY = RAW / "city"
COPENHAGEN = "101"


def copenhagen_fine() -> tuple[pd.DataFrame, "gpd.GeoDataFrame"]:
    t = pd.read_csv(CITY / "kk_KKBEF3_roder_statsb_2025K1.csv", dtype=str)
    t = t[t.rode.str.startswith("Rode")].copy()
    t["fine_id"] = "101-R" + t.rode.str.split().str[1].str.zfill(3)
    for c in ["Danmark", "Vestlige lande", "Ikke-vestlige lande"]:
        t[c] = pd.to_numeric(t[c].str.replace(r"\s", "", regex=True), errors="coerce").fillna(0)
    t["_T"] = t["Danmark"] + t["Vestlige lande"] + t["Ikke-vestlige lande"]
    f = t.rename(columns={"Danmark": "DK", "Vestlige lande": "WEST", "Ikke-vestlige lande": "NONWEST"}).melt(
        id_vars=["fine_id"], value_vars=["_T", "DK", "WEST", "NONWEST"], var_name="fcat", value_name="count")
    f["parent_id"] = COPENHAGEN
    g = gpd.read_file(CITY / "kk_roder.geojson").to_crs(4326)
    g["fine_id"] = "101-R" + g.rode_nr.astype(int).astype(str).str.zfill(3)
    g = g.dissolve(by="fine_id", as_index=False)
    g["parent_id"] = COPENHAGEN
    g["name"] = "København, " + g.rodenavn.astype(str)
    g["source_pop"] = g.fine_id.map(t.set_index("fine_id")["_T"]).fillna(0)
    return f, g[["fine_id", "parent_id", "name", "source_pop", "geometry"]]


def fine_cats() -> dict[str, str]:
    """Source code -> KKBEF3 citizenship category (DST western / non-western)."""
    import pycountry
    from pipeline.finesplit import origin_group
    names = {}
    for x in pycountry.countries:
        for n in {x.name, getattr(x, "common_name", x.name), getattr(x, "official_name", x.name)}:
            names[n.lower()] = x.alpha_3
    out = {}
    for c in info()["IELAND"]["values"]:
        t = c["text"]
        if t == "Total":
            continue
        if t == "Denmark":
            out[f"DK|{t}"] = "DK"
        elif t in ("Not stated", "Stateless"):
            out[f"DK|{t}"] = "_T"
        elif t in UNSPEC:
            out[f"DK|{t}"] = "NONWEST"
        else:
            iso = NAME_ISO.get(t) or names.get(t.lower())
            out[f"DK|{t}"] = "WEST" if origin_group(iso, "dst_western") == "1" else "NONWEST"
    return out


# ---------------------------------------------------------------- placement inside kommuner by parish (city detail)
# Statistics Denmark KMSTA001 (1 January 2026): every parish (sogn) by herkomst: Danish origin, immigrants and
# descendants from Western and from non-Western countries. Parish polygons: DAGI sogneinddeling (Datafordeler),
# from GeoInfo's public ArcGIS mirror (data/raw/dnk/fine/dagi_sogne_2026.gpkg). The kommune counts (FOLK1C) are
# kept; after the overlays, pipeline.build.refine_fine places each kommune's groups on its parishes: immigrants
# from a country by the parish's immigrants from Western / non-Western countries, descendants likewise, persons
# of Danish origin by Danish origin. Copenhagen keeps its 400 roder (finer than its parishes) and gets no parish
# labels.
FINE = RAW / "fine"
KM_COL = {"Personer med dansk oprindelse": "DK", "Indvandrere fra vestlige lande": "IMM_W",
          "Indvandrere fra ikke-vestlige lande": "IMM_NW", "Efterkommere fra vestlige lande": "DES_W",
          "Efterkommere fra ikke-vestlige lande": "DES_NW"}


def parish_table() -> pd.DataFrame:
    k = pd.read_csv(CITY / "statbank_KMSTA001_2026.csv", sep=";")
    k["sogn"] = k.SOGN.str[:4]
    k = k[k.sogn.str.fullmatch(r"\d{4}") & ~k.sogn.isin(["0000", "9999"])]
    t = k.assign(col=k.HERKOMST.map(KM_COL)).pivot_table(index="sogn", columns="col", values="INDHOLD", aggfunc="sum").fillna(0)
    t["_T"] = t.sum(axis=1)
    return t


def fine_placement(d: pd.DataFrame, xw: pd.DataFrame, units: "gpd.GeoDataFrame"):
    """fine_labels (parish per WorldPop cell, 0 in Copenhagen) and fine_counts (parish x leaf weights).

    w[p, g] = sum over origin c and herkomst h of N_K[c, h] x(g|c) F[p, k(c, h)] / F[K, k(c, h)], K the parish's
    kommune (representative point), F the parish table and N the FOLK1C kommune counts."""
    import numpy as np
    from pipeline import cells as C
    info = {}
    t = parish_table()
    geo = gpd.read_file(FINE / "dagi_sogne_2026.gpkg").to_crs(4326)
    geo["sogn"] = geo.sognekode.astype(str).str.zfill(4)
    geo = geo[geo.sogn.isin(t.index)].reset_index(drop=True)
    geo["geometry"] = geo.geometry.make_valid()
    kom = units[["unit_id", "geometry"]].copy()
    rp = gpd.GeoDataFrame(geo[["sogn"]], geometry=geo.geometry.representative_point(), crs=4326)
    j = gpd.sjoin(rp, kom, how="left", predicate="within").drop_duplicates("sogn")
    geo["kom"] = geo.sogn.map(j.set_index("sogn").unit_id)
    if geo.kom.isna().any():                         # representative point in the sea (islands): nearest kommune
        miss = geo.kom.isna()
        nj = gpd.sjoin_nearest(rp[miss.to_numpy()].to_crs(25832), kom.to_crs(25832), how="left").drop_duplicates("sogn")
        geo.loc[miss, "kom"] = geo.loc[miss, "sogn"].map(nj.set_index("sogn").unit_id)
    geo = geo[geo.kom != COPENHAGEN].reset_index(drop=True)
    info["parishes"] = int(len(geo))
    F = t.loc[geo.sogn].assign(kom=geo.kom.to_numpy()).reset_index().melt(id_vars=["sogn", "kom"], var_name="col", value_name="F")
    F = F[F.F > 0]
    FK = F.groupby(["kom", "col"]).F.sum()
    # kommune counts by origin and herkomst
    h = d[d.HERKOMST.isin(["Immigrants", "Descendant"]) & (d.IELAND != "Total")]
    h = h.assign(source_code="DK|" + h.IELAND)
    cat = fine_cats()
    h["col"] = [("_T" if cat.get(sc, "_T") == "_T" else ("IMM_" if hk == "Immigrants" else "DES_")
                 + ("W" if cat[sc] == "WEST" else "NW")) for sc, hk in zip(h.source_code, h.HERKOMST)]
    dk = d[(d.HERKOMST == "Total") & (d.IELAND == "Denmark")].assign(source_code="DK|Denmark", col="DK")
    n = pd.concat([h, dk])[["unit", "source_code", "col", "INDHOLD"]].rename(columns={"unit": "kom", "INDHOLD": "n"})
    n = n[(n.n > 0) & (n.kom != COPENHAGEN)]
    has = np.array([FK.get(k, 0) > 0 for k in zip(n.kom, n.col)])
    n.loc[~has, "col"] = "_T"
    info["pop_placed_by_total"] = float(n.loc[n.col == "_T", "n"].sum())
    m = n.merge(xw[["source_code", "group_id", "share"]], on="source_code")
    m["v"] = m.n * m.share
    sh = m.groupby(["kom", "col", "group_id"], as_index=False).v.sum()
    sh["v"] = sh.v / sh.set_index(["kom", "col"]).index.map(FK).to_numpy()
    w = F.merge(sh, on=["kom", "col"])
    w["count"] = w.F * w.v
    w = w.groupby(["sogn", "group_id"], as_index=False)["count"].sum()
    geo["sub"] = np.arange(1, len(geo) + 1)
    w["sub"] = w.sogn.map(dict(zip(geo.sogn, geo["sub"]))).astype(np.int64)
    cells = C.load_cells(ISO3)
    lab = C.rasterize_labels(cells, geo.geometry, geo["sub"].to_numpy())
    cph = C.rasterize_labels(cells, kom[kom.unit_id == COPENHAGEN].geometry.reset_index(drop=True), np.array([1]))
    lab[cph > 0] = 0
    info["parishes_with_cells"] = int((np.bincount(lab, minlength=len(geo) + 1)[1:] > 0).sum())
    info["pop_outside_parish_labels"] = float(cells.pop[lab == 0].sum())
    info["fine_rows"] = int(len(w))
    from pipeline.paths import interim
    geo[["sub", "sogn", "navn", "kom"]].to_parquet(interim(ISO3) / "fine_subs.parquet", index=False)
    return lab, w[["sub", "group_id", "count"]], info


def run():
    from pipeline.build import AdapterResult
    from pipeline import finesplit as FS
    d = pd.read_csv(RAW / "statbank_FOLK1C_2025K1.csv", sep=";", encoding="utf-8-sig")
    area = {v["text"]: v["id"] for v in info()["OMRÅDE"]["values"]}
    d["unit"] = d["OMRÅDE"].map(area)
    d = d[d.unit.fillna("").str.fullmatch(r"\d{3}") & (d.unit >= "100")]   # municipalities, not regions 081-085
    d0 = d
    d = d[(d.HERKOMST == "Total")]
    pop = d[d.IELAND == "Total"].set_index("unit").INDHOLD
    long = d[d.IELAND != "Total"].assign(source_code=lambda x: "DK|" + x.IELAND, n=lambda x: x.INDHOLD)
    long = long[long.n > 0]
    xw = crosswalk()
    m = long.merge(xw[["source_code", "group_id", "share", "basis", "confidence"]], on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk.csv lacks {m[m.group_id.isna()].source_code.unique()[:5]}")
    m["count"] = m.n * m.share
    m["fcat"] = m.source_code.map(fine_cats()).fillna("_T")
    counts = m.groupby(["unit", "group_id", "fcat"], as_index=False).agg(count=("count", "sum"), basis=("basis", "first"),
                                                                          confidence=("confidence", "first"))
    counts = counts.rename(columns={"unit": "unit_id"})
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    units = gpd.read_file(RAW / "LAU_RG_01M_2024_4326.gpkg", where="CNTR_CODE = 'DK'").to_crs(4326)
    units["unit_id"] = units.GISCO_ID.str[3:]
    units = units.rename(columns={"LAU_NAME": "name"})
    units["admin_level"] = 2
    units["source_pop"] = units.unit_id.map(pop).fillna(0)
    lab, fc, finfo = fine_placement(d0, xw, units)
    fine, geo = copenhagen_fine()
    out = FS.disaggregate(counts, fine)
    FS.check_invariant(counts, out, ["group_id"])
    counts = out
    units = FS.replace_units(units[["unit_id", "name", "admin_level", "source_pop", "geometry"]], geo)
    meta = {"sources": ["Statistics Denmark FOLK1C 2025Q1", "GISCO LAU 2024",
                        "Københavns Kommune statistikbank KKBEF3 2025K1 (roder x citizenship)", "kbhkort WFS k101:rode"],
            "unit_level": "kommune; Copenhagen split into 400 roder",
            "fine_level": "parish (KMSTA001 2026 herkomst x DAGI sogne), all kommuner except Copenhagen", "fine_info": finfo,
            "units": int(len(pop)), "unmatched_units": sorted(set(pop.index) - set(units.unit_id)),
            "population": float(pop.sum())}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], meta=meta,
                         fine_labels=lab, fine_counts=fc)


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
