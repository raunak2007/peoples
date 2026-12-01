"""Niger: 2006 Enquête Démographique et de Santé et à Indicateurs Multiples (EDSN-MICS III), ethnicity (v131/mv131). Later surveys (2012 DHS, 2021 MIS) did not ask ethnicity.

Women 15-49 (IR) and men (MR) pooled with survey weights. The 2006 survey has no GPS file: respondents are assigned to their survey region (v024; 8 regions), built from geoBoundaries ADM2 departments (geoBoundaries' Niger ADM1 merges regions).
Only aggregated shares leave the shared module (sources/_dhs/dhs_regional.py); raw DHS files stay in
data/raw/dhs/ner/ (DHS terms of use, D-036).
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
    iso3="NER", survey_id="NI2006DHS", year=2006,
    recodes=[D.Recode("NIIR51DT.ZIP"),
             D.Recode("NIMR51DT.ZIP", cluster="mv001", weight="mv005", group="mv131", region="mv024")],
    ge=None,
    adm_levels=(2, 2), drop_codes=(99,),
    region_to_adm={"1": ["Aderbissinat", "Arlit", "Bilma", "Iférouane", "Ingall", "Tchirozérine"], "2": ["Bosso", "Diffa", "Goudoumaria", "Maïné-Soroa", "N'Gourti", "N'Guigmi"], "3": ["Boboye", "Dioundiou", "Dogondoutchi", "Dosso", "Falmèy", "Gaya", "Loga", "Tibiri"], "4": ["Aguié", "Bérmo", "Dakoro", "Gazaoua", "Guidan-Roumdji", "Madarounfa", "Mayahi", "Tessaoua", "Maradi"], "5": ["Abalak", "Bagaroua", "Birni-N'Konni", "Bouza", "Illéla", "Keita", "Madaoua", "Malbaza", "Tahoua", "Tahoua Ville", "Tassara", "Tchintabaraden", "Tillia"], "6": ["Abala", "Ayérou", "Balléyara", "Banibangou", "Bankilaré", "Filingué", "Gothèye", "Kollo", "Ouallam", "Say", "Tillabéri", "Torodi", "Téra"], "7": ["Belbédji", "Damagaram Takaya", "Dungass", "Gouré", "Kantché", "Magaria", "Mirriah", "Takeita", "Tanout", "Tesker", "Zinder"], "8": ["Niamey"]},
    region_names={"1": "Agadez", "2": "Diffa", "3": "Dosso", "4": "Maradi", "5": "Tahoua", "6": "Tillabéri", "7": "Zinder", "8": "Niamey"},
)


def run():
    return D.run(SURVEY, census_fit=False, extra_meta={"sources": ["EDSN-MICS III 2006 (DHS Program, INS Niger), ethnicity of women 15-49 and men 15-59, by region"]})
