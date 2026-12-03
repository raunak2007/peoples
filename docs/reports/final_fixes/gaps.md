# Gap audit: peoples missing from the map or lumped into catch-alls

A reviewer wrote that the map is missing "Nao, Mbara, and Odual for starters". This audit checks the
taxonomy (`taxonomy/groups.yaml`, 2,438 leaves) and the current map (`data/stats/<ISO3>.json`,
`docs/compositions.csv`) against a reference list of living ethnolinguistic peoples. It also checks
every census or survey category that the map's own sources count but send to a catch-all leaf.

Files written:

- `taxonomy/proposed/gaps_new_leaves.csv`: 86 proposed leaves. Every parent is an existing non-leaf node.
- `taxonomy/overlays/minorities_gaps.csv`: 138 placement rows for 88 groups (85 new leaves and 3 existing
  leaves that have no people on the map). It is read with `minorities.csv`, because `_rows()` also reads
  `minorities_*.csv`. The cited people total 6.90M.

## 1. Method

**Reference list.** I used the Glottolog CLDF `languages.csv` (glottolog-cldf master, December 2026),
keeping language-level languoids. I dropped those that Glottolog/AES marks extinct, and sign languages,
pidgins, mixed languages, artificial languages and unclassifiable entries. That leaves **6,713 living
languages**, each with a name, coordinates, family lineage and countries.

**Screening sizes.** These come from the speaker counts in Wikipedia language infoboxes, read through
DBpedia, plus Wikidata P1098. They are mostly Ethnologue-derived, so I used them **only to rank and
filter candidates**. No figure in the output files comes from them. 4,493 languages have a usable
size: 1,643 at 20,000 or more and 916 at 100,000 or more.

The Wikipedia API itself refused bulk reads from this machine (HTTP 429), so I read individual articles
only where a citation was needed.

**Matching.** Each language's Glottolog name, Wikipedia title, infobox ethnicity link and Wikidata label
were normalised and matched against every id, name, endonym and alt_name in groups.yaml. Each language
falls into one class:

| Class | Meaning |
|---|---|
| represented (own leaf) | Matched a name of a non-catch-all node. Split into *drawn* (100 or more people on the map) and *not drawn* (0 on the map). |
| subsumed | Only an alt_name of a specific leaf (a dialect or sub-group counted with its people, e.g. Mupun in Mwaghavul). |
| lumped | Only an alt_name of an "Other …" or "… unspecified" leaf. |
| missing | Not found anywhere. |

I checked the 190 lumped or missing languages of 100,000 and over by hand. Most are not gaps: they are
Arabic, Chinese, Zhuang, Quechua, Nahuatl, Italian or German regional varieties; lingua francas and
creoles (Lingala, Nigerian Pidgin, Tok Pisin, Standard Indonesian); or matcher misses (Amharic, Chadian
Arabic, Lomwe, Comorian, Pogoro, Bilala and Lurs, which all have leaves). The 20,000–100,000 band was
**not** checked by hand, so its counts below are the raw classifier output.

**Census and survey categories (the systematic part).** Language lists miss peoples whose language
shares a name with a neighbour, and they give no citable figures. So for every country whose map is
built from a census or a DHS survey with detailed ethnicity, I listed each source category that the
crosswalk sends to a catch-all leaf and computed its size:

- Ethiopia: 2007 census, read with `sources/ETH/adapter.py`.
- India: 2011 census C-16 mother tongues and A-11 named Scheduled Tribes.
- Uganda: 2024 census (from `national_targets.csv`).
- Kenya: 2019 census detail (no gaps found).
- Nigeria: NDHS 2023-24, 318 ethnic codes.
- Cameroon: EDS-MICS 2018, 260 codes.
- Chad: DHS 2014-15, 22 codes, too coarse.
- DR Congo: DHS 2013-14, 11 codes, too coarse.
- Tanzania: Afrobarometer, as in `sources/TZA/NOTES.md`.
- Indonesia: 2010 census. Audit 5 already split every category of 50,000 or more.

For DHS countries the figure is the survey-weighted national share times the map's 2026 national total.
Because a small group's respondents sit in a few sample clusters, **the cited total is a conservative
leave-one-cluster-out figure**: the share computed with the group's largest cluster removed. The full
estimate is given in the note.

Census counts are scaled to 2026 by the map's own factor for each country:

