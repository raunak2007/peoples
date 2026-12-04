"""Ghana: 2021 Population and Housing Census (PHC 2021), ethnicity and nationality by district, Tier 2.

Source: Ghana Statistical Service, PHC 2021 StatsBank (PxWeb), tables Population/ethnic_table.px (major ethnic
group of Ghanaians: Akan, Ga-Dangme, Ewe, Guan, Gurma, Mole-Dagbani, Grusi, Mande, other) and
Population/nationality_table.px (Ghanaian by birth / dual / naturalised; Cote d'Ivoire, Nigeria, Togo, Liberia,
Burkina Faso, Sierra Leone, Gambia, other ECOWAS, other Africa, America, Asia, Europe, Oceania, stateless),
all ages, both sexes, for the 261 districts (data/raw/gha/fine/, downloaded for the city-detail audit 2).

Units: the 260 geoBoundaries ADM2 districts. Census districts match by name (a hand table for 22 spellings);
Guan District (created 2021 out of Biakoye) has no polygon and is counted with Biakoye. Sub-metro rows
(AMA-, KMA-, TMA- ...) are left out: they sum to their metropolis, which has one polygon.

Counts per district: Ghanaians (by birth or dual nationality, the population asked the ethnicity question) by
major group, using the same codes and crosswalk rows as the earlier DHS adapter (codes 1-8, 96 other);
naturalised Ghanaians (no ethnicity asked) -> unk.unspecified (resolved to the district's stated composition,
D-033); foreign nationals by nationality -> the origin country's ethnic mix (pipeline.origin.origin_mix), the
residual nationality groups (other ECOWAS, other Africa, America, Asia, Europe, Oceania) by the UN DESA 2024
migrant stock in Ghana of the countries in each group (pipeline.migrants). Counts are the census mix of each
district times its 2025 grid population.

Codes with several leaves (Akan sub-groups, Mole-Dagbani, Gurma, Grusi, Mande, Ga-Dangme) are split inside each
district as the DHS adapter did (sources/_dhs/dhs_regional.py, step 6): crosswalk share x the share of the leaf's
GREG homeland population in the district (90%) and the district's share of population (10%), or restricted to
named regions ("within:"), with IPF so that each leaf's national total equals its crosswalk share of the code.
Inside each district people are placed by GREG homelands (pipeline.model_tier4.model_regions, D-020).

The DHS 2022 survey (data/raw/dhs/gha/, DHS terms: aggregated results only) is no longer read: the census
gives the same eight groupings for every district.
"""
from __future__ import annotations

import csv
import importlib.util
import re
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "gha"
FINE = RAW / "fine"
ISO3 = "GHA"
SOURCE_ID = "GHA_PHC2021"
YEAR = 2021
if "dhs_regional" not in sys.modules:
    _spec = importlib.util.spec_from_file_location("dhs_regional", HERE.parent / "_dhs" / "dhs_regional.py")
    sys.modules["dhs_regional"] = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(sys.modules["dhs_regional"])
D = sys.modules["dhs_regional"]

REGIONS = ["Western", "Central", "Greater Accra", "Volta", "Eastern", "Ashanti", "Western North", "Ahafo", "Bono",
           "Bono East", "Oti", "Northern", "Savannah", "North East", "Upper East", "Upper West"]
ETHNIC_CODE = {"Akan": "1", "Ga-Dangme": "2", "Ewe": "3", "Guan": "4", "Mole-Dagbani": "5", "Grusi": "6", "Gurma": "7",
               "Mande": "8", "Others": "96"}
NATIONALITY = {"Ghanaian by naturalisation": "99", "Cote d'Ivoire": "F|CIV", "Nigeria": "F|NGA", "Togo": "F|TGO",
               "Liberia": "F|LBR", "Burkina Faso": "F|BFA", "Sierra Leone": "F|SLE", "Gambia": "F|GMB",
               "Other ECOWAS Countries": "F|ECOWAS_OTHER", "Africa, other than ECOWAS": "F|AFRICA_OTHER",
               "America (North, South/Caribbean)": "F|AMERICAS", "Asia": "F|ASIA", "Europe": "F|EUROPE",
               "Oceania": "F|OCEANIA", "Stateless": "F|STATELESS"}
