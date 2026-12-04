"""Greece: Census 2021, place of birth in the Eurostat 1 km census grid, with regional country-of-birth
mixes (city detail, Dec 2026). Before: Tier 4 homeland model (EPR sizes + UN DESA migrant stock).

- Grid: Eurostat Census 2021 grid V3 (Greek cells supplied by ELSTAT): per 1 km cell, born in Greece
  (NAT), in another EU state (EU_OTH), elsewhere (OTH). Cells under 50 people take their 10 km cell's
  composition (as AUT, PRT).
- Foreign-born: each NUTS 3 region (52 regional units / groups of units) splits its EU_OTH and OTH
  into countries by its own census 2021 country-of-birth table (Eurostat cens_21cob_r3;
  pipeline.nuts3mix), and each country takes its ethnic mix from crosswalk.csv blocks
  'EL|C|<ISO3>' (pipeline.origin.origin_mix with taxonomy/diaspora_overrides.csv: Albania-born 25%
  Greek (omogeneis), Georgia-, Russia- and Kazakhstan-born mostly Pontic Greeks).
- Born in Greece: split between Greeks and the native minorities by the Tier 4 model's local
  composition of native groups (EPR sizes placed by GREG homelands: Turks and Pomaks in Thrace,
  Macedonians in Greek Macedonia, Roma), aggregated from the WorldPop cells of each 1 km cell. Their
  national shares are those of the previous build (EPR); the minorities overlay adds Roma as before.
ELSTAT table A02 (citizenship by regional unit, census 2021) is in data/raw/grc/fine/ for reference;
birth country is used, as the UN DESA stock behind the previous build was by birthplace.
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
ISO3 = "GRC"
CC = "EL"
RAW = ROOT / "data" / "raw" / ISO3.lower()
SOURCE_ID = ISO3
YEAR = 2021
MAJORITY = "seu.greek_people"
SMALL = 50
TINY = 0.1


def mix_for(iso3: str) -> dict[str, float]:
    sys.path.insert(0, str(ROOT))
    from pipeline.origin import origin_mix
    return origin_mix(iso3, destination=ISO3) or {"unk.foreign_unspecified": 1.0}


def write_crosswalk() -> None:
    sys.path.insert(0, str(ROOT))
    from pipeline.nuts3mix import origin_blocks, table, iso3_of
    rows = [[f"{CC}|NAT", "Born in Greece", MAJORITY, 1.0, "residual", "medium",
             "Greeks; native minorities (Turks, Pomaks, Macedonians, Roma) split off by the Tier 4 model's local composition at run time"]]
    rows += origin_blocks(CC, {iso3_of(c) for c in table(CC, "cob").columns}, mix_for)
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writerows(rows)


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def native_mix(g: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Per grid cell: shares of the native groups (national targets of the Tier 4 model, EPR) from the
    model's composition of the WorldPop cells inside it."""
    from pyproj import Transformer
    from pipeline import cells as C
    from pipeline.model_tier4 import model_country, national_targets
    native = sorted(national_targets(ISO3))
    m = model_country(ISO3)
    cnt = m.counts[m.counts.group_id.isin(native)].pivot_table(index="unit_id", columns="group_id", values="count", fill_value=0.0)
    cnt = cnt.reindex(columns=native, fill_value=0.0)
    lu = m.label_units.set_index("label")["unit_id"]
    share = cnt.div(cnt.sum(axis=1).replace(0, np.nan), axis=0)
    cells = C.load_cells(ISO3)
    cls_share = share.reindex(lu.reindex(np.arange(1, len(lu) + 1)).to_numpy()).to_numpy()   # label -> shares
    lab = m.labels.astype(np.int64)
    S = cls_share[lab - 1]
    lon, lat = cells.xy()
    X, Y = Transformer.from_crs(4326, 3035, always_xy=True).transform(lon, lat)
    key = "CRS3035RES1000mN" + (np.floor(Y / 1000).astype(np.int64) * 1000).astype(str) + "E" + (np.floor(X / 1000).astype(np.int64) * 1000).astype(str)
    w = cells.pop.astype(np.float64)
    ok = ~np.isnan(S).any(axis=1)
    df = pd.DataFrame(S[ok] * w[ok, None], columns=native)
    df["cell"] = key[ok]
    agg = df.groupby("cell").sum()
    agg = agg.div(agg.sum(axis=1), axis=0)
    # the model's classes also hold Turkey-born immigrants as iac.turkish (UN stock): bring the
    # pop-weighted national shares back to the EPR native targets
    tg = pd.Series(national_targets(ISO3)).reindex(native)
    wpop = pd.Series(w[ok]).groupby(key[ok]).sum().reindex(agg.index)
    have = agg.mul(wpop, axis=0).sum() / wpop.sum()
    agg = agg.mul(tg / tg.sum() / have, axis=1)
    agg = agg.div(agg.sum(axis=1), axis=0)
    nat = tg / tg.sum()
    out = agg.reindex(g.cell).fillna(pd.Series(nat)).set_axis(g.index)
    return out, {"native_national_shares": {k: round(float(v), 4) for k, v in nat.items()},
                 "cells_without_worldpop": int(agg.reindex(g.cell).isna().any(axis=1).sum())}