| Country | Factor | Calculation |
|---|---|---|
| Ethiopia | 1.8165 | 133.79M / 73.65M |
| India | 1.2036 | 1,457.4M / 1,210.9M |
| Uganda | 1.1044 | 50.70M / 45.91M |

**Tiers** use the central estimate. Tier A is 100,000 or more, Tier B is 20,000–100,000, and Tier C is
smaller groups named by the reviewer plus similar groups in the same countries.

## 2. Coverage statistics (Glottolog languages as proxy peoples)

These are counts of reference languages with a screening size of **100,000 or more** (classified by hand):

| Macroarea | Total | Own leaf, drawn | Own leaf, 0 on map | Subsumed | Variety / matcher miss | Not an ethnic group | **Gap: lumped** | **Gap: missing** |
|---|---|---|---|---|---|---|---|---|
| Africa | 368 | 253 | 3 | 51 | 17 | 7 | **22** | **15** |
| Eurasia | 396 | 246 | 7 | 58 | 78 | 2 | 0 | **5** |
| Papunesia | 104 | 71 | 2 | 3 | 14 | 13 | 0 | **1** |
| North America | 30 | 15 | 0 | 10 | 5 | 0 | 0 | 0 |
| South America | 18 | 4 | 1 | 3 | 10 | 0 | 0 | 0 |
| **All** | **916** | **589** | **13** | **125** | **124** | **22** | **22** | **21** |

So 43 of 916 languages of 100,000 or more (4.7%) are real gaps, and 37 of them are in Africa.

These are counts of reference languages with a screening size of **20,000–100,000** (automatic
classification, not checked by hand; "missing" here includes many dialects and varieties):

| Macroarea | Total | Own leaf, drawn | Own leaf, 0 on map | Subsumed | Lumped | Missing (raw) |
|---|---|---|---|---|---|---|
| Africa | 334 | 70 | 3 | 47 | 74 | 140 |
| Eurasia | 177 | 75 | 5 | 18 | 4 | 75 |
| Papunesia | 156 | 44 | 12 | 15 | 3 | 82 |
| North America | 37 | 11 | 0 | 6 | 0 | 20 |
| South America | 22 | 9 | 0 | 6 | 0 | 7 |
| Australia | 1 | 0 | 0 | 0 | 0 | 1 |

The census and survey category audit found more gaps than the language list. It found **36 Tier A
peoples** that are placed in section 3:

- Nigeria: 22, including 2 existing leaves that have no people on the map.
- Cameroon: 9.
- Tanzania: 3.
- India: 2.

It also found **44 Tier B peoples** that are placed in section 4. Most of these peoples are missing from
the screening list: either their language is not listed separately, or it had no usable size.

**"Own leaf, 0 on map"** means the taxonomy has the people but the map draws nobody. Cases at 20,000 or
more:

- New Guinea, all with 0 people because the whole of Papua New Guinea is drawn as "Papua New Guinean,
  unspecified" (9.5M) apart from Enga, Huli and Bougainvilleans: Melpa (`pma.melpa`), Wahgi, Kiwai,
  Abelam, Toaripi, Gogodala, Motu and Tolai/Kuanua.
- Africa: Longuda (`waf.longuda`) and Ngizim (`waf.ngizim`) in Nigeria, because their DHS codes go to
  `unk.other_unspecified`. These two are now placed. Cross River Mbembe (`waf.mbembe`) and Nyanga
  (`bnt.nyanga`, DR Congo) are still at 0.
- Asia: Torwali and Gawri (Pakistan), Rawang (Myanmar), Tengger, Sikka, Lundayeh, Bungku (Indonesia),
  Southern Altai.

## 3. Tier A: 100,000 or more, lumped or missing

### Added (leaf plus placement rows)

