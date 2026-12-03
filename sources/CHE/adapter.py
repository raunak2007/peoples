"""Switzerland: BFS STATPOP 2024 hectare grid (31 Dec 2024) by nationality group, Tier 3.

STATPOP hectares (100 m, LV95) give the permanent resident population by nationality group: Swiss
(BB11), EU/EFTA (BB13), other European (BB14), non-European (BB15), not stated (BB16). Values 1-3
are published as 3; they are read as 2 (their mean), and each canton's group totals are then taken
from BFS px-x-0103010000_101 (permanent residents 2024 by canton and nationality), so the published
rounding only moves people inside a canton. Within each canton and group, nationalities are split by
the same table (canton x 200 nationalities), each mapped to its ethnic mix
(pipeline.origin.origin_mix): Portuguese in Geneva and Vaud, Italians in Ticino, Germans in Zurich ...
Swiss nationals -> nwe.swiss (residual, brief section 5; the region_split overlay splits them by
language region). Nationality, not birthplace (owner, Dec 2026): naturalised Swiss are in the residual
and the second-generation overlay adds people with a migration background per origin.
Units: 1 km cells (LV95), rescaled to the WorldPop grid per 10 km cell; overlays work on them. Dots
are then placed inside each km by hectare (hectares with SMALL100+ people, the rest of the km pooled;
pipeline.gridlabels, pipeline.build.refine_fine).
"""
from __future__ import annotations

import csv
import json
import sys
import zipfile
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ISO3 = "CHE"
CC = "CH"
RAW = ROOT / "data" / "raw" / ISO3.lower()
STATPOP = RAW / "city" / "statpop2024.zip"
PX101 = RAW / "city" / "bfs_px101_2024_kanton_staatsangehoerigkeit.json"
SOURCE_ID = ISO3
YEAR = 2024
MAJORITY = "nwe.swiss"
SMALL100 = 20        # hectares with fewer people are pooled into the rest of their 1 km cell
REST_MIN = 0.0005
GROUPS = {"SWISS": "BB11", "EU_EFTA": "BB13", "EUR_OTH": "BB14", "NON_EUR": "BB15", "UNK": "BB16"}
GROUP_OF = {"eu_efta": "EU_EFTA", "europe_other": "EUR_OTH", "non_europe": "NON_EUR"}
LABEL = {"SWISS": "Swiss nationals", "EU_EFTA": "Nationals of an EU/EFTA state", "EUR_OTH": "Nationals of another European state",
         "NON_EUR": "Nationals of a non-European state", "UNK": "Nationality not stated or not assignable"}
DE_FIX = {"Türkiye": "TUR", "Vatikanstadt": "VAT", "Kosovo": "XKX", "Russland": "RUS", "Cabo Verde": "CPV",
          "Kongo (Brazzaville)": "COG", "Kongo (Kinshasa)": "COD", "Taiwan (Chinesisches Taipei)": "TWN",
          "Korea (Nord-)": "PRK", "Korea (Süd-)": "KOR", "Palästina": "PSE", "Mikronesien": "FSM"}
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


# ---------------------------------------------------------------- canton x nationality (BFS px101)

@lru_cache(maxsize=1)
def _de_names() -> dict[str, str]:
    import gettext
    import pycountry
    de = gettext.translation("iso3166-1", pycountry.LOCALES_DIR, languages=["de"])
    m = {}
    for c in pycountry.countries:
        for n in (c.name, getattr(c, "common_name", c.name), getattr(c, "official_name", c.name)):
            m.setdefault(de.gettext(n), c.alpha_3)
    m.update(DE_FIX)
    return m


@lru_cache(maxsize=1)
def canton_nationality() -> pd.DataFrame:
    """Long table: canton (ZH ... JU), iso3 ('CHE' for Swiss, 'UNK' for stateless / not stated),
    group (SWISS, EU_EFTA, EUR_OTH, NON_EUR, UNK), people."""
    d = json.loads(PX101.read_text())
    ids, size = d["id"], d["size"]
    kan = d["dimension"]["Kanton"]["category"]
    nat = d["dimension"]["Staatsangehörigkeit"]["category"]
    kcodes = sorted(kan["index"], key=kan["index"].get)
    ncodes = sorted(nat["index"], key=nat["index"].get)
    v = np.array([x if x is not None else 0 for x in d["value"]], dtype=float).reshape(size)
    v = v.reshape(len(kcodes), len(ncodes)) if size.count(1) == len(size) - 2 else None
    cg = pd.read_csv(ROOT / "taxonomy" / "country_groups.csv", dtype=str, keep_default_na=False).set_index("iso3")
    names = _de_names()
    rows = []
    for i, k in enumerate(kcodes):
        if k in ("8100", "-9"):
            continue
        for j, n in enumerate(ncodes):
            if n == "-99999" or v[i, j] <= 0:
                continue
            label = nat["label"][n]
            if n == "8100":
                iso, grp = "CHE", "SWISS"
            elif label in names:
                iso = names[label]
                grp = GROUP_OF.get(cg.statpop_group.get(iso, ""), "NON_EUR")
            else:                      # stateless, not assignable, not stated
                iso, grp = "UNK", "UNK"
            rows.append((k, iso, grp, v[i, j]))
    return pd.DataFrame(rows, columns=["canton", "iso3", "group", "people"])


