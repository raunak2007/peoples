# Audit 5, Europe: notes for the owner

Companion to `docs/reports/audit_5/europe_resolution.csv` (one row per auditor row) and to
`europe_new_leaves.csv`, `europe_renames.csv`, `europe_overrides.csv`. Nothing here has been built.

## 1. What was changed in source files (for context)

- **Modelled countries, new or replaced `national_targets.csv` + `NOTES.md`:** ALA, AND, FRO, GGY, GIB, IMN,
  ISL, JEY, LIE, LTU, MCO, SJM, SVN, XKX (new); BIH, MLT, SRB (edited). Each NOTES.md has the sources and a
  before/after table.
- **Census crosswalks regenerated** with the current origin builds (`write_crosswalk()` of each adapter, run
  with `taxonomy/diaspora_overrides.csv` plus `europe_overrides.csv`): AUT, BEL, CHE, DEU, DNK, ESP, FIN,
  FRA, IRL, ITA, NLD, NOR, PRT, SWE. This removes the stale origin mixes the auditors found (Albania with 8%
  Greeks and 6.5% Aromanians in ITA/DNK/FIN/NOR/SWE; Venezuela 12.6% Afro-Venezuelan and Bolivia 31% Quechua
  in ESP; São Tomé "Fang" and the old Guinea-Bissau mix in PRT; Turkey's 4.6% "Arab (Turkey)" in DEU/NLD).
  Hand-made rows (no `origin_mix` note) were left as they were.
- **DEU crosswalk:** generated **without** the DEU Aussiedler overrides (KAZ, RUS, POL, ROU, and the German
  share of UKR, plus the new KGZ one). DEU counts foreign *citizens*; (Spät-)Aussiedler are German citizens,
  so those overrides belong only to the second-generation overlay (Mikrozensus "migration background").
  **Code change needed:** `sources/DEU/adapter.py mix_for()` should call `origin_mix(iso3)` without
  `destination` (or skip DEU's Aussiedler pairs); otherwise the next `adapter.py crosswalk` run will turn
  Kazakh and Russian citizens into Germans (it did so in my first trial run: Russian citizens 0.84 -> 0.42 Russian).
- **GBR crosswalk** (hand edits, all marked "audit 5" in the note column):
  - The census Mixed categories White and Black Caribbean (513,042), White and Asian (488,225), White and Black
    African (249,596) go to three proposed leaves (`europe_new_leaves.csv`) instead of a 50/50 split into
    British and Afro-Caribbean/Asian/African; the other two-group write-ins under "Other Mixed" go to
    `mix.mixed_gbr`. known_issues.md says census mixed categories are kept.
  - "African unspecified" (613,547 in E&W), "Any other" and "Portuguese" Black African write-ins, Scotland's
    African codes and NI "Black African" take the national distribution of the named Black African
    write-ins (TS022: Nigerian 36%, Somali 23%, Ghanaian 15%, Zimbabwean 6% …).
  - "European Mixed", "Other White, White unspecified" (E&W) and Scotland's "Other White" take the national
    distribution of named European write-ins; "Other Eastern European" that of named Eastern European ones.
- **IRL crosswalk** (hand edits after regeneration): Black African of every citizenship -> African groups of the
  sub-Saharan origins in UN DESA 2024 (South Africa excluded; UN lists only Nigeria for Ireland, so this is
  Nigeria's mix); Indian/Pakistani/Bangladeshi -> split by UN stock of the three; "Any other White" of Irish,
  UK, dual, other-EU and rest-of-Europe citizenship -> European groups of the matching UN DESA origins.
- **RUS crosswalk:** census "Turks" (115,654) -> 97.4% Meskhetian Turk, 2.6% Turkish (the share living in
  Moscow, Moscow Oblast and St Petersburg); Rosstat's own subject table shows them in the Meskhetian
  settlement areas (Rostov 40,450, Kabardino-Balkaria 16,860, Stavropol 12,724, Krasnodar 8,070).

## 2. Code changes requested (not made: pipeline and adapters are off-limits)

1. **`pipeline/resolve.py`, continent-only answers (GBR Somali 953k vs 177k census).** When "African,
   origin not stated" is spread over the unit's stated African groups, the national-origin answers of the
   same unit (`waf.nigerian_unspecified`, `waf.ghanaian_unspecified` …) have already been taken out as
   "moving" rows, so only Somali, Eritrean, Sudanese … remain as weights. Use the stated composition
   *including* national-origin answers (each expanded by its origin mix). Once fixed, the GBR and IRL
   crosswalk rows for "African unspecified" could go back to `unk.african_unspecified` to keep local detail.
2. **Arab, origin not stated (GBR Iraqi Arab 272k):** the UN-stock weighting gives Iraq-born people their
   Arab share, but most of Britain's "Arab" write-ins are Yemeni, Egyptian, Sudanese, Libyan, Syrian, Saudi;
   a split by the census Arab write-ins or by the country of birth of the Arab group would be better.
3. **EST adapter:** use Statistics Estonia's annual register table RV0222U (1 Jan 2026: Estonian 68.54,
   Russian 20.29, Ukrainian 5.53, Belarusian 0.84, Finnish 0.59, Latvian 0.31, other 3.50, unknown 0.40)
   instead of census 2021 plus UN Ukraine-born stock.
4. **SVK adapter:** count Roma by first *or* second nationality (census 2021: 67,179 first, 156,164 either,
   2.87%); e.g. move second-nationality Roma out of the first nationality's count in the LAU2 table.
5. **MDA adapter (Transnistria):** the left bank (Transnistria and Bender, about 16% of the grid) takes the
   right-bank census mix. Use the 2015 Transnistrian census by district (Russians 29.1%, Moldovans 28.6%,
   Ukrainians 22.9%, Bulgarians 2.4%, Gagauz 1.1%, not stated 14%; IOM 2024 table 3) for those units.
6. **DNK adapter:** Faroe- and Greenland-born residents and their children count as "Danish origin" in
   FOLK1C. BEF5F (birthplace by parents' birthplace) could add them (Greenlandic origin about 17,600, VIVE
   2026; Faroese about 10,700). Below the 50,000 / 0.5% bar, so low priority.
7. **GBR, Northern Ireland "White":** split `NI|White` by national identity per Data Zone, as D-032 does for
   England and Wales (NISRA 2021: British only 31.9%, Irish only 29.1%, Northern Irish only 19.8% …), into
   Irish / British (Ulster) / Northern Irish groups; renaming `nwe.white_nir` alone would not fix it.
8. **FIN, NLD, SWE, DNK former states** (FIN: 113k "former Soviet Union" shown as `eeu.unspecified`; NLD:
   222k plus 105k "Slavic, unspecified"): split by the destination's own successor-state detail. I tried UN
   DESA weights, but the UN rows for these destinations are incomplete (Finland 2024: Ukraine 0.44, Estonia
   0.39, Russia 0.12 of the successor states), so I left the rows unchanged. Finland: the "Soviet Union"
   code is mostly Russian-speakers and Ingrian Finn returnees; Statistics Finland's language x background
   table would split it.
9. **SJM:** the population grid gives Svalbard and Jan Mayen 7.7 people (data/stats/SJM.json); SSB counts
   2,904 (1 Jan 2026). `sources/SJM/national_targets.csv` is written but changes nothing until the grid
   total is fixed (e.g. a census-total override for tiny territories).
10. **VAT:** no build (no data/stats/VAT.json). 882 residents (Governorate, 31 Dec 2024), about 120 of them
    Swiss Guards. Needs a build before any composition matters.

## 3. Overlays proposed (shared files, owner decision)

National minorities that citizenship- or birthplace-based censuses fold into the majority. All leaves already
exist. Suggested mechanism: `taxonomy/overlays/region_split.csv`-style rules at municipality/district level
(needs ADM2 boundaries for these countries) or a "minority" overlay with cited counts and places.

| Country | Group (leaf) | Count | Source | Where |
|---|---|---|---|---|
| ITA | South Tyrolean (`nwe.south_tyrolean`) | 314,604 (2011 declaration, 69.4%); German first language 57.6% (2024) | ASTAT language-group declaration 2011, language census 2024 | Province of Bolzano |
| ITA | Ladin (`seu.ladin`) | 20,548 (2011) | same | Gardena, Badia (Bolzano); Fassa (Trento) |
| DEU | Sorbian (`eeu.sorbian`) | about 60,000 (2/3 Saxony, 1/3 Brandenburg) | Germany, 2nd State Report under the FCNM, para 36 | Bautzen, Görlitz, Spree-Neiße, Cottbus, Oberspreewald-Lausitz |
| DEU | Danish (`nwe.danish`) | about 50,000 | Schleswig-Holstein State Chancellery 2026 | Flensburg, Schleswig-Flensburg, Nordfriesland |
| DEU | Frisian (`nwe.frisian`) | 50,000-60,000 North Frisians (about 10,000 speakers) | 2nd State Report under the FCNM, paras 44-47 | Nordfriesland, Heligoland |
| NLD | Frisian (`nwe.frisian`) | 2% speak Frisian most at home (about 305,000 aged 15+); 42% in Friesland | CBS Social Cohesion and Well-being survey 2021-2024 | Friesland |
| NOR | Sámi (`nwe.sami_people`) | 25,690 adults on the Sámi Parliament roll (2025); 37,890-60,000 estimates | SSB, Sámi Parliament election statistics | Finnmark (Kautokeino, Karasjok …), Troms, Nordland |
| SWE | Sámi | 20,000-40,000 | Swedish Institute; Sámi Truth Commission | Norrbotten, Västerbotten, Jämtland |
| FIN | Sámi | 10,759 on the Sámi Parliament roll (2019) | Sámi Parliament of Finland | Utsjoki, Inari, Enontekiö, Sodankylä |
| SWE | Tornedalian (`nwe.tornedalian`) | about 50,000 | Swedish Institute, national minorities | Torne valley (Haparanda, Övertorneå, Pajala, Kiruna) |
| SWE | Sweden Finns (`nwe.finnish`) | 400,000-700,000 incl. Sweden-born | Swedish Institute | the adapter counts only Finland-born and their children |
| FRA | DOM-born Antilleans, Guianese, Réunionnais | 364,800 born in GLP/MTQ/GUF/REU (2008; Martinique 117,000, Guadeloupe 115,400, Réunion 108,000, Guyane 24,400) | INSEE Première 1389 | add `second_generation.csv` rows FRA/GLP, MTQ, REU, GUF (natives only; children not published there) |

Roma whose countries publish no census count (citizens are inside the majority): Spain about 725,000-750,000
(Government Roma strategy; `eeu.gitano`), Portugal 47,500 self-identified aged 18-74 (INE ICOT 2023;
`eeu.gitano`), France 300,000-500,000 (Council of Europe 2012; Roma, Manouches, Gitans, Gens du voyage),
Italy 120,000-180,000 (CoE 2012; Rom and Sinti), Sweden about 50,000 (government). Where the census does count
Roma (BGR, CZE, HUN, ROU, SRB, SVK) the map follows the census, as the brief prefers; the gap to estimates is
2-3x and is already tagged "undercounted".

Belgium: the second-generation overlay has rows for only some origins, so natives are over-shown (Flemish +
Walloon 76.6% against Statbel's 64.8% "Belgian background", 2024). Adding Statbel's origin table
(nationality group of origin, incl. people with one foreign-background parent: an upper bound) to
`second_generation.csv` would fix it. Belgium German-speaking Community: the Wallonia-wide 2% German rule
in `region_split.csv` should be replaced by the nine municipalities (about 79,000; Ostbelgien Statistik).
Switzerland: district-level language (e.g. Sense/Singine 87% German in a "French" canton rule) would need a
district rule in `region_split.csv`.

## 4. Diaspora overrides (europe_overrides.csv)

- **UKR -> 17 European census destinations** (AUT BEL CHE CZE DEU DNK ESP EST FIN FRA GBR IRL ITA NLD NOR POL
  PRT SWE): Ukrainian 0.92, Russian 0.06, other 0.02 (Razumkov Centre 2017, government-controlled Ukraine). The
  2001 census mix (17.7% Russian) made 195k "Russians" in Poland, 260k in Germany, 24k in Ireland out of
  Ukrainian refugees. Not applied to HUN, ROU, SVK, BGR, MDA, whose Ukraine-born include historic minorities
  (Zakarpattia Hungarians …). The DEU pair replaces the existing DEU/UKR rows and keeps their 3.1% German.
- **LKA -> CHE:** Tamil 0.925 (90-95%, Bräunlein NFP 58 report 2010). Denmark, Norway, France and the UK
  have mostly Tamil Sri Lankan communities too, but I found no citable share; not proposed.
- **MAR -> NLD:** Riffian 0.448 (Bovenkerk & Fokkema 2016, CBS register: Al Hoceima + Nador provinces); the
  rest takes Morocco's mix without Riffian and Sahrawi, with "Amazigh, unspecified" folded into Shilha and
  Central Atlas. Belgium likely similar, but no Belgian source was found.
- **KGZ -> DEU:** German 0.81 (74,000 Aussiedler arrivals from Kyrgyzstan / 91,000 first generation), as the
  existing DEU/KAZ pair. For the second-generation overlay only (see section 1 on the DEU crosswalk).
- **RUS -> AUT:** Chechen 0.5 (derived: about two thirds of 30,000-35,000 Chechens born in Russia / 43,884
  Russia-born; low confidence).

## 5. Origin-country exports noticed (other regions' countries)

- **Morocco:** "Amazigh, unspecified" (13.3% of the mix) and Sahrawi (1.6%) are exported to every destination
  (France 434k, Spain 243k "Amazigh, unspecified"; 31k Sahrawi in France). Fix in MAR's own targets
  (HCP RGPH 2024 language: Tachelhit 14.2, Tamazight 7.4, Tarifit 3.2) or with a default emigrant mix.
- **Somalia:** 14% Somali Bantu is exported (13,000 in Sweden); resettled Somali Bantu went mainly to the US.
- **China:** non-Han minorities (Zhuang, Hui, Uyghur …, 7.7%) are exported to Italy, Spain, Germany, France,
  the Netherlands; Chinese emigrants to Europe are mostly from Zhejiang and Fujian (Han). No source quoted yet.
- **Nigeria:** Hausa (27%) is the largest Nigerian group in Britain, Ireland and Italy; the diaspora is mostly
  Yoruba and Igbo (UK, Ireland) and Edo (Italy). No citable split found (ONS main-language data has no Hausa
  category); not proposed.
- **India:** India's national mix makes Hindi the largest group among Indians in Italy (mostly Punjabi Sikhs)
  and Ireland (many Malayali). No citable split found.
- **Turkey:** even after the crosswalk regeneration, Turkey's mix keeps 1.3% "Arab (Turkey)" (DEU second
  generation 3.08M x 1.3% = 40k); that is Turkey's own target.

## 6. Taxonomy questions

- **Caucasus under "Middle Eastern and North African"** (`taxonomy/macro.yaml`): Chechens, Avars, Dargins,
  Ossetians … (10.1M in Russia) sit under the MENA top-level entry. A "Caucasian" top-level group, or moving
  family `iac` under "Central Asian and Siberian", is an owner decision (D-033).
- **Greece, Macedonian 1.13%:** EPR's size fits estimates of Slavic-dialect speakers (50,000-250,000), not
  people with a Macedonian national identity (10,000-30,000, Greek Helsinki Monitor). Greece has no ethnic
  census since 1951; owner decision whether to lower it.
- **Bosnia "Bosnian" (37,110) and "Bosnian and Herzegovinian" (11,406):** national-identity answers; kept as
  non-answers spread to the area's mix (D-033), not given a leaf.