| Country | People (new id) | Parent | Cited total (conservative) | Central estimate | Homeland | Donor (counted in now) | Source |
|---|---|---|---|---|---|---|---|
| NGA | Zaar / Sayawa (`waf.zaar`) | waf.chadic | 298,400 | 642,900 | Tafawa-Balewa, Bogoro, Bauchi LGAs | Other Chadic | NDHS 2023-24 |
| NGA | Waja (`waf.waja`) | waf.adamawa_ubangi | 319,900 | 435,900 | Balanga | Other Adamawa-Ubangi | NDHS |
| NGA | Longuda (existing `waf.longuda`) | – | 285,800 | 666,000 | Guyuk, Demsa | unk.other_unspecified, so neighbours | NDHS |
| NGA | Ogba (`waf.ogba`) | waf.lower_niger | 279,500 | 425,500 | Ogba/Egbema/Ndoni | Other Lower Niger | NDHS |
| NGA | Kofyar incl. Kwalla, Mernyang, Doemak (`waf.kofyar`) | waf.chadic | 175,900 | 380,500 | Qua'An Pan, Shendam | Other Chadic | NDHS |
| NGA | Boghom (`waf.boghom`) | waf.chadic | 166,100 | 292,900 | Kanam, Wase | Other Chadic | NDHS |
| NGA | Ninzo (`waf.ninzo`) | waf.middle_belt | 101,900 | 121,800 | Sanga, Akwanga | Other Middle Belt | NDHS |
| NGA | Eloyi / Afo (`waf.eloyi`) | waf.lower_niger | 94,800 | 337,900 | Nasarawa | Other Middle Belt | NDHS |
| NGA | Ngizim (existing `waf.ngizim`) | – | 76,000 | 152,800 | Nangere, Potiskum | unk, so Karekare/Bole | NDHS |
| NGA | Tula (`waf.tula`) | waf.adamawa_ubangi | 75,400 | 146,000 | Kaltungo | Other Adamawa-Ubangi | NDHS |
| NGA | Obolo / Andoni (`waf.obolo`) | waf.lower_niger | 71,800 | 100,800 | Andoni, Eastern Obolo | Other Lower Niger | NDHS |
| NGA | Ron / Challa (`waf.ron`) | waf.chadic | 64,200 | 120,900 | Bokkos | Other Chadic / Middle Belt | NDHS |
| NGA | Kurama (`waf.kurama`) | waf.middle_belt | 61,500 | 129,900 | Lere | Other Middle Belt | NDHS |
| NGA | Warji (`waf.warji`) | waf.chadic | 55,600 | 284,400 | Warji | Other Chadic | NDHS |
| NGA | Hun-Saare / Dukawa (`waf.hun_saare`) | waf.middle_belt | 53,800 | 150,100 | Sakaba, Rijau | Other Middle Belt | NDHS |
| NGA | Yendang (`waf.yendang`) | waf.adamawa_ubangi | 53,900 | 230,400 | Mayo-Belwa, Ardo-Kola | Other Adamawa-Ubangi | NDHS |
| NGA | Nungu / Rindre (`waf.nungu`) | waf.middle_belt | 43,900 | 118,200 | Wamba | Other Middle Belt | NDHS |
| NGA | Lala-Roba (`waf.lala_roba`) | waf.adamawa_ubangi | 43,600 | 106,900 | Gombi | Other Adamawa-Ubangi | NDHS |
| NGA | Amo (`waf.amo`) | waf.middle_belt | 34,600 | 133,200 | Lere | Other Middle Belt | NDHS |
| NGA | Numana (`waf.numana`) | waf.middle_belt | 26,500 | 206,700 | Sanga | Other Middle Belt | NDHS |
| NGA | Mushere (`waf.mushere`) | waf.chadic | 25,100 | 261,700 | Bokkos | Other Chadic | NDHS |
| NGA | Ichen / Etkywan (`waf.ichen`) | waf.middle_belt | 21,200 | 156,300 | Kurmi | Other Middle Belt | NDHS |
| CMR | Guidar (`waf.guidar`) | waf.chadic | 351,400 | 416,900 | Mayo-Louti, Benoue | Other Chadic | EDS-MICS 2018 |
| CMR | Daba (`waf.daba`) | waf.chadic | 212,600 | 331,300 | Mayo-Louti, Mayo-Tsanaga | Other Chadic | EDS-MICS |
| CMR | Yambassa / Nugunu (`bnt.yambassa`) | bnt.northwest | 190,200 | 297,200 | Mbam-et-Inoubou | Other Northwest Bantu | EDS-MICS |
| CMR | Yamba (`bnt.yamba`) | bnt.grassfields | 109,700 | 153,500 | Donga-Mantung | Other Grassfields | EDS-MICS |
| CMR | Bafia (`bnt.bafia`) | bnt.northwest | 99,800 | 110,500 | Mbam-et-Inoubou | Other Northwest Bantu | EDS-MICS |
| CMR | Koonzime (`bnt.koonzime`) | bnt.northwest | 76,200 | 161,800 | Lomié/Messamena and Yokadouma (points) | Other Northwest Bantu | EDS-MICS |
| CMR | Tuki / Sanaga (`bnt.tuki`) | bnt.northwest | 75,500 | 159,000 | Ntui/Mbangassina (point) | Other Northwest Bantu | EDS-MICS |
| CMR | Mada, Cameroon (`waf.mada_cmr`) | waf.chadic | 67,300 | 109,900 | Mayo-Sava | Other Chadic | EDS-MICS |
| CMR | Muyang (`waf.muyang`) | waf.chadic | 22,800 | 112,100 | Mayo-Sava | Other Chadic | EDS-MICS |
| TZA | Nyambo (`bnt.nyambo`) | bnt.great_lakes | 333,800 | 0.48–0.94% | Karagwe, Kyerwa | Other Great Lakes | Afrobarometer R9/R10 |
| TZA | Manyema (`bnt.manyema`) | bnt.great_lakes | 208,600 | 0.30–0.43% | Kigoma Urban, Tabora Urban | Other Northeast Bantu | Afrobarometer |
| TZA | Rwa / Tanzanian Meru (`bnt.rwa`) | bnt.northeast_coast | 180,800 | 0.26–0.62% | Meru district | Other Northeast Bantu | Afrobarometer |
| IND | Powari / Pawar (`sas.powari`) | sas.central | 392,100 | 2011: 325,772 | Balaghat, Gondiya, Chhindwara, Seoni | Other Indo-Aryan mother tongues | Census 2011 C-16 |
| IND | Lodhi (`sas.lodhi`) | sas.central | 167,500 | 2011: 139,180 | Balaghat, Gondiya, Nagpur | Other Indo-Aryan mother tongues | Census 2011 C-16 |