def write_crosswalk() -> None:
    rows = []

    def add(src, label, mix, basis, conf, note):
        items = sorted(mix.items(), key=lambda x: -x[1])
        shares = [round(s, 8) for _, s in items]
        shares[0] = round(shares[0] + 1 - sum(shares), 8)
        rows.extend([src, label, g, s, basis, conf, note] for (g, _), s in zip(items, shares))

    t = canton_nationality()
    mixes: dict[str, dict[str, float]] = {}
    for (k, grp), g in t.groupby(["canton", "group"]):
        if grp == "SWISS":
            add(f"{CC}|{k}|SWISS", f"{LABEL[grp]} ({k})", {MAJORITY: 1.0}, "residual", "medium", "brief section 5: majority residual")
            continue
        if grp == "UNK":
            add(f"{CC}|{k}|UNK", f"{LABEL[grp]} ({k})", {"unk.foreign_unspecified": 1.0}, "citizenship", "low", "rule 7")
            continue
        w = g.groupby("iso3").people.sum()
        tot = w.sum()
        out: dict[str, float] = {}
        for iso, n in w.items():
            if iso not in mixes:
                mixes[iso] = mix_for(iso) if iso != "UNK" else {"unk.foreign_unspecified": 1.0}
            for leaf, s in mixes[iso].items():
                out[leaf] = out.get(leaf, 0.0) + n / tot * s
        out = {leaf: v for leaf, v in out.items() if v >= REST_MIN}
        t2 = sum(out.values())
        top = w.sort_values(ascending=False).head(6)
        note = f"BFS px-x-0103010000_101 2024, canton {k}: " + ", ".join(f"{i} {n / tot:.2f}" for i, n in top.items())
        add(f"{CC}|{k}|{grp}", f"{LABEL[grp]} ({k})", {leaf: v / t2 for leaf, v in out.items()}, "citizenship", "medium", note)
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


# ---------------------------------------------------------------- hectares

def hectares() -> pd.DataFrame:
    cols = ["E_KOORD", "N_KOORD", "BBTOT"] + list(GROUPS.values())
    with zipfile.ZipFile(STATPOP) as z:
        h = pd.read_csv(z.open("STATPOP2024.csv"), sep=";", usecols=cols)
    h = h[h.BBTOT > 0].reset_index(drop=True)
    for c in ["BBTOT"] + list(GROUPS.values()):
        h[c] = h[c].astype(np.float64).where(h[c] != 3, 2.0)      # published 3 = true 1-3
    return h


def canton_of(h: pd.DataFrame) -> np.ndarray:
    import geopandas as gpd
    reg = gpd.read_file(RAW / "geoBoundaries-CHE-ADM1.geojson").to_crs(2056)
    reg["canton"] = reg.shapeISO.str[3:]
    pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy(h.E_KOORD + 50, h.N_KOORD + 50), crs=2056)
    j = gpd.sjoin_nearest(pts, reg[["canton", "geometry"]], how="left")
    return j[~j.index.duplicated()].canton.reindex(pts.index).to_numpy()


