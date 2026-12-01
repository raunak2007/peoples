"""Democratic Republic of the Congo: DHS 2013-14 (EDS-RDC II), ethnicity (v131/mv131).

Women 15-49 (IR) and men 15-59 (MR) pooled with survey weights; clusters located with the DHS
GPS file (displaced up to 2 km urban / 5-10 km rural) and assigned to geoBoundaries territories and towns (ADM2).
An territory is its own unit only with >= 50 respondents in >= 3 clusters; the other LGAs of a province are
merged into "rest of <province>". Only these aggregated shares leave the shared module
(sources/_dhs/dhs_regional.py); raw DHS files stay in data/raw/dhs/cod/ (DHS terms, D-036).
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
    iso3="COD", survey_id="CD2013DHS", year=2014,
    recodes=[D.Recode("CDIR61DT.ZIP"),
             D.Recode("CDMR61DT.ZIP", cluster="mv001", weight="mv005", group="mv131", region="mv024")],
    ge="CDGE61FL.ZIP",
)


def run():
    return D.run(SURVEY, extra_meta={"sources": ["EDS-RDC II 2013-14 (DHS Program, MPSMRM, Ministry of Public Health), ethnicity of women 15-49 and men 15-59"]})