### Tier A not placed, and why

**Nigeria** (no DHS code of its own, or too few clusters):

- No DHS code: Cibak/Kibaku (Chibok), Engenni, Mbula-Bwazza, Dibo (Ganagana), Oring/Korring, Ukwa.
- Rukuba/Che: 20 respondents in 4 clusters; 18,800 conservative, 82,600 central.
- Dza/Jen ('jonjo'): 2 clusters; 6,200 conservative, 95,700 central.
- Iyala/Yala: 13 scattered clusters with no clear homeland, so the identity is unclear; 60,500 conservative.
- Vere (16,600) and Gera (13,500): fewer than 5 respondents each.
- DHS labels that are umbrellas or that I could not identify (left for the owner): Wurkum (118,300
  conservative, an exonym for several peoples of Karim Lamido), Ogoja (132,200, an umbrella), Gamaru,
  'burmanch', Yonubi, Barabaci, Bafeke and Koto. NDHS "others" holds 2.93M people.

**Cameroon:**

- Podoko: 152,000 central, but 3 clusters, so the conservative figure is only 3,700.
- 'mbam' (150,000) and 'ring': umbrella labels.
- 'eki' (97,000): could not identify.
- Zime (code 49, 167,000) goes to `waf.other_chadic` although `waf.zime` exists. Its clusters are split
  between Mayo-Rey (Chadic Zime) and Haut-Nyong (Bantu Njem/Nzime), so the code mixes two peoples and I
  did not place it. The crosswalk needs a decision.

**DR Congo:** Mayogo, Zimba, Yela-Kela, Lengola, Bira, Ndo and others. DRC has had no ethnic census
since independence, and its DHS has 11 regional codes, so no non-Ethnologue figure exists.

**South Sudan:** Reel/Atuot, Jur Modo, Päri, Beli and others. The 2008 census published no ethnicity.

**Tanzania:** Shubi, Hangaza, Zanaki and Ngulu are too few in the Afrobarometer samples. Makwe (also
Mozambique) has no source.

**Other countries:**

- Angola: Mbangala. The 2014 census has no ethnicity, and the 2024 language tables could not be read.
- Burkina Faso and Mali: Duun/Samogo.
- Mali: Tadaksahak/Idaksahak.
- China: Waxiang. Counted as Han or Miao in the census.
- Philippines: Kamayo. I did not check PSA 2020 ethnicity.
- Pakistan: Dhatki. The census has major languages only.
- India: Pengo and Od. Neither is a separate C-16 mother tongue.

## 4. Tier B: 20,000–100,000, added

- **Nigeria** (NDHS 2023-24), conservative figures:
  - Ngamo 45,800, Fika/Potiskum
  - Abua 45,100, Abua/Odual
  - Yungur 43,000, Song
  - Pyem 32,300, Mangu
  - Etulo 26,400, Buruku
  - Chip 22,700, Qua'An Pan/Pankshin