def run():
    sys.path.insert(0, str(ROOT))
    from pipeline.build import AdapterResult
    from pipeline import cells as C
    from pipeline.gridlabels import grid_units, expand, coarse_labels
    h = hectares()
    h["canton"] = canton_of(h)
    t = canton_nationality()
    N = t.groupby(["canton", "group"]).people.sum().unstack(fill_value=0.0)
    cats = list(GROUPS)
    # hectare counts: each canton's group total split over its hectares by the (de-rounded) hectare values
    F = np.zeros((len(h), len(cats)))
    for j, g in enumerate(cats):
        v = h[GROUPS[g]].to_numpy()
        tot = h.BBTOT.to_numpy()
        sv = pd.Series(v).groupby(h.canton.to_numpy()).transform("sum").to_numpy()
        st = pd.Series(tot).groupby(h.canton.to_numpy()).transform("sum").to_numpy()
        w = np.where(sv > 0, v / np.where(sv > 0, sv, 1), tot / np.where(st > 0, st, 1))
        F[:, j] = N.reindex(index=h.canton.to_numpy(), columns=[g]).fillna(0.0).to_numpy()[:, 0] * w
    T = F.sum(axis=1)
    kx = (h.E_KOORD.to_numpy() // 1000) * 1000
    ky = (h.N_KOORD.to_numpy() // 1000) * 1000
    km = pd.DataFrame({"x": kx, "y": ky}).drop_duplicates().reset_index(drop=True)
    kidx = pd.MultiIndex.from_frame(km).get_indexer(pd.MultiIndex.from_arrays([kx, ky]))
    n_km = np.zeros((len(km), len(cats)))
    for j in range(len(cats)):
        n_km[:, j] = np.bincount(kidx, weights=F[:, j], minlength=len(km))
    # km canton = canton holding most of its people
    kc = pd.DataFrame({"k": kidx, "canton": h.canton, "n": T}).groupby(["k", "canton"]).n.sum().reset_index()
    km_canton = kc.sort_values("n").drop_duplicates("k", keep="last").set_index("k").canton.reindex(range(len(km))).to_numpy()
    cells = C.load_cells(ISO3)
    lab, units, U_n, moved, info = grid_units(cells, 2056, h.E_KOORD.to_numpy(), h.N_KOORD.to_numpy(), F, T,
                                              km.x.to_numpy(), km.y.to_numpy(), n_km, SMALL100)
    del cells
    xw = crosswalk()
    leaf_info = xw.sort_values("basis", key=lambda b: b != "residual").drop_duplicates("group_id").set_index("group_id")
    k10_km = np.array(["E%dN%d" % (x // 10000, y // 10000) for x, y in zip(km.x, km.y)], dtype=object)
    # coarse units: the 1 km cells that own WorldPop cells (a km without any gives its counts to the
    # km of the nearest labelled cell, as grid_units did)
    for o, t in moved.items():
        n_km[t] += n_km[o]
        n_km[o] = 0
    kis = np.unique(units.ki.to_numpy())
    kuid = np.array(["kmE%dN%d" % (x, y) for x, y in zip(km.x, km.y)], dtype=object)
    counts = expand(n_km[kis], cats, xw, block=k10_km[kis], key=k10_km[kis], below=1.0,
                    mix_of=np.array([f"{CC}|{c}|" for c in km_canton[kis]], dtype=object))
    counts["unit_id"] = kuid[kis][counts.unit.to_numpy()]
    counts["basis"] = counts.group_id.map(leaf_info.basis)
    counts["confidence"] = counts.group_id.map(leaf_info.confidence)
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    label_units = pd.DataFrame({"label": (kis + 1).astype(np.uint32), "unit_id": kuid[kis], "name": kuid[kis],
                                "admin_level": 9, "source_pop": n_km[kis].sum(axis=1), "rescale_group": k10_km[kis]})
    # fine placement inside each km: hectares with SMALL100+ people, rest of the km
    fine = units.fine.to_numpy()
    ucanton = np.where(fine >= 0, h.canton.to_numpy()[np.maximum(fine, 0)], km_canton[units.ki])
    k10_u = k10_km[units.ki.to_numpy()]
    fc = expand(U_n, cats, xw, block=k10_u, key=k10_u, below=1.0,
                mix_of=np.array([f"{CC}|{c}|" for c in ucanton], dtype=object), as_str=False)
    fc["sub"] = units.label.to_numpy()[fc.unit.to_numpy()]
    meta = {"sources": ["BFS STATPOP 2024 Geodaten (hectares), ag-b-00.03-vz2024statpop",
                        "BFS px-x-0103010000_101: permanent resident population 2024 by canton and nationality"],
            "unit_level": "1 km cell (LV95), dots placed by hectare",
            "mix_level": "canton x nationality group (EU/EFTA, other Europe, non-Europe)",
            "units": int(len(kis)), "hectares": int(len(h)),
            "population": float(N.values.sum()), "foreign": float(N.drop(columns="SWISS").values.sum()),
            "count_rows": int(len(counts)),
            "fine": {"level": f"hectare ({SMALL100}+ people), rest of each 1 km cell", "units": int(len(units)),
                     "hectare_units": int((fine >= 0).sum()), "rows": int(len(fc)), **info}}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         labels=coarse_labels(lab, units), label_units=label_units, meta=meta,
                         fine_labels=lab, fine_counts=fc[["sub", "group_id", "count"]])


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
