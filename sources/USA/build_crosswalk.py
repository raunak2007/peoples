"""Generate sources/USA/crosswalk.csv from the DDHC-A iterations list and ACS B04006 labels.

    python3 sources/USA/build_crosswalk.py

Source codes: "<block>|<group name>" where block is HISP (Hispanic origin), W, B, AIAN, A, NHPI,
SOR (detailed race groups, same code for "alone" and "alone or in any combination"), and
"ACS|<ancestry>" for ACS B04006 ancestries used to split White people with no write-in.
Regional (starred) groups are subtotals and are not crosswalked.
Rules for the 1,187 AIAN groups are keyword patterns (ALASKA_RULES, OTHER_RULES), falling back by region.
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RAW = ROOT / "data" / "raw" / "usa"
sys.path.insert(0, str(HERE))
from adapter import iterations  # noqa: E402

# ---------------------------------------------------------------- non-AIAN groups
# value: leaf, or (leaf, confidence, note)
MAP = {
    # Hispanic origin (ethnicity question)
    "HISP|Mexican": "mix.mestizo_mex",
    "HISP|Costa Rican": "mix.mestizo_cri",
    "HISP|Guatemalan": "mix.ladino_gtm",
    "HISP|Honduran": "mix.mestizo_hnd",
    "HISP|Nicaraguan": "mix.mestizo_nic",
    "HISP|Panamanian": "mix.mestizo_pan",
    "HISP|Salvadoran": "mix.mestizo_slv",
    "HISP|Other Central American": ("mix.latino_unspecified", "medium", "no leaf for other Central American origins"),
    "HISP|Argentinean": "edn.argentine",
    "HISP|Bolivian": "mix.mestizo_bol",
    "HISP|Chilean": "mix.mestizo_chl",
    "HISP|Colombian": "mix.mestizo_col",
    "HISP|Ecuadorian": "mix.mestizo_ecu",
    "HISP|Paraguayan": "mix.mestizo_pry",
    "HISP|Peruvian": "mix.mestizo_per",
    "HISP|Uruguayan": ("edn.blanco_ury", "medium", "national-origin answer; Uruguay's majority leaf"),
    "HISP|Venezuelan": ("mix.moreno_ven", "medium", "national-origin answer; Venezuela's majority leaf"),
    "HISP|Other South American": ("mix.latino_unspecified", "medium", "no leaf for other South American origins"),
    "HISP|Cuban": ("edn.blanco_cub", "low", "national-origin answer; no 'Cuban, unspecified' leaf, so Cuba's majority (white) leaf; wanted: mix.cuban_unspecified"),
    "HISP|Dominican": "mix.mestizo_dom",
    "HISP|Puerto Rican": "mix.puerto_rican",
    "HISP|Other Caribbean Hispanic": ("mix.latino_unspecified", "medium", ""),
    "HISP|Spaniard": "seu.spanish",
    "HISP|Spanish": ("mix.latino_unspecified", "medium", "US 'Spanish' answer, alt name of the leaf"),
    "HISP|Spanish American": ("mix.latino_unspecified", "medium", ""),
    "HISP|All other Hispanic or Latino, not specified": "mix.latino_unspecified",
    "HISP|Hispanic": "mix.latino_unspecified",
    "HISP|Latino(a)": "mix.latino_unspecified",
    "HISP|Afro Latino(a)": ("afd.unspecified", "medium", "Afro-Latino with no origin country"),
    "HISP|Garifuna": "afd.garifuna",
    # White
    "W|Albanian": "seu.albanian_people", "W|Alsatian": "nwe.french_people", "W|Andorran": "seu.andorran",
    "W|Armenian": "iac.armenian_people", "W|Austrian": "nwe.austrian", "W|Azerbaijani": "iac.azerbaijani",
    "W|Basque": "seu.basque_people", "W|Belarusian": "eeu.belarusian", "W|Belgian": "nwe.belgian",
    "W|Bosnian and Herzegovinian": ("eeu.bosniak", "low", "national-origin answer; Bosnia's largest group"),
    "W|British": "nwe.british_unspecified", "W|British Islander": "nwe.british_unspecified",
    "W|Bulgarian": "eeu.bulgarian", "W|Carpatho Rusyn": "eeu.rusyn", "W|Celtic": ("nwe.unspecified", "medium", ""),
    "W|Cornish": "nwe.cornish", "W|Croatian": "eeu.croat", "W|Cypriot": "seu.cypriot_unspecified", "W|Czech": "eeu.czech",
    "W|Danish": "nwe.danish", "W|Dutch": "nwe.dutch_people", "W|English": "nwe.english", "W|Estonian": "nwe.estonian",
    "W|Faroe Islander": "nwe.faroese", "W|Finnish": "nwe.finnish", "W|French": "nwe.french_people", "W|Frisian": "nwe.frisian",
    "W|Georgian": "iac.georgian", "W|German": "nwe.german_people", "W|Greek": "seu.greek_people",
    "W|Hungarian": "eeu.hungarian_people", "W|Icelandic": "nwe.icelandic", "W|Irish": "nwe.irish", "W|Italian": "seu.italian_people",
    "W|Kosovan": ("seu.albanian_people", "low", "national-origin answer; Kosovo's majority"), "W|Lapp": "nwe.sami_people",
    "W|Latvian": "eeu.latvian", "W|Liechtensteiner": "nwe.liechtensteiner", "W|Lithuanian": "eeu.lithuanian",
    "W|Luxembourger": "nwe.luxembourger", "W|Macedonian": "eeu.macedonian", "W|Maltese": "seu.maltese", "W|Manx": "nwe.manx",
    "W|Moldovan": "eeu.moldovan", "W|Monegasque": "nwe.monegasque", "W|Montenegrin": "eeu.montenegrin",
    "W|Northern Irelander": ("nwe.white_nir", "medium", ""), "W|Norwegian": "nwe.norwegian", "W|Polish": "eeu.polish",
    "W|Portuguese": "seu.portuguese", "W|Roma": "eeu.roma", "W|Romanian": "eeu.romanian", "W|Russian": "eeu.russian",
    "W|Scandinavian": "nwe.scandinavian", "W|Scots-Irish": "nwe.ulster_scots", "W|Scottish": "nwe.scottish", "W|Serbian": "eeu.serb",
    "W|Slavic": "eeu.slavic_unspecified", "W|Slovak": "eeu.slovak", "W|Slovenian": "eeu.slovene", "W|Swedish": "nwe.swedish",
    "W|Swiss": "nwe.swiss", "W|Tatar": "tms.tatar.unspecified", "W|Turkish": "iac.turkish", "W|Ukrainian": "eeu.ukrainian",
    "W|Welsh": "nwe.welsh", "W|Other European": ("nwe.european_unspecified", "medium", ""),
    "W|Algerian": "mena.algerian_unspecified", "W|Arab": "mena.arab_unspecified", "W|Assyrian": "mena.assyrian",
    "W|Bahraini": "mena.bahraini", "W|Berber": "mena.amazigh_unspecified", "W|Chaldean": "mena.assyrian",
    "W|Egyptian": "mena.egyptian.unspecified", "W|Emirati": "mena.emirati", "W|Iranian": "iac.iranian_unspecified",
    "W|Iraqi": ("mena.iraqi_arab", "medium", "national-origin answer; Iraq's majority"),
    "W|Israeli": ("mena.jewish_unspecified", "medium", "national-origin answer; Israel's majority"),
    "W|Jordanian": "mena.jordanian", "W|Kurdish": "iac.kurd", "W|Kuwaiti": "mena.kuwaiti", "W|Lebanese": "mena.lebanese.unspecified",
    "W|Libyan": "mena.libyan_arab", "W|Moroccan": "mena.moroccan_unspecified", "W|Omani": "mena.omani",
    "W|Palestinian": "mena.palestinian", "W|Qatari": "mena.qatari", "W|Saudi": "mena.saudi", "W|Syriac": "mena.assyrian",
    "W|Syrian": "mena.syrian", "W|Tunisian": "mena.tunisian_arab", "W|Yazidi": "iac.yazidi", "W|Yemeni": "mena.yemeni",
    "W|Other Middle Eastern or North African": "mena.unspecified",
    "W|Afrikaner": "edn.afrikaner", "W|Australian": "edn.australian", "W|Cajun": "edn.cajun", "W|Canadian": "edn.canadian",
    "W|French Canadian": "edn.french_canadian", "W|Greenlandic": ("ind.inuit", "low", "Greenlandic (Kalaallit)"),
    "W|New Zealander": "edn.new_zealander", "W|Pennsylvania German": "edn.pennsylvania_dutch",
    "W|Other White, specified": ("edn.white_usa", "medium", "write-ins such as 'White' or 'Caucasian'"),
    "W|Other White, not specified": ("edn.white_usa", "medium", "White checkbox, no write-in; split by ACS ancestry where available"),
    # Black
    "B|African American": "afd.african_american",
    "B|Angolan": "bnt.angolan_unspecified", "B|Beninese": "waf.beninese_unspecified", "B|Bisseau-Guinean": "waf.bissau_guinean_unspecified",
    "B|Burkinabe": "waf.burkinabe_unspecified", "B|Burundian": "bnt.barundi", "B|Cameroonian": "bnt.cameroonian_unspecified",
    "B|Central African": "waf.central_african_unspecified", "B|Chadian": "nsa.chadian_unspecified",
    "B|Congolese": ("bnt.congolese_drc_unspecified", "medium", "DRC and Congo-Brazzaville not separated; DRC is larger"),
    "B|Djiboutian": "horn.djiboutian_unspecified", "B|Equatorial Guinean": "bnt.equatoguinean_unspecified",
    "B|Eritrean": "horn.eritrean_unspecified", "B|Ethiopian": "horn.ethiopian_unspecified", "B|Gabonese": "bnt.gabonese_unspecified",
    "B|Gambian": "waf.gambian_unspecified", "B|Ghanaian": "waf.ghanaian_unspecified", "B|Guinean": "waf.guinean_unspecified",
    "B|Ivoirian": "waf.ivorian_unspecified", "B|Kenyan": "bnt.kenyan_unspecified", "B|Liberian": "waf.liberian_unspecified",
    "B|Malagasy": "aun.malagasy_unspecified", "B|Malawian": "bnt.malawian_unspecified", "B|Malian": "waf.malian_unspecified",
    "B|Motswana": "bnt.tswana", "B|Mozambican": "bnt.mozambican_unspecified", "B|Namibian": "bnt.namibian_unspecified",
    "B|Nigerian (Nigeria)": "waf.nigerian_unspecified", "B|Nigerien (Niger)": "waf.nigerien_unspecified",
    "B|Rwandan": "bnt.banyarwanda", "B|Senegalese": "waf.senegalese_unspecified", "B|Sierra Leonean": "waf.sierra_leonean_unspecified",
    "B|Somali": "horn.somali", "B|South African": "bnt.black_south_african_unspecified",
    "B|South Sudanese": "nsa.south_sudanese_unspecified",
    "B|Sudanese": ("mena.sudanese_arab", "low", "national-origin answer; Sudan's majority; many Black Sudanese Americans are not Arab"),
    "B|Swazi": "bnt.swazi", "B|Tanzanian": "bnt.tanzanian_unspecified", "B|Togolese": "waf.togolese_unspecified",
    "B|Ugandan": "bnt.ugandan_unspecified", "B|Zambian": "bnt.zambian_unspecified", "B|Zimbabwean": "bnt.zimbabwean_unspecified",
    "B|Other Sub-Saharan African": "unk.african_unspecified",
    "B|Anguillan": "afd.anguillian", "B|Antiguan and Barbudan": "afd.antiguan", "B|Bahamian": "afd.bahamian",
    "B|Barbadian": "afd.barbadian", "B|British Virgin Islander": "afd.virgin_islander", "B|Dominica Islander": "afd.dominica",
    "B|Grenadian": "afd.grenadian", "B|Haitian": "afd.haitian", "B|Jamaican": "afd.jamaican", "B|Kittian and Nevisian": "afd.kittitian",
    "B|Montserratian": "afd.montserratian", "B|St. Lucian": "afd.saint_lucian", "B|Trinidadian and Tobagonian": "afd.afro_trinidadian",
    "B|U.S. Virgin Islander": "afd.virgin_islander", "B|Vincentian": "afd.vincentian", "B|West Indian": "afd.afro_caribbean",
    "B|Other Caribbean": "afd.afro_caribbean",
    "B|Other Black or African American, specified": ("afd.unspecified", "medium", "write-ins such as 'Black'"),
    "B|Other Black or African American, not specified": ("afd.unspecified", "medium", "Black checkbox, no write-in (rule 7: unspecified leaf under the best-known parent)"),
    # Asian
    "A|Chinese, except Taiwanese": ("eas.han.unspecified", "medium", "national-origin answer; China's majority"),
    "A|Hmong": "msea.hmong", "A|Japanese": "eas.japanese", "A|Korean": "eas.korean_people",
    "A|Mongolian": "tms.mongol.unspecified", "A|Taiwanese": "eas.taiwanese", "A|Other East Asian": "eas.other",
    "A|Afghan": "iac.afghan_unspecified", "A|Kazakh": "tms.kazakh", "A|Kyrgyz": "tms.kyrgyz", "A|Tajik": "iac.tajik",
    "A|Turkmen": "tms.turkmen", "A|Uzbek": "tms.uzbek", "A|Other Central Asian": "tms.unspecified",
    "A|Asian Indian": "sas.indian_unspecified", "A|Bangladeshi": "sas.bangladeshi_unspecified",
    "A|Bhutanese": ("sas.nepali", "medium", "Bhutanese Americans are mostly Lhotshampa (Nepali-speaking) refugees"),
    "A|Maldivian": "sas.dhivehi", "A|Nepalese": "sas.nepalese_unspecified", "A|Pakistani": "sas.pakistani_unspecified",
    "A|Sikh": ("sas.punjabi", "medium", "religion answer; Sikhs do not get a leaf (brief section 5)"),
    "A|Sindhi": "sas.sindhi", "A|Sri Lankan": "sas.sri_lankan_unspecified", "A|Other South Asian": "sas.unspecified",
    "A|Bruneian": "aun.malay", "A|Burmese": "tbu.burmese_unspecified", "A|Cambodian": "msea.khmer",
    "A|Filipino": "aun.filipino_unspecified", "A|Indonesian": "aun.indonesian_unspecified", "A|Laotian": "msea.laotian_unspecified",
    "A|Malaysian": ("aun.malay", "low", "national-origin answer; Malaysia's majority"), "A|Mien": "msea.yao",
    "A|Singaporean": ("eas.han.unspecified", "low", "national-origin answer; Singapore's majority"),
    "A|Thai": "msea.thai", "A|Vietnamese": "msea.viet", "A|Other Southeast Asian": "msea.unspecified",
    "A|Buryat": "tms.buryat", "A|Kalmyk": "tms.kalmyk", "A|Kuki": "tbu.kuki", "A|Lahu": "tbu.lahu", "A|Malay": "aun.malay",
    "A|Mizo": "tbu.mizo", "A|Pashtun": "iac.pashtun", "A|Tai Dam": "msea.tai_dam", "A|Timorese": ("aun.other_eastern_indonesia", "low", ""),
    "A|Other Asian, specified": "unk.asian_unspecified", "A|Other Asian, not specified": "unk.asian_unspecified",
    # NHPI
    "NHPI|Cook Islander": "aun.cook_islands_maori", "NHPI|Easter Islander": "aun.rapa_nui", "NHPI|French Polynesian": "aun.tahitian",
    "NHPI|Maori": "aun.maori", "NHPI|Native Hawaiian": "aun.native_hawaiian", "NHPI|Niuean": "aun.niuean", "NHPI|Rotuman": "aun.rotuman",
    "NHPI|Samoan": "aun.samoan", "NHPI|Tahitian": "aun.tahitian", "NHPI|Tongan": "aun.tongan", "NHPI|Tokelauan": "aun.tokelauan",
    "NHPI|Tuvaluan": "aun.tuvaluan", "NHPI|Wallisian and Futunan": "aun.wallisian", "NHPI|Other Polynesian": "aun.other_polynesian",
    "NHPI|Carolinian": "aun.carolinian", "NHPI|Chamorro": "aun.chamorro", "NHPI|Chuukese": "aun.chuukese",
    "NHPI|Guamanian": "aun.chamorro", "NHPI|I-Kiribati": "aun.i_kiribati", "NHPI|Kosraean": "aun.kosraean",
    "NHPI|Marshallese": "aun.marshallese", "NHPI|Nauruan": "aun.nauruan", "NHPI|Northern Mariana Islander": ("aun.chamorro", "medium", ""),
    "NHPI|Palauan": "aun.palauan", "NHPI|Pohnpeian": "aun.pohnpeian", "NHPI|Saipanese": ("aun.chamorro", "medium", ""),
    "NHPI|Yapese": "aun.yapese", "NHPI|Other Micronesian": "aun.other_micronesian", "NHPI|Fijian": "pma.itaukei",
    "NHPI|Papua New Guinean": "pma.papua_new_guinean", "NHPI|Solomon Islander": "pma.solomon_islander",
    "NHPI|Ni-Vanuatu": "pma.ni_vanuatu", "NHPI|New Caledonian": "pma.kanak", "NHPI|Other Melanesian": "pma.other",
    "NHPI|Other Native Hawaiian and Other Pacific Islander, not specified": "aun.pacific_islander_unspecified",
    # Some Other Race
    "SOR|Aruban": "mix.aruban", "SOR|Belizean": ("mix.mestizo_blz", "low", "national-origin answer; Belize's largest group"),
    "SOR|Bermudan": "afd.bermudian", "SOR|Brazilian": ("mix.pardo_bra", "low", "national-origin answer; Brazil's largest group"),
    "SOR|Cabo Verdean": "mix.cape_verdean", "SOR|Comorian": "bnt.comorian.unspecified",
    "SOR|Cayman Islander": ("mix.mixed_caribbean", "low", ""), "SOR|Guyanese": ("sas.indo_caribbean", "low", "national-origin answer; Guyana's largest group"),
    "SOR|Mauritanian": ("mena.haratin", "low", "national-origin answer; Mauritania's largest group"),
    "SOR|Surinamese": ("sas.indo_caribbean", "low", "national-origin answer; Suriname's largest group"),
    "SOR|Biracial": "mix.unspecified", "SOR|Mixed": "mix.unspecified", "SOR|Multiracial": "mix.unspecified",
    "SOR|Other Multiracial/Multiethnic responses": "mix.unspecified",
    "SOR|Hispanic": "mix.latino_unspecified", "SOR|Latin American": "mix.latino_unspecified", "SOR|Mexican": "mix.mestizo_mex",
    "SOR|Puerto Rican": "mix.puerto_rican", "SOR|Cuban": "edn.blanco_cub",
    "SOR|All other Hispanic, Latino, or Spanish responses": "mix.latino_unspecified",
    "SOR|Other Some Other Race, specified": "unk.other_unspecified",
    "SOR|Other Some Other Race, not specified": "unk.other_unspecified",
}

# ACS B04006 ancestries used for White people with no write-in (others are not used).
ACS = {
    "Alsatian": "nwe.french_people", "American": "edn.american", "Australian": "edn.australian", "Austrian": "nwe.austrian",
    "Basque": "seu.basque_people", "Belgian": "nwe.belgian", "British": "nwe.british_unspecified", "Bulgarian": "eeu.bulgarian",
    "Cajun": "edn.cajun", "Canadian": "edn.canadian", "Carpatho Rusyn": "eeu.rusyn", "Celtic": "nwe.unspecified",
    "Croatian": "eeu.croat", "Cypriot": "seu.cypriot_unspecified", "Czech": "eeu.czech", "Czechoslovakian": "eeu.czechoslovak",
    "Danish": "nwe.danish", "Dutch": "nwe.dutch_people", "Eastern European": "eeu.unspecified", "English": "nwe.english",
    "Estonian": "nwe.estonian", "European": "nwe.european_unspecified", "Finnish": "nwe.finnish",
    "French (except Basque)": "nwe.french_people", "French Canadian": "edn.french_canadian", "German": "nwe.german_people",
    "German Russian": "nwe.german_people", "Greek": "seu.greek_people", "Hungarian": "eeu.hungarian_people",
    "Icelander": "nwe.icelandic", "Irish": "nwe.irish", "Italian": "seu.italian_people", "Latvian": "eeu.latvian",
    "Lithuanian": "eeu.lithuanian", "Luxembourger": "nwe.luxembourger", "Macedonian": "eeu.macedonian", "Maltese": "seu.maltese",
    "New Zealander": "edn.new_zealander", "Northern European": "nwe.unspecified", "Norwegian": "nwe.norwegian",
    "Pennsylvania German": "edn.pennsylvania_dutch", "Polish": "eeu.polish", "Portuguese": "seu.portuguese",
    "Romanian": "eeu.romanian", "Russian": "eeu.russian", "Scandinavian": "nwe.scandinavian", "Scotch-Irish": "nwe.ulster_scots",
    "Scottish": "nwe.scottish", "Serbian": "eeu.serb", "Slavic": "eeu.slavic_unspecified", "Slovak": "eeu.slovak",
    "Slovene": "eeu.slovene", "Soviet Union": "eeu.unspecified", "Swedish": "nwe.swedish", "Swiss": "nwe.swiss",
    "Ukrainian": "eeu.ukrainian", "Welsh": "nwe.welsh", "Yugoslavian": "eeu.unspecified", "Albanian": "seu.albanian_people",
}

# ---------------------------------------------------------------- AIAN groups
ALASKA_RULES = [
    (r"\bTlingit|Sealaska|Yakutat|Angoon|Chilkat|Chilkoot|Hoonah|Sitka|Douglas Indian|Wrangell|Petersburg|Klawock|Craig Tribal|Organized Village of Kake|Kasaan|Saxman|Skagway|Ketchikan|Pelican|Tenakee", "ind.tlingit"),
    (r"Haida|Hydaburg", "ind.haida"),
    (r"Tsimshian|Metlakatla", "ind.tsimshian"),
    (r"Inupiat|Inupiaq|Arctic Slope|Barrow|Kotzebue|Nana |Kawerak|Bering Straits|Point Hope|Point Lay|Wainwright|Nuiqsut|Kaktovik|Atqasuk|Anaktuvuk|Kivalina|Noatak|Kiana|Ambler|Shungnak|Kobuk|Noorvik|Selawik|Buckland|Deering|Shishmaref|Wales|Diomede|Teller|Brevig|Mary's Igloo|King Island|Nome Eskimo|Council|White Mountain|Golovin|Chinik|Elim|Koyuk|Shaktoolik|Unalakleet|Solomon", "ind.inupiat"),
    (r"Greenland|^Inuit$", "ind.inuit"),
    (r"Siberian Yupik|Gambell|Savoonga", "ind.yupik"),
    (r"Yup'ik|Yupiit|Calista|Akiachak|Akiak|Algaaciq|Asa'carsarmiut|Chevak|Chuloonawick|Emmonak|Hooper Bay|Kasigluk|Kipnuk|Kongiganak|Kwigillingok|Kwinhagak|Marshall|Mekoryuk|Napaimute|Napakiak|Napaskiak|Newtok|Nightmute|Nunam Iqua|Nunapitchuk|Nunakauyarmiut|Kwethluk|Orutsararmiut|Oscarville|Pilot Station|Pitka's Point|Platinum|Scammon Bay|Tuluksak|Tuntutuliak|Tununak|Umkumiut|Alakanuk|Aniak|Atmautluak|Bill Moore's|Chefornak|Kalskag|Kotlik|Ohogamiut|Saint Michael|Stebbins|Eek|Goodnews Bay|Togiak|Twin Hills|Manokotak|Aleknagik|Ekwok|Koliganek|New Stuyahok|Ekuk|Curyung|Chuathbaluk|Iqugmuit|Russian Mission|Paimiut|Hamilton|Georgetown|Red Devil|Sleetmute|Stony River|Crooked Creek|Lime Village", "ind.yupik"),
    (r"Eskimo", "ind.yupik"),
    (r"Alutiiq|Sugpiaq|Koniag|Kodiak|Afognak|Akhiok|Karluk|Larsen Bay|Old Harbor|Ouzinkie|Port Lions|Kaguyak|Sun'aq|Tangirnaq|Chugach|Chanega|Chenega|Nanwalek|Port Graham|Tatitlek|Eyak|Seldovia|Chignik|Perryville|Ivanof|Kanatak|Egegik|Ugashik|Pilot Point|Port Heiden|Naknek|King Salmon|Levelock|Igiugig|Kokhanok|Newhalen|Pedro Bay|Iliamna|Clarks Point|Portage Creek|Bristol Bay$|Ninilchik|Salamatof", "ind.sugpiaq"),
    (r"Aleut|Unangan|Atka|Akutan|Nikolski|Unga|Belkofski|False Pass|Nelson Lagoon|Pauloff|Qagan|Qawalangin|Saint George|Saint Paul|King Cove|Agdaagux", "ind.unangan"),
    (r"Athabascan|Athapaskan|Ahtna|Doyon|Tanana|Gwich|Arctic Village|Venetie|Fort Yukon|Chalkyitsik|Birch Creek|Beaver Village|Circle|Eagle|Northway|Tetlin|Tanacross|Dot Lake|Healy Lake|Tok$|Mentasta|Cheesh-Na|Slana|Gulkana|Gakona|Tazlina|Chitina|Kluti Kaah|Copper River|Cantwell|Nenana|Minto|Stevens|Rampart|Manley|Huslia|Hughes|Allakaket|Alatna|Evansville|Koyukuk|Galena|Ruby|Nulato|Kaltag|Anvik|Grayling|Shageluk|Holy Cross|McGrath|Nikolai|Takotna|Telida|Lake Minchumina|Nondalton|Knik|Eklutna|Chickaloon|Tyonek|Kenaitze|Cook Inlet|Wiseman|Alanvik|Alexander|Dene|Dogrib|Kaska|Carcross|Liard|Ache Dene|Tahltan|Carrier|Chilcotin|Sarcee|Tsuut'ina|Oregon Athabascan", "ind.dene"),
]
# Alaska rules apply only to groups under the "Alaska Native" header; the rest only outside it.
OTHER_RULES = [
    (r"Dene|Dogrib|Kaska|Carcross|Liard|Tahltan|Carrier|Chilcotin|Sarcee|Tsuut'ina|Athabascan|Gwich", "ind.dene"),
    (r"Tlingit", "ind.tlingit"),
    (r"Haida", "ind.haida"),
    (r"Navajo", "ind.navajo"),
    (r"Hopi", "ind.hopi"),
    (r"Pueblo|Ohkay Owingeh|Zuni|Kewa|Isleta|Tiwa|Piro Manso", "ind.pueblo"),
    (r"Apache|Lipan", "ind.apache"),
    (r"Tohono O'odham|Papago|Ak-Chin", "ind.tohono_oodham"),
    (r"Pima|Gila River|Salt River", "ind.pima"),
    (r"Yaqui", "ind.yaqui"),
    (r"Yuma|Quechan|Mohave|Mojave|Hualapai|Havasupai|Yavapai|Kumeyaay|Diegueno|Cocopah|Maricopa|Iipay|Jamul|Ewiiaapaayp|Capitan Grande|Barona|Viejas|Inaja|Manzanita|La Posta|Campo|Mesa Grande|San Pasqual|Sycuan|Cochimi", "ind.yuman"),
    (r"Paiute|Malheur", "ind.paiute"),
    (r"Shoshone|Goshute|Timbisha|Te-Moak|Duckwater|Ely |Yomba|Lemhi|Bannock", "ind.shoshone"),
    (r"\bUte\b|Uintah", "ind.ute"),
    (r"Comanche", "ind.comanche"),
    (r"Kiowa", "ind.kiowa"),
    (r"Osage", "ind.osage"),
    (r"Cheyenne(?! River)", "ind.cheyenne"),
    (r"Arapaho", "ind.arapaho"),
    (r"Crow Tribe|Crow$", "ind.crow"),
    (r"Blackfeet|Blackfoot|Siksika|Piegan", "ind.blackfoot"),
    (r"Assiniboine|Stone$|Nakoda|Carry the Kettle", "ind.nakoda"),
    (r"Sioux|Lakota|Dakota|Oglala|Spirit Lake|Sisseton|Mdewakanton|Wahpekute|Wazhaza|Yankton|Prairie Island|Upper Sioux|Lower Sioux|Teton|Brule|Santee Sioux|Flandreau|Oyate", "ind.lakota_dakota"),
    (r"Cherokee|Keetoowah|Chickamauga|Ani-Yun|Cher-O-Creek|Echota", "ind.cherokee"),
    (r"Choctaw", "ind.choctaw"),
    (r"Chickasaw", "ind.chickasaw"),
    (r"Seminole|Miccosukee", "ind.seminole"),
    (r"Muscogee|Mvskoke|Creek|Alabama Quassarte|Kialegee|Thlopthlocco|Tuckabachee|Ma-Chis|Coushatta|Alabama-Coushatta", "ind.muscogee"),
    (r"Lumbee", "ind.lumbee"),
    (r"Houma|Pointe Au-Chien", "ind.houma"),
    (r"Chippewa Cree|Cree|Opaskwayak|Saddle Lake|Peepeekisis|Sucker Creek|Red Earth|Kahkewistahaw|Cowessess|Keeseekoose|Sakimay|Beardys|Big Cove", "ind.cree"),
    (r"Saulteaux|Saulteau|Brokenhead|Peguis|Roseau River|Long Plain|Fort Alexander|Lake Manitoba|Lake St. Martin|Fisher River|Ebb and Flow|Waywayseecappo|Sandy Bay|Pine Creek|Cote First|White Bear|Buffalo Point", "ind.saulteaux"),
    (r"Chippewa|Ojibw|Leech Lake|White Earth|Red Lake|Mille Lacs|Fond du Lac|Bois Forte|Grand Portage|Bad River|Lac Courte|Lac du Flambeau|Lac Vieux|Lake Superior|Red Cliff|Sokaogon|St. Croix|Bay Mills|Keweenaw|Saginaw|Turtle Mountain|Little Shell|Minnesota Chippewa|Mississaugas|Wikwemikong|Walpole|Garden River|Batchewana|Rainy River|Couchiching|Seine River|Big Grassy|Eagle Lake|Wabauskang|Grassy Narrows|Gull Bay|Whitefish Lake|Serpent River|Matachewan|Stanjikoming|Curve Lake|Alderville|Beausoleil|Wasauksing|Saugeen|Hiawatha|Kitigan|Wolf Lake|Nipissing|Algonquins", "ind.ojibwe"),
    (r"Ottawa|Odawa", "ind.odawa"),
    (r"Potawatomi|Pottawatomi", "ind.potawatomi"),
    (r"Menominee", "ind.menominee"),
    (r"Ho-Chunk|Winnebago", "ind.ho_chunk"),
    (r"Kickapoo", "ind.kickapoo"),
    (r"Shawnee", "ind.shawnee"),
    (r"Delaware|Lenape|Lenni|Munsee|Ramapough|Nanticoke Lenni|Stockbridge|Mohican", "ind.lenape"),
    (r"Mohawk|Kahnawake|Kanesatake|Gibson Band", "ind.haudenosaunee.mohawk"),
    (r"Oneida", "ind.haudenosaunee.oneida"),
    (r"Seneca", "ind.haudenosaunee.seneca"),
    (r"Onondaga", "ind.haudenosaunee.onondaga"),
    (r"Cayuga", "ind.haudenosaunee.cayuga"),
    (r"Tuscarora", "ind.haudenosaunee.tuscarora"),
    (r"Iroquois|Six Nations|Five Nations", "ind.haudenosaunee.unspecified"),
    (r"Huron|Wendat|Wyandot", "ind.wendat"),
    (r"Abenaki|Odanak|Koasek|Nulhegan|Elnu", "ind.abenaki"),
    (r"Micmac|Mi'Gmaq|Mi'kmaq|Aroostook|Eskasoni|Listuguj|Millbrook|Lennox Island|Acadia Band", "ind.mikmaq"),
    (r"Maliseet|Passamaquoddy|Indian Township|Pleasant Point|Tobique|Kingsclear|Woodstock", "ind.wolastoqiyik"),
    (r"Innu|Montagnais|Naskapi", "ind.innu"),
    (r"Attikamek|Tete De Boule", "ind.atikamekw"),
    (r"Algonquin", "ind.algonquin"),
    (r"Yakama|Yakima", "ind.yakama"),
    (r"Colville", "ind.colville"),
    (r"Salish|Puget Sound|Lummi|Nooksack|Swinomish|Skagit|Samish|Tulalip|Snohomish|Snoqualmie|Stillaguamish|Sauk-Suiattle|Suquamish|Muckleshoot|Puyallup|Nisqually|Squaxin|Skokomish|S'Klallam|Klallam|Elwha|Duwamish|Steilacoom|Kikiallus|Skykomish|Chehalis|Cowlitz|Spokane|Kalispel|Coeur D'Alene|Wenatchee|Shuswap|Kamloops|Thompson|Lillooet|Sto:lo|Musqueam|Squamish|Sechelt|Cowichan|Songhees|Esquimalt|Tsartlip|Tsawout|Pauquachin|Tseycum|Malahat|Penelakut|Chemainus|Nanaimo|Nanoose|Similkameen|Osoyoos|Penticton|Interior Salish|Bella Coola|Nuxalk|Bonaparte|Skeetchestn|Bridge River|Seton Lake|Xaxli'p|N'Quatqua|Lower Nicola|Coldwater|Boston Bar|Kanaka Bar|Spuzzum|Cheam|Seabird|Skowkale|Skwah|Skway|Soowahlie|Lakahahmen|Skawahlook|Hope Band|North Thompson|Little Shuswap|Alexandria|Caldwell|Skookum|Kamloops|Quinault|Tillamook|Shoalwater", "ind.salish"),
    (r"Kwakiutl|Kwakwaka|Namgis|Cape Mudge|Campbell River|Comox|Klahoose|Kitamaat|Heiltsuk", "ind.kwakwakawakw"),
    (r"Nuu-chah-nulth|Nootka|Ahousaht|Clayoquot|Hesquiaht|Kyuquot|Ohiaht|Toquaht|Uchucklesaht|Ucluelet|Ditidaht|Pacheedaht|Makah", "ind.nuu_chah_nulth"),
    (r"Nisga'a", "ind.nisgaa"),
    (r"Gitksan", "ind.gitxsan"),
    (r"Metis", "mix.metis"),
    (r"Aztec|Nahua|Toltec", "ind.nahua"),
    (r"Mixtec", "ind.mixtec"), (r"Zapotec", "ind.zapotec"), (r"Purepecha|Tarasco", "ind.purepecha"),
    (r"Triqui", "ind.triqui"), (r"Otomi", "ind.otomi"), (r"Mazahua", "ind.mazahua"), (r"Mazatec", "ind.mazatec"),
    (r"Chinantec", "ind.chinantec"), (r"Chatino", "ind.chatino"), (r"Amuzgo", "ind.amuzgo"), (r"Cuicatec", "ind.cuicatec"),
    (r"Huastec", "ind.teenek"), (r"Huave", "ind.huave"), (r"Huichol", "ind.wixarika"), (r"^Cora$", "ind.cora"),
    (r"Tarahumara", "ind.raramuri"), (r"Tepehua", "ind.tepehua"), (r"Tequistlatec", "ind.chontal_oaxaca"),
    (r"Tlapanec", "ind.mephaa"), (r"Tojolabal", "ind.tojolabal"), (r"Tzeltal", "ind.tseltal"), (r"Tzotzil", "ind.tsotsil"),
    (r"^Zoque$", "ind.zoque"), (r"Popoluca", "ind.popoluca"), (r"^Mixe$", "ind.mixe"), (r"Lacandon", "ind.lacandon"),
    (r"Chocho", "ind.popoloca"),
    (r"Mexican American Indian|Mexican Indian", "ind.mexican_indigenous_unspecified"),
    (r"Cakchiquel", "ind.kaqchikel"), (r"Kanjobal", "ind.qanjobal"), (r"Kekchi", "ind.qeqchi"), (r"Quiche", "ind.kiche"),
    (r"Kuna", "ind.guna"), (r"Guaymi", "ind.ngabe"), (r"^Choco$", "ind.embera"), (r"Lenca", "ind.lenca"),
    (r"Miskito", "ind.miskitu"), (r"Sumo", "ind.mayangna"), (r"^Rama$", "ind.rama"), (r"Pipil|Salvadoran Indian", "ind.pipil"),
    (r"^Maya$|Mayan|Maya Central|Central American Indian|Guatemalan Indian|Honduran Indian|Belizean Indian|Costa Rican Indian|Nicaraguan Indian|Panamanian Indian", "ind.central_american_indigenous_unspecified"),
    (r"Quechua|Inca", "ind.quechua"), (r"Quichua", "ind.kichwa.unspecified"), (r"Aymara", "ind.aymara"),
    (r"Mapuche", "ind.mapuche"), (r"Tehuelche", "ind.tehuelche"), (r"Guarani|Ache Indian", "ind.guarani.unspecified"),
    (r"Arawak", "ind.lokono"), (r"Guyanese South American", "ind.amerindian_guy"),
    (r"Taino|Puerto Rican Indian|Dominican Indian|Cuban Indian", "ind.taino"), (r"^Carib$", "ind.kalinago"),
    (r"Canadian Indian|French American Indian|Chippewa/Ojibwe Canadian", "ind.first_nations_unspecified"),
]
REGION_FALLBACK = {
    "Alaska Native": ("ind.alaska_native_unspecified", "low", "Alaska Native village or corporation whose people could not be identified by name"),
    "American Indian": ("ind.other_north_american", "medium", "tribe with no own leaf"),
    "Canadian Indian and French American Indian": ("ind.other_north_american", "medium", "First Nation with no own leaf"),
    "Central American Indian (all tribes)": ("ind.central_american_indigenous_unspecified", "medium", ""),
    "Mexican Indian (all tribes)": ("ind.other_mesoamerican", "medium", ""),
    "South American Indian (all tribes)": ("ind.south_american_indigenous_unspecified", "medium", ""),
    "Caribbean Indian (all tribes)": ("ind.other_isthmo_caribbean", "medium", ""),
    "Mesoamerican Indian (all tribes)": ("ind.other_mesoamerican", "medium", ""),
}
SPECIAL_AIAN = {
    "American Indian and Alaska Native, not specified": ("ind.american_indian_unspecified", "medium", "AIAN checkbox, no tribe"),
    "American Indian, not specified": "ind.american_indian_unspecified",
    "Alaska Native, not specified": "ind.alaska_native_unspecified",
    "Tribal responses, not elsewhere classified": "ind.other_north_american",
    "Spanish American Indian": "ind.south_american_indigenous_unspecified",
    "South American Indian": "ind.south_american_indigenous_unspecified",
    "Caribbean Indian": "ind.other_isthmo_caribbean",
    "Other Mesoamerican Indian": "ind.other_mesoamerican",
    "Mexican Indian, not elsewhere classified": "ind.mexican_indigenous_unspecified",
    "Healy Lake Village": "ind.dene",
    "Nahua": "ind.pipil",  # listed under Central American Indian
}


def aian_leaf(name: str, region: str):
    if name in SPECIAL_AIAN:
        return SPECIAL_AIAN[name]
    for pat, leaf in (ALASKA_RULES if region == "Alaska Native" else OTHER_RULES):
        if re.search(pat, name):
            return leaf
    return REGION_FALLBACK[region]


def rows():
    it = iterations()
    out = []
    for r in it[(it.form != "aoic") & ~it.regional].itertuples():
        code = f"{r.block}|{r.name}"
        if r.block == "AIAN":
            v = aian_leaf(r.name, r.region)
            basis = "race" if "not specified" in r.name or r.name.startswith("American Indian and Alaska") else "self_id"
        else:
            if code not in MAP:
                raise KeyError(code)
            v = MAP[code]
            basis = "race" if ("not specified" in r.name or ", specified" in r.name) else "self_id"
        leaf, conf, note = (v, "high", "") if isinstance(v, str) else v
        out.append((code, r.name, leaf, 1.0, basis, conf, note))
    for k, v in ACS.items():
        out.append((f"ACS|{k}", k, v, 1.0, "ancestry", "medium", "ACS 5-year ancestry share, used only for White people with no write-in"))
    return out


PRI_EXTRA = [
    ("PR|White, Puerto Rican origin", "Puerto Rican origin, White alone (Puerto Rico)", "edn.white_pri", 1.0, "race", "medium",
     "Puerto Rico only: Puerto Rican origin split by the tract's Hispanic race shares (P1 minus P2)"),
    ("PR|Black, Puerto Rican origin", "Puerto Rican origin, Black alone (Puerto Rico)", "afd.afro_puerto_rican", 1.0, "race", "medium",
     "Puerto Rico only: Puerto Rican origin split by the tract's Hispanic race shares (P1 minus P2)"),
]


def write(path: Path, rs) -> None:
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["source_code", "source_label", "group_id", "share", "basis", "confidence", "note"])
        for r in rs:
            w.writerow(r)
    print("wrote", path)


def main():
    rs = rows()
    write(HERE / "crosswalk.csv", rs)
    pri = HERE.parent / "PRI"
    if pri.exists():
        write(pri / "crosswalk.csv", [r for r in rs if not r[0].startswith("ACS|")] + PRI_EXTRA)


if __name__ == "__main__":
    main()