- **Cameroon** (EDS-MICS 2018):
  - Banyang 82,100, Manyu
  - Bali-Nyonga (Mungaka) 71,300, Mezam
  - Banen 54,200, Mbam-et-Inoubou
  - Kwasio 48,500, placed on the existing `bnt.bisio`, around Lolodorf and Bipindi
  - Bakoko 38,600, Sanaga-Maritime
  - Aghem 38,100, Menchum. Many are now displaced; the 2018 DHS finds most in Fako and Littoral.
  - Kutin 37,200, Faro-et-Deo
  - Ngie 33,100, Momo
  - Oku 27,000, Bui
- **Ethiopia** (2007 census × 1.8165): Donga 63,900, Kembata Tembaro zone. Highland East Cushitic
  affiliation assumed, as in the existing crosswalk.
- **Uganda** (2024 census × 1.1044), each in its county:
  - Batagwenda 66,600, Kitagwenda
  - Banyaruguru 58,600, Bunyaruguru
  - Banyara 52,400, Bbaale/Ntenjeru
  - Batuku 51,300, Ntoroko
  - Chope 28,700, Kibanda
  - Nyangia 27,600, Dodoth
  - Napore 26,500, Dodoth
- **India**: named Scheduled Tribes from the 2011 census, scaled × 1.2036, which the crosswalk sends to
  `dsa.other_adivasi_other`, `dsa.other_dravidian_adivasi` or `tbu.other_tibetic`:
  - Valmiki (Andhra Agency) 84,900
  - Kunbi (Dangs) 73,000
  - Kammara 65,200
  - Meda 53,200. Dispersed across Karnataka; only its 3 largest districts are used.
  - Mukha Dhora 51,100
  - Malai Arayan 40,000
  - Velip 38,600
  - Padhar 37,200
  - Mavilan 37,200
  - Yerava 36,500
  - Matya 36,300
  - Omanatya 34,600
  - Holva 33,900
  - Bhot/Bodh (Himachal) 32,700
  - Kamar 31,900
  - Dal 30,800
  - Parhaiya 30,800
  - Hasalaru 29,400
  - Kotwalia 29,200
  - Muthuvan 28,600
  - Kanikkar 25,600

**Tier B not done:**

- Uganda: Aliba (32,404 in 2024). Homeland not established.
- Ethiopia: Mere (14,198 in 2007, so 25,800) and Werji (12,789, so 23,200). Their ethnolinguistic
  affiliation is unknown (Werji are a Muslim trading community of Shewa), so I could not pick a parent node.
- Cameroon: Nigeria-side groups smaller than 20,000, and the DHS labels listed above.
- Languages of 20,000–100,000 from the screening list in DRC, South Sudan, Tanzania, Chad, PNG and
  Myanmar: no census exists, so there is no citable figure.
- **Stopped:** I did not check the raw 20,000–100,000 screening list by hand outside the
  census/DHS countries above.

## 5. Tier C: the reviewer's three, and similar groups

- **Nao** (Ethiopia): its own 2007 census category, 9,795, which the crosswalk sends to
  `horn.other_omotic`. New leaf `horn.nao` under `horn.omotic`, cited 17,800 (× 1.8165), point on Decha
  woreda, Keffa zone (61% of Nao live in Keffa zone).
  - Same treatment for the other Ethiopian census categories in catch-alls: Mashola 18,900 (Derashe),
    Gidicho/Haro 10,000 (Lake Abaya islands), Kachama-Ganjule 4,700 (Lake Chamo), Fadashi 7,400
    (Mao-Komo), Zilmamu 4,900 (Surma), Kwegu 3,500 (lower Omo).
  - Not placed:
    - Birale/Ongota ('Brayle', 5,001): scattered over every region, so likely misreported; the real
      group is tiny.
    - Bacha (2,627): affiliation unknown.
    - Gebato and She: affiliation unknown.
- **Odual** (Rivers State, Nigeria): absent from the taxonomy. New leaf `waf.odual` under
  `waf.lower_niger`. It is cited at 30,000: the Odual clan population of 30,028 (Rivers State Ministry of
  Economic Development and Planning 1983, via Comson 1987 and the Wikipedia article). I used it
  unprojected as a floor; projected to 2026 it would be about 89,000. Placed in Abua/Odual LGA (0.85) and
  Ogbia (0.15), taking from Other Lower Niger and Ijaw.
  - Related Rivers groups: Abua (Tier B, added), Ogba (Tier A, added), Obolo/Andoni (added).
  - Not placed: Engenni, Ogbogolo, Egbema and Ekpeye-area minorities have no DHS code.
