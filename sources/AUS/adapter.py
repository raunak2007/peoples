"""Australia: ABS Census 2021, General Community Profile (GCP) DataPack at Statistical Area 1.

- G01 Indigenous status (persons): Aboriginal, Torres Strait Islander, both. Indigenous persons go
  to their pma leaves (self-identification; "both" split 50/50, brief section 5).
- G08 Ancestry (total responses, up to two per person): 30 named ancestries, "Other" and
  "Not stated". The remaining (non-Indigenous) persons of each SA1 are distributed over the G08
  responses, excluding "Australian Aboriginal" (already counted through G01), scaled so they sum
  to the persons (brief section 5: "only total-response counts are published").
- G08 "Other" is split by the state mix of every ancestry outside the 30 G08 categories in the
  ABS Cultural diversity data summary 2021, Table 4 (ancestry by state, full classification).

Source codes in crosswalk.csv: "G01|<status>", "G08|<column prefix>", "T4|<Table 4 ancestry>".
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import numpy as np
import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent.parent / "data" / "raw" / "aus"
GCP = RAW / "gcp" / "2021 Census GCP Statistical Area 1 for AUS"
SOURCE_ID = "AUS"
YEAR = 2021

G08_NAMED = ["Aust", "Aust_Abor", "Chinese", "Croatian", "Dutch", "English", "Filipino", "French", "German", "Greek",
             "Hungarian", "Indian", "Irish", "Italian", "Korean", "Lebanese", "Macedonian", "Maltese", "Maori", "NZ",
             "Polish", "Russian", "Samoan", "Scottish", "Serbian", "Sth_African", "Spanish", "Sri_Lankan",
             "Vietnamese", "Welsh", "Ancestry_NS"]
# Table 4 labels covered by a named G08 category (everything else is in G08 "Other")
G08_T4 = {"Australian", "Australian Aboriginal", "Chinese", "Croatian", "Dutch", "English", "Filipino", "French",
          "German", "Greek", "Hungarian", "Indian", "Irish", "Italian", "Korean", "Lebanese", "Macedonian", "Maltese",
          "Maori", "New Zealander", "Polish", "Russian", "Samoan", "Scottish", "Serbian", "South African", "Spanish",
          "Sri Lankan", "Vietnamese", "Welsh", "Not stated"}
STATES = ["1", "2", "3", "4", "5", "6", "7", "8"]   # NSW VIC QLD SA WA TAS NT ACT; Table 4 columns 1-8, total col 9


def crosswalk() -> pd.DataFrame:
    return pd.read_csv(HERE / "crosswalk.csv", dtype=str, keep_default_na=False).assign(share=lambda d: d.share.astype(float))


def table4() -> pd.DataFrame:
    """Ancestry x state counts (responses) from the Cultural diversity data summary, Table 4."""
    wb = openpyxl.load_workbook(RAW / "cultural_diversity_data_summary_2021.xlsx", read_only=True)
    rows = []
    for r in list(wb["Table 4"].iter_rows(values_only=True))[11:366]:
        if r[0] is None or (r[1] is None and r[9] is None) or str(r[0]).strip().startswith("Total"):
            continue
        rows.append([str(r[0]).strip()] + [float(x or 0) for x in r[1:10]])
    return pd.DataFrame(rows, columns=["label"] + STATES + ["9"]).set_index("label")


def other_split() -> pd.DataFrame:
    """Per state (and "9" = national, used for Other Territories): share of each Table 4 ancestry within G08 'Other'."""
    t = table4()
    t = t[~t.index.isin(G08_T4)]
    sh = t / t.sum()
    return sh.reset_index().melt(id_vars="label", var_name="ste", value_name="share")


def run():
    from pipeline.build import AdapterResult
    xw = crosswalk()
    g01 = pd.read_csv(GCP / "2021Census_G01_AUST_SA1.csv", dtype={"SA1_CODE_2021": str},
                      usecols=["SA1_CODE_2021", "Tot_P_P", "Indigenous_psns_Aboriginal_P", "Indig_psns_Torres_Strait_Is_P",
                               "Indig_Bth_Abor_Torres_St_Is_P", "Indigenous_P_Tot_P"]).set_index("SA1_CODE_2021")
    g08 = pd.read_csv(GCP / "2021Census_G08_AUST_SA1.csv", dtype={"SA1_CODE_2021": str}).set_index("SA1_CODE_2021")
    resp = pd.DataFrame({c: g08[f"{c}_Tot_resp"] for c in G08_NAMED + ["Other"]})
    resp = resp.drop(columns=["Aust_Abor"])
    tot_resp = resp.sum(axis=1)
    nonind = (g01.Tot_P_P - g01.Indigenous_P_Tot_P).clip(lower=0).reindex(resp.index).fillna(0)
    scale = (nonind / tot_resp.replace(0, np.nan)).fillna(0)
    persons = resp.mul(scale, axis=0)
    # SA1s with non-Indigenous persons but no ancestry responses (perturbation): not stated
    gap = nonind.where(tot_resp == 0, 0)
    persons["Ancestry_NS"] += gap

    long = persons.reset_index().melt(id_vars="SA1_CODE_2021", var_name="col", value_name="n")
    long = long[long.n > 0]
    named = long[long.col != "Other"].assign(source_code=lambda d: "G08|" + d.col)
    other = long[long.col == "Other"].copy()
    other["ste"] = other.SA1_CODE_2021.str[0].where(other.SA1_CODE_2021.str[0].isin(STATES), "9")
    other = other.merge(other_split(), on="ste")
    other["n"] = other.n * other.share
    other["source_code"] = "T4|" + other.label
    other = other[other.n > 0][["SA1_CODE_2021", "source_code", "n"]]

    ind = g01[["Indigenous_psns_Aboriginal_P", "Indig_psns_Torres_Strait_Is_P", "Indig_Bth_Abor_Torres_St_Is_P"]]
    ind.columns = ["G01|Aboriginal", "G01|TSI", "G01|Both"]
    ind = ind.reset_index().melt(id_vars="SA1_CODE_2021", var_name="source_code", value_name="n")
    ind = ind[ind.n > 0]

    allc = pd.concat([named[["SA1_CODE_2021", "source_code", "n"]], other, ind], ignore_index=True)
    m = allc.merge(xw.drop(columns=["source_label", "note"]), on="source_code", how="left")
    missing = m[m.group_id.isna()].source_code.unique()
    if len(missing):
        raise ValueError(f"crosswalk.csv lacks codes {list(missing)[:10]}")
    m["count"] = m.n * m.share
    counts = m.groupby(["SA1_CODE_2021", "group_id"], as_index=False).agg(
        count=("count", "sum"), basis=("basis", "first"), confidence=("confidence", "first"))
    counts = counts.rename(columns={"SA1_CODE_2021": "unit_id"})

    units = gpd.read_file(RAW / "SA1_2021_AUST_SHP_GDA2020.zip")
    units = units[units.geometry.notna() & ~units.geometry.is_empty].to_crs(4326)
    units = units.rename(columns={"SA1_CODE21": "unit_id"})
    units["name"] = units["SA2_NAME21"] + " " + units["unit_id"]
    units["admin_level"] = 6
    units["rescale_group"] = units["SA3_CODE21"]
    units["source_pop"] = units.unit_id.map(g01.Tot_P_P).fillna(0)
    units = units[["unit_id", "name", "admin_level", "source_pop", "rescale_group", "geometry"]]

    no_geom = counts[~counts.unit_id.isin(units.unit_id)]
    counts = counts[counts.unit_id.isin(units.unit_id)].copy()
    counts["source_id"] = SOURCE_ID
    counts["year"] = YEAR
    counts = counts[["unit_id", "group_id", "count", "basis", "confidence", "source_id", "year"]]
    meta = {"sources": ["ABS Census 2021 GCP DataPack SA1 (G01, G08)", "ABS Cultural diversity data summary 2021 Table 4"],
            "source_persons": float(g01.Tot_P_P.sum()),
            "dropped_no_geometry_persons": float(no_geom["count"].sum()),
            "g08_other_responses": float(resp["Other"].sum()),
            "table4_other_responses": float(table4().loc[lambda t: ~t.index.isin(G08_T4), "9"].sum())}
    return AdapterResult(counts=counts, units=units, meta=meta)
