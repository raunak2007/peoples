"""Nigeria: 2024 Nigeria Demographic and Health Survey (NDHS 2023-24), ethnicity (v131/mv131).

Women 15-49 (IR) and men 15-59 (MR) pooled with survey weights; clusters located with the DHS
GPS file (displaced up to 2 km urban / 5-10 km rural) and assigned to geoBoundaries LGAs (ADM2).
An LGA is its own unit only with >= 50 respondents in >= 3 clusters; the other LGAs of a state are
merged into "rest of <state>". Only these aggregated shares leave the shared module
(sources/_dhs/dhs_regional.py); raw DHS files stay in data/raw/dhs/nga/ (DHS terms, D-036).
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
    iso3="NGA", survey_id="NG2024DHS", year=2024,
    recodes=[D.Recode("NGIR8BDT.ZIP"),
             D.Recode("NGMR8BDT.ZIP", cluster="mv001", weight="mv005", group="mv131", region="mv024")],
    ge="NGGE8AFL.ZIP",
)


def run():
    return D.run(SURVEY, extra_meta={"sources": ["NDHS 2023-24 (DHS Program, NPC Nigeria), ethnicity of women 15-49 and men 15-59"]})
