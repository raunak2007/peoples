"""Generate sources/GBR/crosswalk.csv. The mapping tables below are the reviewable record.

    python3 sources/GBR/make_crosswalk.py

Conventions (see NOTES.md):
- National-origin answers ("Nigerian", "Indian") go to the country's "ethnic group not stated"
  leaf; no count splits them (rule 8).
- "African/Black/Asian, origin not stated" go to unk leaves: their L1 is unknowable (rule 7).
- Named two-group mixes are split 50/50 (brief section 5); "British" is the white half in
  England and Wales, "European unspecified" where the census says European.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))

BRIT, EUR = "nwe.british_unspecified", "nwe.european_unspecified"
AFR, BLK, ASN = "unk.african_unspecified", "unk.black_unspecified", "unk.asian_unspecified"
MIXED, OTHER = "mix.mixed_gbr", "unk.other_unspecified"
H = lambda a, b: [(a, 0.5), (b, 0.5)]  # noqa: E731

COMMON = {  # detail name -> leaf, valid in any block unless a block table overrides it
    "Afghan": "iac.afghan_unspecified", "Albanian": "seu.albanian_people", "Algerian": "mena.algerian_unspecified",
    "Arab": "mena.arab_unspecified", "Armenian": "iac.armenian_people", "Bangladeshi, British Bangladeshi": "sas.bangladeshi_unspecified",
    "Bulgarian": "eeu.bulgarian", "Chinese": "eas.han.unspecified", "Cornish": "nwe.cornish", "Cypriot (part not stated)": "seu.cypriot_unspecified",
    "Czech": "eeu.czech", "Filipino": "aun.filipino_unspecified", "Greek": "seu.greek_people", "Greek Cypriot": "seu.greek_cypriot",
    "Indian or British Indian": "sas.indian_unspecified", "Iranian": "iac.iranian_unspecified", "Italian": "seu.italian_people",
    "Japanese": "eas.japanese", "Jewish": "mena.jewish_unspecified", "Kashmiri": "sas.pahari_pothwari", "Kurdish": "iac.kurd",
    "Lithuanian": "eeu.lithuanian", "Mauritian/Seychellois/Maldivian/Sao Tomean/St Helenian": "mix.mauritian_creole",
    "Mexican": "mix.mestizo_mex", "Moroccan": "mena.moroccan_unspecified", "Nepali (includes Gurkha)": "sas.nepalese_unspecified",
    "Other Middle East": "mena.unspecified", "Other North African": "mena.unspecified", "North African": "mena.unspecified",
    "Other Mixed": MIXED, "Pakistani or British Pakistani": "sas.pakistani_unspecified", "Polish": "eeu.polish",
    "Portuguese": "seu.portuguese", "Punjabi": "sas.punjabi", "Sikh": "sas.punjabi", "Roma": "eeu.roma", "Romanian": "eeu.romanian",
    "Slovakian": "eeu.slovak", "Somali": "horn.somali", "Somalilander": "horn.somali", "Spanish": "seu.spanish",
    "Sri Lankan": "sas.sri_lankan_unspecified", "Tamil": "dsa.tamil", "Thai": "msea.thai", "Turkish": "iac.turkish",
    "Turkish Cypriot": "iac.turkish_cypriot", "Vietnamese": "msea.viet", "White African": "edn.white_africa_other",
    "Hispanic or Latin American": "mix.latino_unspecified", "South American": "mix.latino_unspecified", "Colombian": "mix.mestizo_col",
    "Brazilian": "mix.latino_unspecified", "African unspecified": AFR, "African Asian": "sas.unspecified", "Asian British": "sas.unspecified",
    "Black and Asian": H(BLK, "sas.unspecified"), "Caribbean": "afd.afro_caribbean", "Caribbean Asian": "sas.indo_caribbean",
    "East Asian/ East Asian unspecified": "eas.unspecified", "Other East Asian/ East Asian unspecified": "eas.unspecified",
    "English": "nwe.english", "European Mixed, European unspecified, other European": EUR, "Gypsy/Romany": "eeu.romanichal",
    "Muslim": "unk.religious_answer", "Other Asian, Asian unspecified": ASN, "Other Eastern European": "eeu.unspecified",
    "Other White, White unspecified": EUR, "Polynesia/Micronesia/Melanesia": "aun.pacific_islander_unspecified",
    "Polynesian/Micronesian/Melanesian": "aun.pacific_islander_unspecified", "Any other ethnic group": OTHER,
}
BLOCK = {
    "White": {
        "English, Welsh, Scottish, Northern Irish or British": BRIT, "Irish": "nwe.irish",
        "Gypsy or Irish Traveller": H("nwe.irish_traveller", "eeu.romanichal"), "Other Traveller": "nwe.irish_traveller",
        "Argentinian": "edn.argentine", "Australian/New Zealander": "edn.unspecified", "North American": "edn.unspecified",
        "Austrian": "nwe.austrian", "Belarusian": "eeu.belarusian", "Belgian": "nwe.belgian", "Bosnian": "eeu.bosniak",
        "Brazilian": "edn.branco_bra", "Colombian": "edn.unspecified", "Croatian": "eeu.croat", "Danish": "nwe.danish",
        "Dutch": "nwe.dutch_people", "Estonian": "nwe.estonian", "European Mixed": EUR, "Finnish": "nwe.finnish",
        "French": "nwe.french_people", "Georgian": "iac.georgian", "German": "nwe.german_people", "Hispanic or Latin American": "edn.unspecified",
        "Hungarian": "eeu.hungarian_people", "Israeli": "mena.jewish_unspecified", "Kosovan": "seu.albanian_people",
        "Latvian": "eeu.latvian", "Maltese": "seu.maltese", "Mixed Irish": H("nwe.irish", BRIT), "Mixed White": EUR,
        "Moldovan": "eeu.moldovan", "North Macedonian": "eeu.macedonian", "Norwegian": "nwe.norwegian", "Russian": "eeu.russian",
        "Serbian": "eeu.serb", "Slovenian": "eeu.slovene", "South African": "edn.white_zaf", "South American": "edn.unspecified",
        "Swedish": "nwe.swedish", "Swiss": "nwe.swiss", "Ukrainian": "eeu.ukrainian", "White and North African or Middle Eastern": H(EUR, "mena.unspecified"),
        "White Caribbean": "edn.white_west_indian", "Zimbabwean": "edn.white_zwe", "African unspecified": "edn.white_africa_other",
        "Other Mixed": MIXED,
    },
    "Asian, Asian British or Asian Welsh": {
        "African unspecified": "sas.unspecified", "Anglo Indian": "mix.anglo_indian", "English/Welsh/Scottish/Northern Irish/British": "sas.unspecified",
        "Indonesian": "aun.indonesian_unspecified", "Korean": "eas.korean_people", "Malaysian": "aun.unspecified",
        "Mauritian/Seychellois/Maldivian/Sao Tomean/St Helenian": "sas.indo_mauritian", "Mixed South Asian": "sas.unspecified",
        "Myanmar or Burmese": "tbu.burmese_unspecified", "Sinhalese": "sas.sinhalese", "Taiwanese": "eas.taiwanese",
        "Tajikistani/Kazakhstani/Kyrgystani/Turkmenistani/Uzbekistani": "tms.unspecified",
    },
    "Black, Black British, Black Welsh of African background": {
        "Angolan": "bnt.angolan_unspecified", "Black British": BLK, "Cameroonian": "bnt.cameroonian_unspecified",
        "Cote D'Ivoire": "waf.ivorian_unspecified", "Democratic Republic of the Congo": "bnt.congolese_drc_unspecified",
        "English/Welsh/Scottish/Northern Irish/British": BLK, "Eritrean": "horn.eritrean_unspecified", "Ethiopian": "horn.ethiopian_unspecified",
        "Gambian": "waf.gambian_unspecified", "Ghanaian": "waf.ghanaian_unspecified", "Kenyan": "bnt.kenyan_unspecified",
        "Malawian": "bnt.malawian_unspecified", "Mixed Black": BLK, "Nigerian": "waf.nigerian_unspecified",
        "Other Black, Black unspecified": BLK, "Portuguese": AFR, "Sierra Leone": "waf.sierra_leonean_unspecified",
        "South African": "bnt.black_south_african_unspecified", "Sudanese": "nsa.unspecified", "Tanzanian": "bnt.tanzanian_unspecified",
        "Ugandan": "bnt.ugandan_unspecified", "Zambian": "bnt.zambian_unspecified", "Zimbabwean": "bnt.zimbabwean_unspecified",
        "Any other ethnic group": AFR,
    },
    "Black, Black British, Black Welsh or Caribbean background": {
        "Black and European": H(BLK, EUR), "Black British": BLK, "Black/African American": "afd.african_american",
        "English/Welsh/Scottish/Northern Irish/British": BLK, "Ghanaian": "waf.ghanaian_unspecified", "Mixed Black": BLK,
        "Nigerian": "waf.nigerian_unspecified", "Other Black, Black unspecified": BLK, "Any other ethnic group": BLK,
    },
    "Mixed or Multiple ethnic groups": {
        "White and Black Caribbean": H(BRIT, "afd.afro_caribbean"), "White and Black African": H(BRIT, AFR),
        "White and Asian (unspecified)": H(BRIT, "sas.unspecified"), "White and Arab": H(BRIT, "mena.arab_unspecified"),
        "White and East Asian": H(BRIT, "eas.unspecified"), "White and North African or Middle Eastern": H(BRIT, "mena.unspecified"),
        "White and South Asian": H(BRIT, "sas.unspecified"), "Chinese and White": H(BRIT, "eas.han.unspecified"),
        "European and Black African": H(EUR, AFR), "European and Black Caribbean": H(EUR, "afd.afro_caribbean"),
        "European and North African or Middle Eastern": H(EUR, "mena.unspecified"), "Black and White (unspecified)": H(BRIT, BLK),
        "Black and European": H(BLK, EUR), "Asian (unspecified) and European": H(EUR, ASN), "South Asian and European": H(EUR, "sas.unspecified"),
        "Chinese and other Asian": H("eas.han.unspecified", ASN), "African/Arab": H(AFR, "mena.arab_unspecified"),
        "Anglo Indian": "mix.anglo_indian", "Caribbean": "mix.mixed_caribbean", "White Caribbean": "mix.mixed_caribbean",
        "Hispanic or Latin American": "mix.latino_unspecified", "South American": "mix.latino_unspecified", "Brazilian": "mix.latino_unspecified",
        "Mexican": "mix.mestizo_mex", "Mauritian/Seychellois/Maldivian/Sao Tomean/St Helenian": "mix.mauritian_creole",
        "Caribbean Asian": "sas.indo_caribbean",
        # Single-origin write-ins under "Mixed": the other part is unknown.
        "*": MIXED,
    },
    "Other ethnic group": {
        "English/Welsh/Scottish/Northern Irish/British": "unk.national_identity_only", "Other White, White unspecified": EUR,
        "Other Eastern European": "eeu.unspecified", "Other Mixed": MIXED,
    },
}
SCOTLAND = {
    "White: White Scottish": "nwe.scottish", "White: Other White British": BRIT, "White: White Irish": "nwe.irish",
    "White: Gypsy/ Traveller": "nwe.irish_traveller", "White: White Polish": "eeu.polish", "Other White": EUR,
    "Mixed or multiple ethnic group": MIXED,
    "Asian, Asian Scottish or Asian British: Pakistani, Pakistani Scottish or Pakistani British": "sas.pakistani_unspecified",
    "Asian, Asian Scottish or Asian British: Indian, Indian Scottish or Indian British": "sas.indian_unspecified",
    "Asian, Asian Scottish or Asian British: Bangladeshi, Bangladeshi Scottish or Bangladeshi British": "sas.bangladeshi_unspecified",
    "Asian, Asian Scottish or Asian British: Chinese, Chinese Scottish or Chinese British": "eas.han.unspecified",
    "Asian, Asian Scottish or Asian British: Other Asian": ASN,
    "African: African, African Scottish or African British": AFR, "African: Other African": AFR,
    "Caribbean or Black: Caribbean, Caribbean Scottish or Caribbean British": "afd.afro_caribbean",
    "Caribbean or Black: Black, Black Scottish or Black British": BLK, "Caribbean or Black: Other Caribbean or Black": BLK,
    "Other ethnic groups: Arab, Arab Scottish or Arab British": "mena.arab_unspecified", "Other ethnic groups: Other ethnic group": OTHER,
}
NORTHERN_IRELAND = {
    "White": "nwe.white_nir", "Irish Traveller": "nwe.irish_traveller", "Roma": "eeu.roma", "Indian": "sas.indian_unspecified",
    "Chinese": "eas.han.unspecified", "Filipino": "aun.filipino_unspecified", "Pakistani": "sas.pakistani_unspecified",
    "Arab": "mena.arab_unspecified", "Other Asian": ASN, "Black African": AFR, "Black Other": BLK, "Mixed": MIXED,
    "Other ethnicities": OTHER,
}
NATIONAL_ORIGIN = {"waf.", "bnt.", "horn.", "nsa."}


def resolve(code: str):
    part, rest = code.split("|", 1)
    if part == "SC":
        return SCOTLAND[rest]
    if part == "NI":
        return NORTHERN_IRELAND[rest]
    block, detail = rest.split("|", 1)
    t = BLOCK.get(block, {})
    if detail in t:
        return t[detail]
    if detail in COMMON:
        return COMMON[detail]
    if "*" in t:
        return t["*"]
    raise KeyError(code)


def main() -> None:
    import importlib.util
    spec = importlib.util.spec_from_file_location("gbr", HERE / "adapter.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    rows = []
    for code, label in mod.source_codes():
        m = resolve(code)
        pairs = [(m, 1.0)] if isinstance(m, str) else m
        for gid, share in pairs:
            conf = "high"
            note = ""
            if len(pairs) > 1:
                conf, note = "medium", "named two-group mix split 50/50 (brief section 5)"
            elif gid.startswith("unk.") or gid.endswith("unspecified"):
                conf, note = "medium", "origin or group not stated; unspecified leaf (rule 7)"
            if code.endswith("Gypsy or Irish Traveller"):
                conf, note = "low", "one census category covers Romanichal Gypsies and Irish Travellers; split 50/50 without a count"
            rows.append({"source_code": code, "source_label": label, "group_id": gid, "share": share,
                         "basis": "self_id", "confidence": conf, "note": note})
    with (HERE / "crosswalk.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        w.writeheader(); w.writerows(rows)
    print(len(rows), "rows")


if __name__ == "__main__":
    main()