def run():
    from pipeline.build import AdapterResult
    from pipeline import nuts3mix as N
    g = pd.read_csv(RAW / f"census_grid_2021_{CC}_birthplace.csv")
    g = g[g.SPATIAL.str.contains("CRS3035RES1000m") & (g["T"] > 0)].copy().reset_index(drop=True)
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
    # foreign-born: NUTS 3 country-of-birth split
    g["region"] = N.cell_regions(CC, g.x.to_numpy(), g.y.to_numpy())
    rt = pd.DataFrame(n[:, 1:], columns=["EU_OTH", "OTH"]).groupby(g.region.to_numpy()).sum()
    shares = N.split(CC, rt, kind="cob")
    xwall = crosswalk()
    mixes = N.leaf_mixes(shares, N.block_mix(xwall, CC))
    anchor = g.sort_values("T").groupby("k10").cell.last()
    fb = pd.concat([pd.DataFrame({"cell": g.cell.to_numpy(), "k10": g.k10.to_numpy(), "region": g.region.to_numpy(),
                                  "cls": c, "n": n[:, i + 1]}) for i, c in enumerate(["EU_OTH", "OTH"])], ignore_index=True)
    foreign = N.expand_cells(fb[fb.n > 0], mixes, TINY, anchor).assign(basis="birthplace", confidence="low")
    # born in Greece: Greeks and native minorities by the model's local composition
    nm, ninfo = native_mix(g)
    nat = pd.DataFrame(nm.to_numpy() * n[:, [0]], columns=nm.columns).assign(cell=g.cell.to_numpy(), k10=g.k10.to_numpy())
    nat = nat.melt(id_vars=["cell", "k10"], var_name="group_id", value_name="count")
    tiny = (nat["count"] < TINY) & (nat.group_id != MAJORITY)
    sm = nat[tiny].groupby(["k10", "group_id"], as_index=False)["count"].sum()
    sm["cell"] = sm.k10.map(anchor)
    nat = pd.concat([nat[~tiny & (nat["count"] > 0)], sm], ignore_index=True)[["cell", "group_id", "count"]]
    nat = nat.assign(basis=np.where(nat.group_id == MAJORITY, "residual", "modelled"),
                     confidence=np.where(nat.group_id == MAJORITY, "medium", "low"))
    agg = dict(count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
    counts = pd.concat([nat, foreign], ignore_index=True).groupby(["cell", "group_id"], as_index=False).agg(**agg)
    counts = counts.rename(columns={"cell": "unit_id"})
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    geom = shapely.box(g.x.to_numpy(), g.y.to_numpy(), g.x.to_numpy() + 1000, g.y.to_numpy() + 1000)
    units = gpd.GeoDataFrame({"unit_id": g.cell.to_numpy(), "name": g.cell.to_numpy(), "admin_level": 9,
                              "source_pop": g["T"].to_numpy(), "rescale_group": g.k10.to_numpy()}, geometry=geom, crs=3035).to_crs(4326)
    meta = {"sources": ["Eurostat Census 2021 1 km grid V3 (Greek cells from ELSTAT)",
                        "Eurostat cens_21cob_r3 (country of birth by NUTS 3, census 2021)",
                        "Tier 4 model (EPR 2021 + GREG) for the native minorities among the Greece-born"],
            "unit_level": "1 km census grid cell", "mix_level": "NUTS 3 (country of birth); natives: model composition per cell",
            "units": int(len(g)), "population": float(g["T"].sum()), "regions": int(g.region.nunique()),
            "born_abroad_share": float(n[:, 1:].sum() / n.sum()), "cells_using_10km_mix": int(use10.sum()), "native": ninfo}
    return AdapterResult(counts=counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]],
                         units=units, meta=meta)


if __name__ == "__main__":
    if sys.argv[1:] == ["crosswalk"]:
        write_crosswalk()
