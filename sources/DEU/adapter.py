"""Germany: Zensus 2022 (reference 15 May 2022) citizenship, 1 km grid counts placed at 100 m, Tier 3.

Sources (Destatis Gitterdaten, dl-de/by-2-0), both on the INSPIRE 1 km grid (EPSG:3035):
- Staatsangehörigkeit (Gruppen): Germany, EU27, other Europe, rest of world, other/stateless.
- Staatsangehörigkeit nach ausgewählten Ländern: 12 countries (BA, GR, IT, KZ, HR, NL, AT, PL,
  RO, RU, TR, UA).
Per cell: German citizens -> the residual majority leaf (brief section 5); each named country ->
its ethnic mix (pipeline.origin.origin_mix); the remainder of each group (EU27 minus the 7 named EU
countries, other Europe minus BA/RU/TR/UA, rest of world minus KZ) is split nationally by
Eurostat migr_pop1ctz (citizenship, DE, 1 Jan 2022), then mapped by origin. "Sonstige"
(stateless, unknown) -> unk.foreign_unspecified.

Cells under 50 people take the composition of their 10 km cell (the grid's secrecy procedure sets
small values to zero, which would otherwise turn tiny cells wholly German or wholly foreign).
Placement (Dec 2026, fine_placement): each km's category counts are split over the km's 100 m
cells by that category's 100 m values (the 100 m grid keeps 98-99.7% of foreign citizens, see
docs/reports/city_detail/audit.md 3.3); 100 m cells under 20 people are pooled per km. The km counts,
and so the national totals, are those of the 1 km build.
Citizenship (not birthplace) is used, so Aussiedler/Spätaussiedler (German citizens) are already
in the German residual and need no diaspora override; naturalised Germans of Turkish, Polish,
etc. origin are also in the residual (second generation invisible).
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
RAW = ROOT / "data" / "raw" / "deu"
ISO3 = "DEU"
SOURCE_ID = "DEU"
YEAR = 2022
MAJORITY = "nwe.german_people"
SMALL = 50
REST_MIN = 0.001
TINY = 0.1
FINE = True        # place dots inside each km by the 100 m grid (fine_placement); False = 1 km only
SMALL100 = 20      # 100 m cells with fewer people are pooled into the rest of their 1 km cell
ROUND100 = 1.0     # 100 m leaf weights under one person: systematic rounding per (10 km cell, leaf)

NAMED = {"Bosn_u_Herzegowina": "BIH", "Griechenland": "GRC", "Italien": "ITA", "Kasachstan": "KAZ",
         "Kroatien": "HRV", "Niederlande": "NLD", "Oesterreich": "AUT", "Polen": "POL", "Rumaenien": "ROU",
         "Russ_Foederation": "RUS", "Tuerkei": "TUR", "Ukraine": "UKR"}
GROUP_OF_NAMED = {"EU27_Land": ["Griechenland", "Italien", "Kroatien", "Niederlande", "Oesterreich", "Polen", "Rumaenien"],
                  "Sonstiges_Europa": ["Bosn_u_Herzegowina", "Russ_Foederation", "Tuerkei", "Ukraine"],
                  "Sonstige_Welt": ["Kasachstan"]}
EU = ["BE", "BG", "CZ", "DK", "EE", "IE", "EL", "ES", "FR", "HR", "IT", "CY", "LV", "LT", "LU", "HU", "MT", "NL",
      "AT", "PL", "PT", "RO", "SI", "SK", "FI", "SE"]
EUROPE_NON_EU = ["IS", "LI", "NO", "CH", "UK", "BA", "ME", "MD", "MK", "AL", "RS", "TR", "UA", "XK", "AD", "BY",
                 "VA", "MC", "RU", "SM", "RS_ME"]
NAMED_ISO2 = {"BA", "EL", "IT", "KZ", "HR", "NL", "AT", "PL", "RO", "RU", "TR", "UA"}
ISO2_FIX = {"EL": "GRC", "UK": "GBR", "XK": "XKX", "RS_ME": "SRB", "AN": "CUW"}
FALLBACK = {
    "CHN": {"eas.han.unspecified": 1.0},
    "RUS": {"eeu.russian": 1.0},
    "USA": {"edn.american": 1.0},
    "CAN": {"edn.canadian": 1.0},
    "BRA": {"mix.pardo_bra": 0.453, "edn.branco_bra": 0.435, "afd.afro_brazilian": 0.102},
    "PER": {"mix.mestizo_per": 0.602, "ind.quechua": 0.223, "edn.blanco_per": 0.059, "afd.afro_peruvian": 0.036, "ind.aymara": 0.024},
    "ECU": {"mix.mestizo_ecu": 0.775, "mix.montubio": 0.077, "ind.kichwa.unspecified": 0.077, "afd.afro_ecuadorian": 0.048, "edn.blanco_ecu": 0.022},
    "GTM": {"mix.ladino_gtm": 0.56, "ind.central_american_indigenous_unspecified": 0.437},
}


def iso2_to_iso3(c: str) -> str | None:
    if c in ISO2_FIX:
        return ISO2_FIX[c]
    import pycountry
    r = pycountry.countries.get(alpha_2=c)
    return r.alpha_3 if r else None


def mix_for(iso3: str) -> tuple[dict[str, float], str]:
    sys.path.insert(0, str(ROOT))
    from pipeline.origin import origin_mix
    m = origin_mix(iso3, destination=ISO3)
    if m:
        return m, f"origin_mix({iso3})"
    if iso3 in FALLBACK:
        fb = FALLBACK[iso3]
        return {g: v / sum(fb.values()) for g, v in fb.items()}, f"fallback for {iso3} (no build yet)"
    return {"unk.foreign_unspecified": 1.0}, f"no build for {iso3}"


def eurostat_citizens() -> dict[str, float]:
    d = json.loads((RAW / "eurostat_migr_pop1ctz_DE_2022.json").read_text())
    idx = d["dimension"]["citizen"]["category"]["index"]
    return {k: float(d["value"].get(str(i), 0) or 0) for k, i in idx.items()}


def remainder_mix(group: str) -> tuple[dict[str, float], str]:
    n = eurostat_citizens()
    if group == "EU27_Land":
        keys = EU
    elif group == "Sonstiges_Europa":
        keys = EUROPE_NON_EU
    else:
        europe = set(EU) | set(EUROPE_NON_EU) | {"DE", "YT", "GG", "JE", "FO", "GI", "IM"}
        keys = [k for k in n if (len(k) == 2 or k == "RS_ME") and k not in europe]
    w = {k: n.get(k, 0) for k in keys if k not in NAMED_ISO2 and n.get(k, 0) > 0}
    tot = sum(w.values())
    out: dict[str, float] = {}
    unknown = 0.0
    for k, v in w.items():
        iso = iso2_to_iso3(k)
        if iso is None:
            unknown += v
            continue
        m, _ = mix_for(iso)
        for g, s in m.items():
            out[g] = out.get(g, 0) + v / tot * s
    if unknown:
        out["unk.foreign_unspecified"] = out.get("unk.foreign_unspecified", 0) + unknown / tot
    # Combined mixes of ~100 origins have ~1,000 groups; groups under REST_MIN of the remainder are
    # dropped and the rest renormalised (as pipeline.origin does per origin).
    out = {g: v for g, v in out.items() if v >= REST_MIN}
    tot2 = sum(out.values())
    out = {g: v / tot2 for g, v in out.items()}
    top = sorted(w.items(), key=lambda x: -x[1])[:6]
    return out, "Eurostat migr_pop1ctz DE 2022 split: " + ", ".join(f"{k} {v/tot:.2f}" for k, v in top)


def write_crosswalk() -> None:
    rows = []

    def add(src, label, mix, basis, conf, note):
        items = sorted(mix.items(), key=lambda x: -x[1])
        shares = [round(s, 8) for _, s in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        rows.extend([src, label, g, s, basis, conf, note] for (g, _), s in zip(items, shares))

    add("DE|Deutschland", "German citizens", {MAJORITY: 1.0}, "residual", "medium", "brief section 5: majority residual")
    for col, iso in NAMED.items():
        m, note = mix_for(iso)
        add(f"DE|{col}", col, m, "citizenship", "medium", note)
    for grp in GROUP_OF_NAMED:
        m, note = remainder_mix(grp)
        add(f"DE|{grp}|rest", f"{grp} other than the named countries", m, "citizenship", "low", note)
    add("DE|Sonstige", "Stateless, unknown or unclear citizenship", {"unk.foreign_unspecified": 1.0}, "citizenship", "low",
        "rule 7")
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def _grid(res: str) -> pd.DataFrame:
    x = RAW / "x"
    g = pd.read_csv(x / "sg" / f"Zensus2022_Staatsangehoerigkeit_Gruppen_{res}-Gitter.csv", sep=";", na_values=["–"]).fillna(0)
    c = pd.read_csv(x / "Staatsangehoerigkeit_nach_ausgewaehlten_Laendern" / f"Zensus2022_Staatsangehoerigkeit_nach_Laendern_{res}-Gitter.csv",
                    sep=";", na_values=["–"]).fillna(0)
    idc = g.columns[0]
    c = c.drop(columns=[c.columns[1], c.columns[2], "Insgesamt_Bevoelkerung", "Deutschland"])
    d = g.merge(c, on=idc, how="left").fillna(0).rename(columns={idc: "cell", g.columns[1]: "x", g.columns[2]: "y"})
    # Category table: German, 12 named countries, group remainders, other.
    out = pd.DataFrame({"cell": d.cell, "x": d.x, "y": d.y, "total": d.Insgesamt_Bevoelkerung})
    out["DE|Deutschland"] = d.Deutschland
    for grp, cols in GROUP_OF_NAMED.items():
        named = d[cols].sum(axis=1)
        # Perturbation can make the named countries exceed their group: keep the named counts.
        out[f"DE|{grp}|rest"] = (d[grp] - named).clip(lower=0)
        for col in cols:
            out[f"DE|{col}"] = d[col]
    out["DE|Sonstige"] = d.Sonstige
    return out


def km_table():
    """1 km cells (frame with cell, x, y, total, k10), the category list, and the people per cell and
    category (cells under SMALL people take their 10 km cell's composition)."""
    km = _grid("1km")
    tk = _grid("10km")
    cats = [c for c in km.columns if c.startswith("DE|")]
    # Shares per cell; small cells (and cells whose categories are all zero) use their 10 km cell.
    s = km[cats].to_numpy(float)
    rs = s.sum(axis=1, keepdims=True)
    km["k10"] = ("CRS3035RES10000mN" + ((km.y // 10000) * 10000).astype(int).astype(str) +
                 "E" + ((km.x // 10000) * 10000).astype(int).astype(str))
    t = tk.set_index("cell")[cats]
    t = t.div(t.sum(axis=1).replace(0, np.nan), axis=0)
    t10 = t.reindex(km.k10).to_numpy(float)
    own = np.divide(s, rs, out=np.zeros_like(s), where=rs > 0)
    use10 = ((km.total.to_numpy() < SMALL) | (rs[:, 0] <= 0)) & ~np.isnan(t10).any(axis=1)
    share = np.where(use10[:, None], t10, own)
    share = np.nan_to_num(share)
    # Cells with nothing at all: German
    share[share.sum(axis=1) == 0, cats.index("DE|Deutschland")] = 1.0
    n = share / share.sum(axis=1, keepdims=True) * km.total.to_numpy()[:, None]
    return km, cats, n, use10


def counts_and_units(kmt=None):
    """Counts per 1 km cell (polygons), rescaled per 10 km cell."""
    km, cats, n, use10 = kmt if kmt is not None else km_table()
    long = pd.DataFrame(n, columns=cats).assign(cell=km.cell.to_numpy(), k10=km.k10.to_numpy()).melt(
        id_vars=["cell", "k10"], var_name="source_code", value_name="n")
    long = long[long.n > 0]
    xw = crosswalk()[["source_code", "group_id", "share", "basis", "confidence"]]
    if set(long.source_code) - set(xw.source_code):
        raise ValueError(f"crosswalk.csv lacks {set(long.source_code) - set(xw.source_code)}")
    # Rows under TINY people are pooled per 10 km cell and group and given to the 10 km cell's most
    # populous 1 km cell (group totals exact; bounds memory).
    anchor = km.sort_values("total").groupby("k10").cell.last()
    agg = dict(count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
    big, small = [], []
    for _, part in long.groupby(long.k10.str[:22]):  # 100 km strips
        m = part.merge(xw, on="source_code")
        m["count"] = m.n * m.share
        m = m.groupby(["cell", "k10", "group_id"], as_index=False).agg(**agg)
        tiny = m["count"] < TINY
        big.append(m[~tiny].drop(columns="k10"))
        small.append(m[tiny].groupby(["k10", "group_id"], as_index=False).agg(**agg))
    sm = pd.concat(small, ignore_index=True).groupby(["k10", "group_id"], as_index=False).agg(**agg)
    sm["cell"] = sm.k10.map(anchor)
    pooled = float(sm["count"].sum())
    counts = pd.concat(big + [sm.drop(columns="k10")], ignore_index=True).groupby(["cell", "group_id"], as_index=False).agg(**agg)
    counts = counts.rename(columns={"cell": "unit_id"})
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    x0 = (km.x - 500).to_numpy(); y0 = (km.y - 500).to_numpy()
    geom = shapely.box(x0, y0, x0 + 1000, y0 + 1000)
    units = gpd.GeoDataFrame({"unit_id": km.cell, "name": km.cell, "admin_level": 9, "source_pop": km.total,
                              "rescale_group": km.k10}, geometry=geom, crs=3035).to_crs(4326)
    meta = {"sources": ["Zensus 2022 Staatsangehörigkeit (Gruppen) 1 km", "Zensus 2022 Staatsangehörigkeit nach ausgewählten Ländern 1 km",
                        "Eurostat migr_pop1ctz DE 2022"],
            "unit_level": "1 km INSPIRE grid cell", "mix_level": "1 km (10 km for cells < 50 people); remainder split national",
            "units": int(len(km)), "population": float(km.total.sum()),
            "cells_using_10km_mix": int(use10.sum()), "pooled_tiny_rows_pop": pooled, "pop_using_10km_mix": float(km.total[use10].sum())}
    return units, counts, meta


# ---------------------------------------------------------------- 100 m placement (Dec 2026)

def _grid100() -> pd.DataFrame:
    """The 100 m cells: integer centre x, y (EPSG:3035), total and the same categories as _grid."""
    x = RAW / "x"
    num = lambda c: c not in ("GITTER_ID_100m",)
    g = pd.read_csv(x / "sg" / "Zensus2022_Staatsangehoerigkeit_Gruppen_100m-Gitter.csv", sep=";", na_values=["–"],
                    usecols=num, dtype=np.float32).fillna(0)
    c = pd.read_csv(x / "Staatsangehoerigkeit_nach_ausgewaehlten_Laendern" / "Zensus2022_Staatsangehoerigkeit_nach_Laendern_100m-Gitter.csv",
                    sep=";", na_values=["–"], usecols=num, dtype=np.float32).fillna(0)
    c = c.drop(columns=["Insgesamt_Bevoelkerung", "Deutschland"])
    d = g.merge(c, on=["x_mp_100m", "y_mp_100m"], how="left").fillna(0)
    del g, c
    out = pd.DataFrame({"x": d.x_mp_100m.astype(np.int32), "y": d.y_mp_100m.astype(np.int32),
                        "total": d.Insgesamt_Bevoelkerung})
    out["DE|Deutschland"] = d.Deutschland
    for grp, cols in GROUP_OF_NAMED.items():
        out[f"DE|{grp}|rest"] = (d[grp] - d[cols].sum(axis=1)).clip(lower=0)
        for col in cols:
            out[f"DE|{col}"] = d[col]
    out["DE|Sonstige"] = d.Sonstige
    return out


def fine_placement(km: pd.DataFrame, cats: list[str], n_km: np.ndarray):
    """Zensus 2022 at 100 m, for placing dots inside each 1 km cell (pipeline.gridlabels,
    pipeline.build.refine_fine): each km's category counts are split over the km's 100 m cells in
    proportion to that category in the 100 m table, or to the cells' total population where the
    100 m table has none of it in the km; cells under SMALL100 people are pooled per km. Returns the
    sub-unit of every WorldPop cell and the sub-units' people by leaf (placement weights only)."""
    sys.path.insert(0, str(ROOT))
    from pipeline import cells as C
    from pipeline.gridlabels import grid_units, expand
    f = _grid100()
    F = f[cats].to_numpy(np.float32)
    T = f.total.to_numpy(np.float64)
    fx = f.x.to_numpy() - 50
    fy = f.y.to_numpy() - 50
    del f
    cells = C.load_cells(ISO3)
    lab, units, U_n, _, info = grid_units(cells, 3035, fx, fy, F, T, km.x.to_numpy() - 500, km.y.to_numpy() - 500,
                                          n_km, SMALL100)
    del cells, F
    k10 = km.k10.to_numpy()[units.ki.to_numpy()]
    fc = expand(U_n, cats, crosswalk(), block=pd.Series(k10).str[:24].to_numpy(), key=k10, below=ROUND100, as_str=False)
    fc["sub"] = units.label.to_numpy()[fc.unit.to_numpy()]
    info.update(fine_units=int(len(units)), fine_units_100m=int((units.fine >= 0).sum()), fine_rows=int(len(fc)))
    return lab, fc[["sub", "group_id", "count"]], info


def run():
    from pipeline.build import AdapterResult
    kmt = km_table()
    units, counts, meta = counts_and_units(kmt)
    res = AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                        units=units, meta=meta)
    if FINE:
        km, cats, n_km, _ = kmt
        res.fine_labels, res.fine_counts, finfo = fine_placement(km, cats, n_km)
        meta["fine"] = {"level": f"100 m INSPIRE cells with {SMALL100}+ people, rest of each 1 km cell",
                        "source": "Zensus 2022 Staatsangehörigkeit (Gruppen) and nach ausgewählten Ländern, 100 m", **finfo}
    return res


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
