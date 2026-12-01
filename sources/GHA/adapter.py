"""Ghana: 2022 Ghana Demographic and Health Survey (GDHS 2022), ethnicity (v131/mv131).

Women 15-49 (IR) and men (MR) pooled with survey weights. Clusters located with the DHS GPS file (displaced up to 2 km urban / 5-10 km rural) and assigned to geoBoundaries ADM2 units; an ADM2 unit is its own unit only with >= 50 respondents in >= 3 clusters, the others of an ADM1 are merged into "rest of <ADM1>".
Only aggregated shares leave the shared module (sources/_dhs/dhs_regional.py); raw DHS files stay in
data/raw/dhs/gha/ (DHS terms of use, D-036).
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
    iso3="GHA", survey_id="GH2022DHS", year=2022,
    recodes=[D.Recode("GHIR8CDT.ZIP"),
             D.Recode("GHMR8CDT.ZIP", cluster="mv001", weight="mv005", group="mv131", region="mv024")],
    ge="GHGE8AFL.ZIP",
)


def run():
    return D.run(SURVEY, census_fit=False, extra_meta={"sources": ["GDHS 2022 (DHS Program, Ghana Statistical Service), ethnicity of women 15-49 and men 15-59"]})
