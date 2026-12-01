"""Republic of the Congo: 2011-12 Enquête Démographique et de Santé (EDSC-II 2011-12), ethnicity (v131/mv131). DHS GPS data are not approved for Congo (survey only).

Women 15-49 (IR) and men (MR) pooled with survey weights. No GPS file (project approved for survey data only): respondents are assigned to their survey region (v024 = the 12 departments) and the departments are geoBoundaries ADM1 units.
Only aggregated shares leave the shared module (sources/_dhs/dhs_regional.py); raw DHS files stay in
data/raw/dhs/cog/ (DHS terms of use, D-036).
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
    iso3="COG", survey_id="CG2011DHS", year=2012,
    recodes=[D.Recode("CGIR61DT.ZIP"),
             D.Recode("CGMR61DT.ZIP", cluster="mv001", weight="mv005", group="mv131", region="mv024")],
    ge=None,
    drop_codes=(999,),
    region_to_adm={"1": "Kouilou", "2": "Niari", "3": "Lékoumou", "4": "Bouenza", "5": "Pool", "6": "Plateaux", "7": "Cuvette", "8": "Cuvette-Ouest", "9": "Sangha", "10": "Likouala", "11": "Brazzaville", "12": "Pointe-Noire"},
)


def run():
    return D.run(SURVEY, census_fit=False, extra_meta={"sources": ["EDS Congo 2011-12 (DHS Program, CNSEE), ethnicity of women 15-49 and men 15-59, by department"]})
