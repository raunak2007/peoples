"""Sierra Leone: 2019 Sierra Leone Demographic and Health Survey (SLDHS 2019), ethnicity (v131/mv131), fitted to the 2015 census national totals.

Women 15-49 (IR) and men (MR) pooled with survey weights. Clusters located with the DHS GPS file and assigned to geoBoundaries ADM3 chiefdoms; a chiefdom is its own unit only with >= 50 respondents in >= 3 clusters, the others are merged into 'rest of <district>' (ADM2).
Only aggregated shares leave the shared module (sources/_dhs/dhs_regional.py); raw DHS files stay in
data/raw/dhs/sle/ (DHS terms of use, D-036).
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if "dhs_regional" not in sys.modules:
    _spec = importlib.util.spec_from_file_location("dhs_regional", HERE.parent / "_dhs" / "dhs_regional.py")
    sys.modules["dhs_regional"] = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(sys.modules["dhs_regional"])
D = sys.modules["dhs_regional"]

SURVEY = D.Survey(
    iso3="SLE", survey_id="SL2019DHS", year=2019,
    recodes=[D.Recode("SLIR7ADT.ZIP"),
             D.Recode("SLMR7ADT.ZIP", cluster="mv001", weight="mv005", group="mv131", region="mv024")],
    ge="SLGE7AFL.ZIP",
    adm_levels=(2, 3),
)


def run():
    return D.run(SURVEY, census_fit=True, extra_meta={"sources": ["SLDHS 2019 (DHS Program, Stats SL) regional shares; national totals per category from the 2015 PHC (national_targets.csv)"]})
