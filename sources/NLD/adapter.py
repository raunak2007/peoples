"""Netherlands: CBS population by herkomstland (country of origin), 1 January 2025, Tier 3.

CBS's herkomstland (2022 classification) is the person's own country of birth if born abroad,
otherwise the mother's country of birth (father's if the mother was born in the Netherlands),
so the second generation is counted (brief section 5, "use parents' birthplace where published").
Herkomst Nederland is the residual majority leaf.

Two-level proxy (DECISIONS D-011):
- PC4 postcode areas (4,070; CBS 85640NED): Nederland, Indonesia, Morocco, Dutch Caribbean,
  Suriname, Turkey, Belgium, Germany, Poland, other Europe, Africa (excl. Morocco), America and
  Oceania (excl. Suriname and the Dutch Caribbean), Asia (excl. Indonesia and Turkey), unknown.
- The remainder categories (and the Dutch Caribbean) are split with the municipality's detailed
  herkomstland (CBS 85458NED, ~50 named countries); what is left after the named countries goes to
  explicit unspecified leaves (rule 7). Each PC4 takes the municipality where most of its
  addresses lie (CBS pc6hnr 2026).
Herkomst Indonesia is mostly Indo-Dutch and Moluccan, not Indonesian: see the NLD/IDN rows of
taxonomy/diaspora_overrides.csv.
"""
from __future__ import annotations

import csv
import json
import sys
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "nld"
ISO3 = "NLD"
SOURCE_ID = "NLD"
YEAR = 2025
MAJORITY = "nwe.dutch_people"

# PC4-level categories -> origin (ISO3), or a remainder category split by the municipality.
PC4_DIRECT = {"1012600": None, "H008632": "IDN", "H008673": "MAR", "H008751": "SUR", "H008766": "TUR",
              "H008552": "BEL", "H008592": "DEU", "H008718": "POL", "2012659": None}
PC4_REMAINDER = ["H008800", "H008860", "H008861", "H008862", "H007119"]
# Municipal named countries inside each PC4 remainder (CBS CategoryGroupID 4/6/7/8 and the Caribbean).
MEMBERS = {
    "H008800": {"H008559": "BIH", "H008567": "BGR", "H008605": "FRA", "H008615": "GRC", "H008627": "HUN",
                "H008636": "ITA", "H008706": "UKR", "H008719": "PRT", "H008723": "ROU", "H008724": "RUS",
                "H008736": "SRB", "H008749": "ESP", "H008776": "GBR", "H007069": "YUG", "H007204": "CSK",
                "H007172": "SUN"},
    "H008860": {"H008594": "EGY", "H008597": "ERI", "H008599": "ETH", "H008612": "GHA", "H008644": "CPV",
                "H008699": "NGA", "H008747": "SOM", "H008787": "ZAF"},
    "H008861": {"H008545": "AUS", "H008562": "BRA", "H008571": "CAN", "H008579": "COL", "H008778": "USA"},
    "H008862": {"H008533": "AFG", "H008575": "CHN", "H008603": "PHL", "H008631": "IND", "H008633": "IRQ",
                "H008634": "IRN", "H008710": "PAK", "H008753": "SYR", "H008757": "THA", "H008780": "VNM"},
    "H007119": {"H008544": "ABW", "H008586": "CUW"},
}
REST_LEAF = {"H008800": "nwe.european_unspecified", "H008860": "unk.african_unspecified",
             "H008861": "unk.foreign_unspecified", "H008862": "unk.asian_unspecified",
             "H007119": "unk.foreign_unspecified"}
FORMER_STATES = {"YUG": {"eeu.slavic_unspecified": 1.0}, "CSK": {"eeu.slavic_unspecified": 1.0},
                 "SUN": {"eeu.unspecified": 1.0}}
FALLBACK = {
    "CHN": {"eas.han.unspecified": 1.0}, "RUS": {"eeu.russian": 1.0}, "USA": {"edn.american": 1.0},
    "CAN": {"edn.canadian": 1.0},
    "BRA": {"mix.pardo_bra": 0.453, "edn.branco_bra": 0.435, "afd.afro_brazilian": 0.102},
}