ECOWAS = {"BEN", "BFA", "CIV", "CPV", "GHA", "GIN", "GMB", "GNB", "LBR", "MLI", "NER", "NGA", "SEN", "SLE", "TGO"}
RESIDUAL = {"F|ECOWAS_OTHER": ("ECOWAS", ECOWAS - {"CIV", "NGA", "TGO", "LBR", "BFA", "SLE", "GMB", "GHA"}),
            "F|AFRICA_OTHER": ("Africa", None), "F|AMERICAS": ("Americas", None), "F|ASIA": ("Asia", None),
            "F|EUROPE": ("Europe", None), "F|OCEANIA": ("Oceania", None)}
# census district name -> geoBoundaries ADM2 shapeName, where normalised names differ
NAMES = {"Cape Cape Metropolitan Area (CCMA)": "Cape Coast Metropolitan", "Mfantsiman Municipal": "Mfantseman Municipal",
         "Twifo Heman Lower Denkyira": "Twifo Hemang Lower Denkyira", "Twifo Ati Morkwa": "Twifo Atti-morkwa",
         "Adentan Municipal": "Adenta Municipal", "Okaikoi North Municipal": "Okaikwei North Municipal",
         "Agortime-Ziope": "Agotime Ziope", "Asene Manso Akroso": "Asene Akroso Manso",
         "Akwapim South Municipal": "Akwapem South", "Akwapim North Municipal": "Akwapem North",
         "Denkyembuor": "Denkyembour", "Akyemansa": "Akyem Mansa", "Lower Manya Krobo Municipal": "Lower Manya",
         "Upper Manya Krobo": "Upper Manya", "Akrofuom": "Adansi Akrofuom", "Bosomtwi": "Bosomtwe",
         "Sekyere Afram Plains": "Sekyere Afram Plains North", "Dormaa Central Municipal": "Dormaa Municipal",
         "Guan": "Biakoye", "Sagnarigu Municipal": "Sagnerigu", "Kasena Nankana Municipal": "Kasena Nankana East",
         "Bolgatanga East": "Bolga  East"}


def _norm(s: str) -> str:
    s = re.sub(r"\(.*?\)", "", s.lower())
    for w in ("municipal", "metropolitan", "metropolis", "district", "area", "assembly"):
        s = s.replace(w, " ")
    return re.sub(r"[^a-z]", "", s)


def districts(areas: list[str], adm2: gpd.GeoDataFrame) -> dict[str, str]:
    """Census district row name -> ADM2 shapeID (regions, Ghana and sub-metro rows excluded)."""
    acr = {m.group(1) for a in areas for m in [re.search(r"\(([A-Z]+)\)", a)] if m}
    rows = [a for a in areas if a not in REGIONS and a != "Ghana" and not any(a.startswith(x + "-") for x in acr)]
    by_norm = {_norm(n): i for n, i in zip(adm2.shapeName, adm2.shapeID)}
    by_name = dict(zip(adm2.shapeName, adm2.shapeID))
    out = {}
    for a in rows:
        sid = by_name.get(NAMES[a]) if a in NAMES else by_norm.get(_norm(a))
        if sid is None:
            raise ValueError(f"no ADM2 polygon for census district {a!r}")
        out[a] = sid
    if len(out) != 261 or len(set(out.values())) != 260:
        raise ValueError(f"expected 261 census districts on 260 polygons, got {len(out)} on {len(set(out.values()))}")
    return out


def _table(name: str, dim: str) -> pd.DataFrame:
    t = pd.read_csv(FINE / name)
    return t.pivot_table(index="Geographic_Area", columns=dim, values="All ages", aggfunc="sum").fillna(0)


