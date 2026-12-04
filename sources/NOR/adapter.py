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

Oslo (city detail audit, approach B, pipeline.finesplit): the kommune's counts are split over its
15 bydeler plus Sentrum and Marka by SSB table 13882 (immigrants and Norwegian-born to immigrant
parents by world region, 1 January 2026): each background country follows its SSB world region
(taxonomy/country_groups.csv, ssb_world_region: Nordic, EU/EFTA to 2004, new EU, USA/Canada,
Australia/NZ, Europe outside the EU, Africa, Asia, Latin America, Oceania; stateless, unknown),
and the residual follows the rest of the bydel's population (Oslo kommune statistikkbank BEF024,
2026; Sentrum and Marka from 13882's population shares). Bydel polygons: SSB grunnkretser 2026
(Kartverket WFS) dissolved by the KLASS correspondence bydel 2020 - grunnkrets 2026.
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


CITY = RAW / "city"
OSLO = "0301"
GLEAVES = ["G11", "G12", "G13", "G14", "G15", "G21", "G22", "G23", "G24", "G25", "G26", "G91", "G92"]


def oslo_fine() -> tuple[pd.DataFrame, "gpd.GeoDataFrame"]:
    """Oslo bydeler: long table (fine_id, fcat, count) with SSB world regions, REST and _T, and polygons."""
    meta = json.loads((CITY / "ssb13882_metadata.json").read_text())["variables"]
    reg = dict(zip(meta[0]["valueTexts"], meta[0]["values"]))
    lb = dict(zip(meta[2]["valueTexts"], meta[2]["values"]))
    d = pd.read_csv(CITY / "ssb13882_2026.csv", encoding="latin-1")
    d["fine_id"] = d.region.map(reg).str[:6]
    d["fcat"] = d.landbakgrunn.map(lb)
    d = d[d.fcat.isin(GLEAVES) & ~d.fine_id.isin(["030100", "030199"])]
    f = d.groupby(["fine_id", "fcat"], as_index=False)["Personer 2026"].sum().rename(columns={"Personer 2026": "count"})
    # population: BEF024 delbydeler summed to bydel (codes BBDD), Sentrum and Marka from 13882's shares
    b = pd.read_csv(CITY / "oslo_BEF024_2026.csv", encoding="latin-1")
    bm = json.loads((CITY / "oslo_BEF024_metadata.json").read_text())["variables"][0]
    code = dict(zip(bm["valueTexts"], bm["values"]))
    b["c"] = b.bosted.map(code)
    b = b[b.c.str.len().between(3, 4) & (b.c.str[:-2].astype(int) <= 15)]
    pop = b.groupby(OSLO + b.c.str[:-2].str.zfill(2))[b.columns[3]].sum()
    a = pd.read_csv(CITY / "ssb13882_2026_andel.csv", encoding="latin-1")
    a.columns = ["region", "kat", "lb", "yr", "var", "v"]
    a = a.pivot_table(index=["region", "kat", "lb"], columns="var", values="v", aggfunc="first").reset_index()
    a = a.sort_values("Personer").drop_duplicates("region", keep="last")
    a["pop"] = a["Personer"] / a["Andel av befolkningen (prosent)"] * 100
    a["fine_id"] = a.region.map(reg).str[:6]
    for k in ("030116", "030117"):
        pop[k] = round(float(a.set_index("fine_id").at[k, "pop"]))
    imm = f.groupby("fine_id")["count"].sum()
    rest = (pop - imm.reindex(pop.index, fill_value=0)).clip(lower=0)
    f = pd.concat([f, pd.DataFrame({"fine_id": rest.index, "fcat": "REST", "count": rest.values}),
                   pd.DataFrame({"fine_id": pop.index, "fcat": "_T", "count": pop.values})], ignore_index=True)
    f["parent_id"] = OSLO
    gk = gpd.read_file(CITY / "oslo_grunnkretser_2026.geojson")
    k = pd.DataFrame(json.loads((CITY / "klass_bydel_grunnkrets_2026.json").read_text())["correspondenceMaps"])
    gk["fine_id"] = gk.grunnkretsnummer.map(dict(zip(k.targetCode, k.sourceCode)))
    if gk.fine_id.isna().any():
        raise ValueError(f"grunnkretser without bydel: {gk[gk.fine_id.isna()].grunnkretsnummer.tolist()[:5]}")
    geo = gk.dissolve(by="fine_id", as_index=False)[["fine_id", "geometry"]].to_crs(4326)
    names = {v[:6]: t for t, v in reg.items()}
    geo["name"] = "Oslo, " + geo.fine_id.map(names)
    geo["parent_id"] = OSLO
    geo["source_pop"] = geo.fine_id.map(pop).fillna(0)
    if set(geo.fine_id) != set(pop.index):
        raise ValueError("bydel polygons and table differ")
    return f, geo


# Bergen, Trondheim and Stavanger (city detail audit 2, approach B): SSB 11366, population by bydel and
# citizenship (264 citizenships, 1 January 2026). Each background country follows its own citizens in the
# kommune ("C<code>") where the kommune has at least MIN_CIT of them, else its SSB world region's citizens,
# else all foreign citizens; the residual follows Norwegian citizens. Citizenship stands in for country
# background (naturalised immigrants and most of the second generation are Norwegian citizens). People with
# an unknown bydel (code ..99) are left out of the shares. Polygons: Kartverket grunnkretser 2026
# (sources/NOR/fetch_city.py) dissolved by the KLASS bydel - grunnkrets correspondence.
FINE = RAW / "fine"
BYDEL_KOMMUNER = {"4601": "Bergen", "5001": "Trondheim", "1103": "Stavanger"}
MIN_CIT = 50


