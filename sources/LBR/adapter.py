"""Liberia: 2013 Liberia Demographic and Health Survey (LDHS 2013), ethnicity ('dialect', v131/mv131). The 2019-20 DHS did not ask ethnicity.

Women 15-49 (IR) and men (MR) pooled with survey weights. Clusters located with the DHS GPS file (displaced up to 2 km urban / 5-10 km rural) and assigned to geoBoundaries ADM2 units; an ADM2 unit is its own unit only with >= 50 respondents in >= 3 clusters, the others of an ADM1 are merged into "rest of <ADM1>".
Only aggregated shares leave the shared module (sources/_dhs/dhs_regional.py); raw DHS files stay in
data/raw/dhs/lbr/ (DHS terms of use, D-036).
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
    iso3="LBR", survey_id="LB2013DHS", year=2013,
    recodes=[D.Recode("LBIR6ADT.ZIP"),
             D.Recode("LBMR6ADT.ZIP", cluster="mv001", weight="mv005", group="mv131", region="mv024")],
    ge="LBGE6AFL.ZIP",
    drop_codes=(99,),
)


def run():
    return D.run(SURVEY, census_fit=False, extra_meta={"sources": ["LDHS 2013 (DHS Program, LISGIS), ethnicity of women 15-49 and men 15-49"]})