def write_crosswalk() -> None:
    """Keep the ethnic rows (codes 1-8, 96, hand-written) and regenerate the nationality rows."""
    sys.path.insert(0, str(ROOT))
    from pipeline.migrants import stock
    from pipeline.origin import origin_mix
    xw = pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False)
    keep = xw[~xw.source_code.str.startswith("F|") & (xw.source_code != "99")]
    rows = keep.values.tolist()

    def add(src, label, mix, basis, conf, note):
        items = sorted(((g, s) for g, s in mix.items() if s > 0), key=lambda x: -x[1])
        tot = sum(s for _, s in items)
        shares = [round(s / tot, 8) for _, s in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        rows.extend([src, label, g, s, basis, conf, note] for (g, _), s in zip(items, shares))

    add("99", "Ghanaian by naturalisation (ethnicity not asked)", {"unk.unspecified": 1.0}, "residual", "low",
        "no ethnicity question; resolved to the district's composition (D-033)")
    groups = pd.read_csv(ROOT / "taxonomy" / "country_groups.csv", dtype=str, keep_default_na=False).set_index("iso3")
    st = stock().get(ISO3, {})
    for label, code in NATIONALITY.items():
        if not code.startswith("F|"):
            continue
        if code == "F|STATELESS":
            add(code, label, {"unk.foreign_unspecified": 1.0}, "citizenship", "low", "rule 7")
        elif code in RESIDUAL:
            cont, members = RESIDUAL[code]
            mem = members or {i for i in groups.index if groups.at[i, "continent"] == cont and i not in ECOWAS}
            mix, used = {}, []
            for o in sorted(mem):
                v = st.get(o, 0.0)
                m = origin_mix(o, destination=ISO3) if v > 0 else None
                if not m:
                    continue
                used.append((o, v))
                for g, s in m.items():
                    mix[g] = mix.get(g, 0.0) + v * s
            if not mix:
                mix = {"unk.foreign_unspecified": 1.0}
            top = ", ".join(f"{o} {v:.0f}" for o, v in sorted(used, key=lambda x: -x[1])[:8])
            add(code, label, mix, "citizenship", "low", f"origin mixes weighted by UN DESA 2024 migrant stock in Ghana ({top})")
        else:
            iso = code[2:]
            m = origin_mix(iso, destination=ISO3)
            add(code, label, m or {"unk.foreign_unspecified": 1.0}, "citizenship", "medium" if m else "low", f"origin_mix({iso})")
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    xw = pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False)
    xw["share"] = xw.share.astype(float)
    return xw


def codes_to_leaves(X: pd.DataFrame, xw: pd.DataFrame, units: gpd.GeoDataFrame, gpop: pd.Series, H: pd.DataFrame) -> pd.DataFrame:
    """District x code people -> (unit_id, group_id, count); multi-leaf ethnic codes as in dhs_regional.build step 6."""
    rows = []
    p = gpop.reindex(X.index).to_numpy()
    p = p / p.sum()
    adm = units.set_index("unit_id").adm1.reindex(X.index).fillna("")
    for code, d in xw.groupby("source_code"):
        if code not in X.columns:
            continue
        col = X[code].to_numpy()
        if len(d) == 1 or not code.isdigit():
            for g, sh in zip(d.group_id, d.share):
                rows.append(pd.DataFrame({"unit_id": X.index, "group_id": g, "count": col * sh}))
            continue
        W = []
        for g, sh, note in zip(d.group_id, d.share, d.note):
            h = H[g].reindex(X.index).fillna(0).to_numpy() if g in H.columns else np.zeros(len(X))
            if "within:" in note:
                allowed = {x.strip() for x in note.split("within:", 1)[1].split(";")[0].split("|")}
                h = p * np.array([v in allowed for v in adm])
            h = h / h.sum() if h.sum() > 0 else p
            W.append(sh * (D.HOMELAND_WEIGHT * h + (1 - D.HOMELAND_WEIGHT) * p))
        W = np.array(W)
        zero = W.sum(0) <= 0
        W[:, zero] = d.share.to_numpy()[:, None]
        A = D.ipf_codes(pd.DataFrame((W / W.sum(0)[None, :] * col[None, :]).T),
                        pd.Series(d.share.to_numpy() * col.sum()), iters=300).to_numpy().T
        for g, w in zip(d.group_id, A):
            rows.append(pd.DataFrame({"unit_id": X.index, "group_id": g, "count": w}))
    c = pd.concat(rows, ignore_index=True)
    return c[c["count"] > 0].groupby(["unit_id", "group_id"], as_index=False)["count"].sum()