def mix_for(iso3: str) -> tuple[dict[str, float], str, str]:
    if iso3 in FORMER_STATES:
        return FORMER_STATES[iso3], "former state, not split (rule 8)", "low"
    sys.path.insert(0, str(ROOT))
    from pipeline.origin import origin_mix
    m = origin_mix(iso3, destination=ISO3)
    if m and iso3 == "IDN":
        return m, "taxonomy/diaspora_overrides.csv NLD/IDN (Indo-Dutch, Moluccan)", "low"
    if m:
        return m, f"origin_mix({iso3})", "medium"
    if iso3 in FALLBACK:
        fb = FALLBACK[iso3]
        return {g: v / sum(fb.values()) for g, v in fb.items()}, f"fallback for {iso3} (no build yet)", "low"
    return {"unk.foreign_unspecified": 1.0}, f"no build for {iso3}", "low"


def labels() -> dict[str, str]:
    out = {}
    for f in ("cbs_85640NED_herkomstland.json", "cbs_85458NED_herkomstland.json"):
        out.update({x["Key"].strip(): x["Title"] for x in json.loads((RAW / f).read_text())["value"]})
    return out


def write_crosswalk() -> None:
    lab = labels()
    rows = []

    def add(src, label, mix, basis, conf, note):
        items = sorted(mix.items(), key=lambda x: -x[1])
        shares = [round(s, 8) for _, s in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        rows.extend([src, label, g, s, basis, conf, note] for (g, _), s in zip(items, shares))

    add("NL|1012600", "Herkomst Nederland", {MAJORITY: 1.0}, "residual", "medium", "brief section 5: majority residual")
    add("NL|2012659", "Onbekend herkomstland", {"unk.unspecified": 1.0}, "birthplace", "low", "rule 7")
    for code, iso in PC4_DIRECT.items():
        if iso:
            m, note, conf = mix_for(iso)
            add(f"NL|{code}", lab[code], m, "birthplace", conf, note)
    for rem, mem in MEMBERS.items():
        for code, iso in mem.items():
            m, note, conf = mix_for(iso)
            add(f"NL|{code}", lab[code], m, "birthplace", conf, note)
        add(f"NL|{rem}|rest", f"{lab[rem]}: countries not named in the municipal table", {REST_LEAF[rem]: 1.0},
            "birthplace", "low", "remainder, no source splits it (rule 7)")
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def _table(name: str, geo: str) -> pd.DataFrame:
    d = pd.DataFrame(json.loads((RAW / name).read_text()))
    d[geo] = d[geo].str.strip()
    return d.pivot_table(index=geo, columns="Herkomstland", values="Bevolking_1", aggfunc="sum").fillna(0)


def pc4_gemeente() -> pd.Series:
    with zipfile.ZipFile(RAW / "pc4" / "pc6hnr20260801_gwb.zip") as z:
        d = pd.read_csv(z.open("pc6hnr20260801_gwb.csv"), sep=";", dtype=str, usecols=["PC6", "Gemeente2026"])
    d["pc4"] = d.PC6.str[:4]
    c = d.groupby(["pc4", "Gemeente2026"]).size().rename("n").reset_index().sort_values("n")
    return c.groupby("pc4").Gemeente2026.last().map(lambda g: "GM" + g)


# ---------------------------------------------------------------- placement inside PC4 by buurt (city detail)
# CBS Kerncijfers wijken en buurten 2026 (86358NED): per buurt herkomst Nederland / Europa / buiten Europa.
# In CBS's herkomstland classification Turkey, the Caucasus and Central Asia are Asia ("buiten Europa"),
# unlike taxonomy/country_groups.csv, so each source category's fine column follows CBS's own grouping.
# Amsterdam (BBGA), Den Haag, Rotterdam and Utrecht (Swing viewers, sources/NLD/fetch_city.py) publish more
# herkomst groups by buurt; their buurten use the city's own columns.
FINE = RAW / "fine"
CITY = RAW / "city"
CONT = {"H008800": "EUR", "H008860": "AFR", "H008861": "AMO", "H008862": "ASI", "H007119": "CAR"}
DIRECT_CONT = {"IDN": "IDN", "MAR": "MAR", "SUR": "SUR", "TUR": "TUR", "BEL": "EUR", "DEU": "EUR", "POL": "EUR"}
MOE = {"POL", "BGR", "HUN", "ROU", "CSK"}          # Den Haag "Europa: MOE-landen" (certain members only)
GIPS = {"GRC", "ITA", "PRT", "ESP"}
EU_OTHER = {"BEL", "DEU", "FRA", "GBR"}            # certainly "Europa: overig"; other European codes -> EUR (any)


def code_info() -> pd.DataFrame:
    """Every adapter source code with its origin (ISO3 or '') and CBS group (NL, EUR, MAR, TUR, SUR, IDN,
    CAR, AFR, ASI, AMO, UNK)."""
    rows = [("NL|1012600", "", "NL"), ("NL|2012659", "", "UNK")]
    for code, iso in PC4_DIRECT.items():
        if iso:
            rows.append((f"NL|{code}", iso, DIRECT_CONT[iso]))
    for rem, mem in MEMBERS.items():
        for code, iso in mem.items():
            rows.append((f"NL|{code}", iso, CONT[rem]))
        rows.append((f"NL|{rem}|rest", "", CONT[rem]))
    return pd.DataFrame(rows, columns=["source_code", "iso", "cont"])


def fine_column(scheme: str, iso: str, cont: str) -> str:
    """The fine-table column that places a source category in a gemeente using `scheme`."""
    if cont == "UNK":
        return {"rot": "UNK", "utr": "UNK"}.get(scheme, "_T")
    if cont == "NL":
        return "NL"
    if scheme == "cbs":
        return "EUR" if cont == "EUR" else "NONEUR"
    if scheme == "ams":
        return {"EUR": "EUR", "MAR": "MAR", "TUR": "TUR", "SUR": "SUR", "AFR": "AFR", "ASI": "ASI", "IDN": "ASI",
                "AMO": "AMO", "CAR": "AMO"}[cont]
    if scheme == "dh":
        if cont == "EUR":
            return "MOE" if iso in MOE else "GIPS" if iso in GIPS else "EUOV" if iso in EU_OTHER else "EUR"
        return cont
    if scheme == "rot":
        if iso == "CPV":
            return "CPV"
        return cont
    if scheme == "utr":
        return {"EUR": "EUR", "MAR": "MAR", "TUR": "TUR", "SUR": "SURCAR", "CAR": "SURCAR"}.get(cont, "NONEURX")
    raise ValueError(scheme)


# city table columns -> (fine column, CBS three-way parent used where a buurt has no city row)
CITY_COLS = {
    "ams": {"BEVMIGGEEN": "NL", "BEVMIGEUROP": "EUR", "BEVMIGMAROK": "MAR", "BEVMIGTURK": "TUR", "BEVMIGSUR": "SUR",
            "BEVMIGOVAFRIKA": "AFR", "BEVMIGOVAZIE": "ASI", "BEVMIGOVAMEROCE": "AMO"},
    "dh": {"Nederland": "NL", "Europa: MOE-landen": "MOE", "Europa: GIPS-landen": "GIPS", "Europa: overig": "EUOV",
           "Turkije": "TUR", "Marokko": "MAR", "Suriname": "SUR", "Nederlandse Cariben": "CAR", "Indonesië": "IDN",
           "Afrika: overig": "AFR", "Azië: overig": "ASI", "Amerika en Oceanië": "AMO"},
    "rot": {"Nederland": "NL", "Europa (excl NL, incl Rusland)": "EUR", "Buiten Europa: Turkije": "TUR",
            "Buiten Europa: Marokko": "MAR", "Buiten Europa: Suriname": "SUR", "Buiten Europa: Nederlandse Cariben": "CAR",
            "Buiten Europa: Kaapverdië": "CPV", "Buiten Europa: Indonesië": "IDN", "Overig: Afrika": "AFR",
            "Overig: Azië": "ASI", "Overig: Amerika en Oceanië": "AMO", "Onbekend": "UNK"},
    "utr": {"Nederland": "NL", "Marokko": "MAR", "Turkije": "TUR", "Suriname/Nederlandse Cariben": "SURCAR",
            "Europa (excl. Nederland)": "EUR", "buiten Europa": "NONEURX", "onbekend": "UNK"},
}
PARENT3 = {"NL": "NL", "EUR": "EUR", "MOE": "EUR", "GIPS": "EUR", "EUOV": "EUR", "UNK": "_T"}
CITY_GM = {"ams": "GM0363", "dh": "GM0518", "rot": "GM0599", "utr": "GM0344"}
CITY_FILE = {"dh": "denhaag", "rot": "rotterdam", "utr": "utrecht"}
# Den Haag buurt names that differ from CBS's spelling
DH_NAMES = {"05 v Stolkpark/Schev Bosjes": "Van Stolkpark en Scheveningse Bosjes", "79 v Hoytemastraat eo": "Van Hoytemastraat e.o.",
            "83 Eykenduynen": "Eykenduinen", "85 Kerketuinen/Zichtenburg": "Kerketuinen en Zichtenburg",
            "87 Venen/Oorden/Raden": "Venen, Oorden en Raden", "92 Bohemen/Meer en Bos": "Bohemen en Meer en Bos",
            "96 Zijden/Steden/Zichten": "Zijden, Steden en Zichten", "97 Kraayenstein & Vroondaal": "Kraayenstein en Vroondaal"}


def _norm(s: str) -> str:
    import re
    import unicodedata
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", re.sub(r"^\d+\s+", "", s))


def kwb_buurten() -> pd.DataFrame:
    kw = pd.concat([pd.DataFrame(json.loads((CITY / f"kwb2026_page{i}.json").read_text())["value"]) for i in (1, 2)])
    kw["code"] = kw.WijkenEnBuurten.str.strip()
    kw = kw[kw.SoortRegio_2.str.strip() == "Buurt"]
    kw = kw.rename(columns={"AantalInwoners_5": "_T", "Nederland_18": "NL", "EuropaExclusiefNederland_19": "EUR",
                            "BuitenEuropa_20": "NONEUR"})
    kw["gm"] = "GM" + kw.code.str[2:6]
    return kw[["code", "gm", "_T", "NL", "EUR", "NONEUR"]].fillna(0).set_index("code")


def _swing_number(v) -> float:
    if v is None or (isinstance(v, float) and np.isnan(v)) or str(v).strip() == "":
        return 0.0
    v = str(v).strip()
    if v in (".", "x"):
        return 2.0                     # suppressed small value
    return float(v.replace(".", "").replace(",", "."))


def city_table(city: str, names: pd.Series) -> pd.DataFrame:
    """A city's herkomst table by CBS buurt code (columns = fine columns)."""
    if city == "ams":
        d = pd.read_csv(FINE / "ams_bbga_bevmig_2024_2026.csv.gz")
        d = d[d.jaar == 2026].pivot_table(index="gebiedsCode", columns="variabele", values="waarde")
        d.index = "BU0363" + d.index.astype(str)
        d = d[d.index.isin(names.index)]
    else:
        d = pd.read_csv(FINE / f"{CITY_FILE[city]}_herkomst_buurt.csv.gz", dtype=str)
        d = d[d.buurt != "#title"]
        if city == "utr":
            d.index = "BU0344" + d.code.str.replace("buurt_", "", regex=False)
        else:
            nm = names[names.index.str.startswith(CITY_GM[city].replace("GM", "BU"))]
            lookup = dict(zip(nm.map(_norm), nm.index))
            key = d.buurt.map(lambda x: DH_NAMES.get(x, x) if city == "dh" else x).map(_norm)
            d.index = key.map(lookup)
        d = d[d.index.notna() & d.index.isin(names.index)]
        d = d.drop(columns=["buurt", "code"]).map(_swing_number)
    cols = CITY_COLS[city]
    return d[[c for c in cols if c in d.columns]].rename(columns=cols).astype(float)


def fine_table() -> tuple[pd.DataFrame, dict]:
    """Long fine table (code = CBS buurt, gm, col, F) with each buurt's scheme, and diagnostics."""
    kw = kwb_buurten()
    import glob
    import gzip
    nm = {}
    for f in sorted(glob.glob(str(CITY / "buurten2026" / "p*.json.gz"))):
        for x in json.load(gzip.open(f))["features"]:
            nm[x["properties"]["bu_code"]] = x["properties"]["bu_naam"]
    names = pd.Series(nm).reindex(kw.index).fillna("")
    kw["scheme"] = "cbs"
    out, info = [], {}
    base = kw[["gm", "_T", "NL", "EUR", "NONEUR"]].reset_index().melt(id_vars=["code", "gm"], var_name="col", value_name="F")
    for city, gm in CITY_GM.items():
        t = city_table(city, names)
        inn = kw.gm == gm
        kw.loc[inn, "scheme"] = city
        ct = t.sum()
        # buurten of the city without a city row: CBS three-way numbers split by the city's mix in each
        miss = kw.index[inn & ~kw.index.isin(t.index) & (kw["_T"] > 0)]
        if len(miss):
            par = {c: PARENT3.get(c, "NONEUR") for c in t.columns}
            ptot = {p: sum(ct[c] for c in t.columns if par[c] == p) for p in set(par.values())}
            fill = pd.DataFrame({c: kw.loc[miss, par[c]] * (ct[c] / ptot[par[c]] if ptot[par[c]] > 0 else 0)
                                 for c in t.columns if par[c] != "_T"}, index=miss)
            t = pd.concat([t, fill]).fillna(0)
        info[f"{city}_buurten_city_table"] = int(len(t) - len(miss))
        info[f"{city}_buurten_filled_from_cbs"] = int(len(miss))
        info[f"{city}_pop_city_table_vs_cbs"] = [round(float(ct.sum())), round(float(kw.loc[inn, "_T"].sum()))]
        t["_T"] = kw.loc[t.index, "_T"]
        lt = t.rename_axis("code").reset_index().melt(id_vars="code", var_name="col", value_name="F")
        lt["gm"] = gm
        base = base[base.gm != gm]
        out.append(lt)
    long = pd.concat([base] + out, ignore_index=True)
    long = long[long.F > 0]
    return long, kw["scheme"].to_dict(), info


def fine_placement(long_counts: pd.DataFrame, gem_pc4: pd.Series, xw: pd.DataFrame):
    """fine_labels (buurt per WorldPop cell) and fine_counts (buurt x leaf weights) for refine_fine.

    w[b, g] = sum over source categories c of N_G[c] x(g|c) F[b, k(c)] / F[G, k(c)], where N_G[c] is the adapter's
    count of category c in the buurt's gemeente G (PC4s by majority gemeente), x the crosswalk and k(c) the
    fine column of c in G's scheme. refine_fine normalises per (PC4, leaf), so only relative weights matter."""
    from pipeline import cells as C
    F, scheme, info = fine_table()
    ci = code_info()
    n = long_counts.assign(gm=long_counts.unit.map(gem_pc4)).groupby(["gm", "source_code"], as_index=False).n.sum()
    n = n.merge(ci, on="source_code")
    gm_scheme = {gm: c for c, gm in CITY_GM.items()}
    n["col"] = [fine_column(gm_scheme.get(g, "cbs"), i, k) for g, i, k in zip(n.gm, n.iso, n.cont)]
    FG = F.groupby(["gm", "col"]).F.sum()
    has = pd.Series(list(zip(n.gm, n.col))).map(lambda k: FG.get(k, 0) > 0).to_numpy()
    n.loc[~has, "col"] = "_T"                                    # column empty in the gemeente: by population
    info["pop_placed_by_total"] = float(n.loc[n.col == "_T", "n"].sum())
    # leaf share per (gemeente, column), scaled to people per fine-table person
    m = n.merge(xw[["source_code", "group_id", "share"]], on="source_code")
    m["v"] = m.n * m.share
    s = m.groupby(["gm", "col", "group_id"], as_index=False).v.sum()
    s["v"] = s.v / s.set_index(["gm", "col"]).index.map(FG).to_numpy()
    w = F.merge(s, on=["gm", "col"])
    w["count"] = w.F * w.v
    w = w.groupby(["code", "group_id"], as_index=False)["count"].sum()
    # labels
    feats = []
    import glob
    import gzip
    for f in sorted(glob.glob(str(CITY / "buurten2026" / "p*.json.gz"))):
        feats += json.load(gzip.open(f))["features"]
    geo = gpd.GeoDataFrame.from_features(feats, crs=4326)
    geo = geo[geo.bu_code.isin(set(w.code))].reset_index(drop=True)
    geo["geometry"] = geo.geometry.force_2d().make_valid()
    geo["sub"] = np.arange(1, len(geo) + 1)
    cells = C.load_cells(ISO3)
    lab = C.rasterize_labels(cells, geo.geometry, geo["sub"].to_numpy())
    sub = dict(zip(geo.bu_code, geo["sub"]))
    w["sub"] = w.code.map(sub)
    w = w[w["sub"].notna() & (w["count"] > 0)]
    w["sub"] = w["sub"].astype(np.int64)
    info["fine_buurten"] = int(len(geo))
    info["fine_buurten_with_cells"] = int((np.bincount(lab, minlength=len(geo) + 1)[1:] > 0).sum())
    info["cells_without_buurt_pop"] = float(cells.pop[lab == 0].sum())
    info["fine_rows"] = int(len(w))
    from pipeline.paths import interim
    geo[["sub", "bu_code", "bu_naam", "gm_code"]].to_parquet(interim(ISO3) / "fine_subs.parquet", index=False)
    return lab, w[["sub", "group_id", "count"]].reset_index(drop=True), info


def run():
    from pipeline.build import AdapterResult
    pc = _table("cbs_85640NED_2025.json", "Postcode")
    pc = pc[pc.index.str.match(r"^PC\d{4}$") & (pc.index != "PC0999")]
    pc.index = pc.index.str[2:]
    gm = _table("cbs_85458NED_2025.json", "RegioS")
    gem = pc4_gemeente().reindex(pc.index)
    gem = gem.where(gem.isin(gm.index), "NL01")   # municipality merged after 2025: national detail
    rows = []
    for code in PC4_DIRECT:
        rows.append(pd.DataFrame({"unit": pc.index, "source_code": f"NL|{code}", "n": pc[code].to_numpy()}))
    # Municipal shares within each remainder
    gm_rem = {"H008800": gm["H007933"] - gm[["H008552", "H008592", "H008718"]].sum(axis=1),
              "H008860": gm["H008860"], "H008861": gm["H008861"], "H008862": gm["H008862"], "H007119": gm["H007119"]}
    for rem, mem in MEMBERS.items():
        tot = gm_rem[rem]
        named = gm[list(mem)].clip(lower=0)
        f = (tot / named.sum(axis=1).replace(0, np.nan)).clip(upper=1).fillna(1)
        named = named.mul(f, axis=0)   # named countries cannot exceed their remainder (rounding)
        sh = named.div(tot.replace(0, np.nan), axis=0)
        sh[f"{rem}|rest"] = (1 - sh.sum(axis=1)).clip(lower=0)
        sh = sh.fillna(0)
        sh.loc[tot <= 0, f"{rem}|rest"] = 1.0
        s = sh.reindex(gem.to_numpy()).to_numpy()
        n = pc[rem].to_numpy()[:, None] * s
        for j, c in enumerate(sh.columns):
            rows.append(pd.DataFrame({"unit": pc.index, "source_code": f"NL|{c}", "n": n[:, j]}))
    long = pd.concat(rows, ignore_index=True)
    long = long[long.n > 0]
    xw = crosswalk()
    m = long.merge(xw[["source_code", "group_id", "share", "basis", "confidence"]], on="source_code", how="left")
    if m.group_id.isna().any():
        raise ValueError(f"crosswalk.csv lacks {m[m.group_id.isna()].source_code.unique()}")
    m["count"] = m.n * m.share
    counts = m.groupby(["unit", "group_id"], as_index=False).agg(count=("count", "sum"), basis=("basis", "first"),
                                                                  confidence=("confidence", "first"))
    counts = counts.rename(columns={"unit": "unit_id"})
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    units = gpd.read_file(RAW / "pc4" / "cbs_pc4_2025_v1.gpkg", columns=["postcode"]).to_crs(4326)
    units = units.rename(columns={"postcode": "unit_id"})
    units["unit_id"] = units.unit_id.astype(str).str.zfill(4)
    units["name"] = units.unit_id
    units["admin_level"] = 5
    units["source_pop"] = units.unit_id.map(pc["T001040"]).fillna(0)
    units["rescale_group"] = units.unit_id.map(gem).fillna("none")
    meta = {"sources": ["CBS 85640NED herkomstland per PC4 1.1.2025", "CBS 85458NED herkomstland per gemeente 1.1.2025",
                        "CBS PC4 2025 v1 geometry", "CBS pc6hnr 2026"],
            "unit_level": "PC4 postcode", "mix_level": "gemeente for remainder categories",
            "units": int(len(pc)), "unmatched_units": sorted(set(pc.index) - set(units.unit_id)),
            "population": float(pc["T001040"].sum())}
    lab, fc, finfo = fine_placement(long, pc4_gemeente().reindex(pc.index), xw)
    meta["fine_level"] = "CBS buurt 2026 (86358NED herkomst NL / Europe / outside Europe); Amsterdam BBGA, Den Haag, Rotterdam, Utrecht city herkomst tables by buurt"
    meta["fine_info"] = finfo
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]], meta=meta,
                         fine_labels=lab, fine_counts=fc)


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