def city_bydeler() -> tuple[pd.DataFrame, "gpd.GeoDataFrame"]:
    from pipeline import finesplit as FS
    d = pd.read_csv(FINE / "ssb11366_bydel_statsborgerskap_latest.csv", dtype=str)
    d["count"] = pd.to_numeric(d["11366"], errors="coerce").fillna(0)
    d = d[d.Region.str[:4].isin(BYDEL_KOMMUNER) & (d.Region.str[-2:] != "99") & (d.Region.str[-2:] != "00")]
    d["parent_id"] = d.Region.str[:4]
    cc = countries()
    reg = {k: FS.origin_group(iso, "ssb_world_region") for k, (_, iso) in cc.items() if iso}
    reg.update({"980": "G91", "990": "G92"})
    rows = [d.assign(fcat="C" + d.Statsborg)]
    rows.append(d[d.Statsborg.map(reg).notna()].assign(fcat=lambda x: x.Statsborg.map(reg)))
    rows.append(d[d.Statsborg != "000"].assign(fcat="FOR"))
    rows.append(d.assign(fcat="_T"))
    f = pd.concat(rows).groupby(["Region", "parent_id", "fcat"], as_index=False)["count"].sum().rename(columns={"Region": "fine_id"})
    # a country's own citizens place it only where the kommune has enough of them
    kt = f.groupby(["parent_id", "fcat"])["count"].transform("sum")
    f = f[~(f.fcat.str.match(r"^C\d") & (f.fcat != "C000") & (kt < MIN_CIT))]
    pop = f[f.fcat == "_T"].set_index("fine_id")["count"]
    k = pd.DataFrame(json.loads((CITY / "klass_bydel_grunnkrets_2026.json").read_text())["correspondenceMaps"])
    geos = []
    for kom, name in BYDEL_KOMMUNER.items():
        gk = gpd.read_file(FINE / f"grunnkretser_{kom}_2026.geojson")
        gk["grunnkretsnummer"] = gk.grunnkretsnummer.astype(str).str.zfill(8)
        gk["fine_id"] = gk.grunnkretsnummer.map(dict(zip(k.targetCode, k.sourceCode)))
        if gk.fine_id.isna().any():
            raise ValueError(f"grunnkretser without bydel: {gk[gk.fine_id.isna()].grunnkretsnummer.tolist()[:5]}")
        g = gk.dissolve(by="fine_id", as_index=False)[["fine_id", "geometry"]].to_crs(4326)
        g["name"] = name + ", " + g.fine_id.map(dict(zip(k.sourceCode, k.sourceName)))
        g["parent_id"] = kom
        geos.append(g)
    geo = pd.concat(geos, ignore_index=True)
    geo["source_pop"] = geo.fine_id.map(pop).fillna(0)
    if set(geo.fine_id) != set(pop.index):
        raise ValueError(f"bydel polygons and table differ: {set(geo.fine_id) ^ set(pop.index)}")
    return f[["fine_id", "parent_id", "fcat", "count"]], gpd.GeoDataFrame(geo, geometry="geometry", crs=4326)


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
    # fine category of each source code inside Oslo: SSB world region (or the residual)
    from pipeline import finesplit as FS
    reg = {f"NO|{k}": FS.origin_group(iso, "ssb_world_region") for k, (_, iso) in countries().items() if iso}
    reg.update({"NO|980": "G91", "NO|990": "G92"})
    # chain: own citizens (other cities), world region (Oslo and other cities), all foreign citizens
    chain = {sc: f"C{sc[3:]}|{r}|FOR" for sc, r in reg.items()}
    chain["NO|rest"] = "C000|REST"
    m["fcat"] = m.source_code.map(chain).fillna("_T")
    counts = m.groupby(["unit", "group_id", "fcat"], as_index=False).agg(count=("count", "sum"), basis=("basis", "first"),
                                                                          confidence=("confidence", "first"))
    counts = counts.rename(columns={"unit": "unit_id"})
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    units = gpd.read_file(RAW / "LAU_RG_01M_2024_4326.gpkg", where="CNTR_CODE = 'NO'").to_crs(4326)
    units["unit_id"] = units.GISCO_ID.str[3:]
    units = units.rename(columns={"LAU_NAME": "name"})
    units["admin_level"] = 2
    units["source_pop"] = units.unit_id.map(pop).fillna(0)
    fine, geo = oslo_fine()
    fine2, geo2 = city_bydeler()
    fine = pd.concat([fine, fine2], ignore_index=True)
    geo = pd.concat([geo, geo2[geo.columns]], ignore_index=True)
    out = FS.disaggregate(counts, fine)
    FS.check_invariant(counts, out, ["group_id"])
    counts = out
    units = FS.replace_units(units[["unit_id", "name", "admin_level", "source_pop", "geometry"]], geo)
    meta = {"sources": ["SSB 09817 (2024)", "SSB 07459 (2024)", "GISCO LAU 2024",
                        "SSB 13882 (2026, Oslo bydeler by world region)", "Oslo kommune BEF024 (2026)",
                        "SSB grunnkretser 2026 + KLASS bydel correspondence",
                        "SSB 11366 (2026, bydeler of Bergen, Trondheim, Stavanger by citizenship)"],
            "unit_level": "kommune; Oslo split into 15 bydeler + Sentrum + Marka; Bergen (8), Trondheim (4), Stavanger (9) into bydeler",
            "units": int(len(piv)), "unmatched_units": sorted(set(piv.index) - set(units.unit_id)),
            "population": float(pop.loc[piv.index].sum()), "immigrants_and_children": float(tot.sum())}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], meta=meta)


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