def run():
    from pipeline.model_tier4 import model_regions
    adm2 = D.admin(ISO3, 2)
    adm1 = D.admin(ISO3, 1)
    eth = _table("phc2021_ethnic_district.csv", "Ethnicity")
    nat = _table("phc2021_nationality_district.csv", "Nationality")
    dmap = districts(list(pd.read_csv(FINE / "phc2021_ethnic_district.csv").Geographic_Area.unique()), adm2)
    key = pd.Series(dmap)
    X = pd.concat([eth.loc[list(dmap), list(ETHNIC_CODE)].rename(columns=ETHNIC_CODE),
                   nat.loc[list(dmap), list(NATIONALITY)].rename(columns=NATIONALITY)], axis=1)
    census_pop = nat.loc[list(dmap), "Total"].groupby(key).sum()
    X = X.groupby(key).sum()                                  # Guan District counted with Biakoye
    units = adm2[adm2.shapeID.isin(X.index)].rename(columns={"shapeID": "unit_id", "shapeName": "name"}).reset_index(drop=True)
    rp = gpd.GeoDataFrame(units[["unit_id"]], geometry=units.geometry.representative_point(), crs=4326)
    units["adm1"] = D._assign(rp, adm1, "shapeName").to_numpy()
    units["admin_level"] = 2
    xw = crosswalk()
    miss = sorted(set(X.columns) - set(xw.source_code))
    if miss:
        raise ValueError(f"crosswalk.csv lacks {miss}; run python3 sources/GHA/adapter.py crosswalk")
    multi = xw[xw.source_code.str.isdigit()].groupby("source_code").group_id.nunique()
    leaves = set(xw[xw.source_code.isin(multi.index[multi > 1])].group_id)
    gpop, H = D.grid_and_homelands(ISO3, units, leaves)
    X = X.reindex(units.unit_id).fillna(0.0)
    tot = X.sum(axis=1)
    X = X.mul((gpop.reindex(X.index) / tot.where(tot > 0)).fillna(0).to_numpy(), axis=0)   # census mix x grid population
    counts = codes_to_leaves(X, xw, units, gpop, H)
    bas = xw.groupby("group_id").basis.first().to_dict()
    conf = xw.groupby("group_id").confidence.first().to_dict()
    counts["basis"] = counts.group_id.map(bas).fillna("self_id")
    counts["confidence"] = counts.group_id.map(conf).fillna("medium")
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    units["source_pop"] = units.unit_id.map(census_pop).fillna(0).to_numpy()
    res = model_regions(ISO3, units[["unit_id", "name", "admin_level", "source_pop", "geometry"]], counts)
    res.meta.update({
        "sources": ["GSS PHC 2021 StatsBank ethnic_table.px and nationality_table.px (districts, all ages)",
                    "geoBoundaries GHA ADM1/ADM2", "UN DESA International Migrant Stock 2024 (residual nationality groups)"],
        "unit_level": "district (260 geoBoundaries ADM2; census 261, Guan counted with Biakoye)",
        "census_population": float(census_pop.sum()),
        "census_national_shares_ghanaians": {k: round(float(eth.loc["Ghana", k] / eth.loc["Ghana", "Total"]), 5) for k in ETHNIC_CODE},
        "foreign_nationals": float(nat.loc["Ghana", "Outside Ghana"]),
        "placement": "census district totals; placement inside each district from GREG homelands (D-020)"})
    return res


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