- **Mbara** (Chad): absent. Leaf `waf.mbara` proposed under `waf.chadic` (Biu-Mandara, Musgu group; the
  people of Guelendeng on the Logone, Mayo-Kebbi Est). **No placement row**: the only population figures
  are Ethnologue's (about 1,000 in 1986) and Joshua Project's. The ethnography by Tourneux, Seignobos and
  Lafarge (1986) would be the source to read; it could not be reached (IRD Horizon was down).
  - Chad's map is built from 22 coarse DHS codes, and Chad has no published detailed ethnic census, so
    none of the small Chadic groups (Kimré, Tobanga, Ngete, Herdé, Tumak, Gabri …) can be placed with a
    citation.

## 6. Notes for the lead

1. **Exact fixes are crosswalk changes.** Most groups above are their own category in a source the
   map already reads. Mapping that category to the new leaf would be exact:
   - Ethiopia: Nao, Donga, Mashola, Gedicho, Qechem, Fedashe, Zelmam and Koyego in `sources/ETH/crosswalk.csv`.
   - India: MT|006466 Pawari, MT|006358 Lodhi and the ST rows in `sources/IND/crosswalk.csv`.
   - Nigeria: DHS codes in `sources/NGA/crosswalk.csv`, notably 204 to `waf.longuda` and 118 to
     `waf.ngizim`, which currently go to unk.
   - Cameroon: `sources/CMR/crosswalk.csv`, notably 254 'kwassio' to `bnt.bisio`.
   - Uganda: `sources/UGA/national_targets.csv`.

   The overlay rows are a fallback and raise only: once the crosswalk gives a leaf its cited total, the
   row does nothing.
2. **admin2 rows.** `minorities()` resolves only `admin1` names; any other place_type is applied as
   point + radius. My `admin2` rows (Nigerian LGAs, Cameroonian departments, Ugandan counties, Tanzanian
   districts) name the exact geoBoundaries ADM2 shapeName but also carry the polygon's representative
   point and an equal-area radius, so they work as they stand.
   - The Uganda and Tanzania ADM2 files were fetched from gbOpen into the scratch directory only.
   - Tanzania's shapeName is "Kigoma  Urban", with two spaces.
3. **alt_names to remove when the leaves are merged.** Each reason field says which alt_names to remove;
   for example Nao, Gidicho, Haro, Kachama and Ganjule from `horn.other_omotic`, or Zaar, Saya, Kofyar,
   Warji, Gidar, Daba and Mada (Cameroon) from `waf.other_chadic`.
   - Also remove 'Holva' from `dsa.kotia`.
   - I avoided alt names that clash with existing leaves (Lala, Kola, Banyala, Kaka, Bhoti).
4. **Karmali.** The 2011 mother tongue "Karmali" (358,579, mostly in Ranchi, Bokaro and Dhanbad) goes to
   `dsa.other_munda`, while the existing `dsa.karmali` leaf holds 98,000 named-tribe members. Many of
   these speakers are probably Kurmi-Mahato rather than the Karmali tribe. I did not place them; this
   needs an owner decision.
5. **Papua New Guinea** has no ethnicity or mother-tongue census. Its existing leaves (Melpa, Kuman,
   Wahgi, Kamano, Golin, Angal, Kewa, Abelam, Iatmul, Boiken, Orokaiva, Kiwai, Gogodala, Motu-Koita,
   Toaripi, Tolai) all have 0 people. Placing them needs language-area figures from academic sources,
   which the sourcing rules allow but which I did not reach.
6. **Myanmar** has no published ethnic census beyond the 8 "major races" of 1983. Chin, Kachin and
   Karen are single leaves, so Zomi/Tedim, Lai, Mro, Rawang, Lhaovo, Zaiwa, Sgaw and Pwo are subsumed,
   not missing. Danu, Intha and Taungyo lack leaves and lack a citable figure.
7. **Confidence.** The DHS figures are low or medium:
   - They are survey shares of a few hundredths of a percent, from 13 to 274 respondents.
   - The conservative leave-one-cluster-out figure can be well below the true size (Mushere: 25,100
     against 261,700 central). Please treat it as a floor.
   - The census-based figures (Ethiopia, India, Uganda) are high or medium.
