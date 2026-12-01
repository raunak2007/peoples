# Audit 5, Americas: proposals and open items

Files changed for the region are listed in docs/reports/audit_5/americas_resolution.csv. This note
covers what needs shared files, pipeline code or an owner decision.

## 1. Pipeline code changes

### 1a. White Latin American overlay takes people from immigrant and mulato leaves (most important)
`pipeline/overlay.py` `white_latam` takes the missing white share from every leaf whose macro is
"mixed" plus `unk.*`, unit by unit. That includes immigrant leaves (Mestizo (Paraguay), Moreno
(Venezuela), Mestizo (Peru) …) and census mixed categories that are not mestizo (Mulato (Costa
Rica), Montubio …). Examples from the 1 Dec build:

- Chile: overlay added 9.0M whites, taking about 55% of every mixed leaf: Venezuelans 137k shown
  against 428k (UN DESA) / 729k (INE-SERMIG 2023); Peruvians, Colombians, Bolivians likewise.
- Argentina: Paraguayans 326k shown against 523k born in Paraguay (census 2022); Bolivians 193k vs 338k.
- Costa Rica: Mulato 3.95% against the census 6.7%; Nicaraguans 3.7% against 6.7-8.2%.

Proposed change: donors = the country's own mestizo leaf (the `NATIONAL_WHITE` country's
`mix.mestizo_<iso>` / `mix.ladino_gtm` / `edn.argentine` split) and `unk.*` only; never immigrant
leaves or other census mixed categories. Workaround applied here: for the countries I rewrote
(CHL, CRI, NIC, BOL, PAN, PRY, DOM) the white share is listed explicitly in national_targets.csv
(`seu.white_<iso>` / `edn.blanco_<iso>`), so the overlay finds the European total already at its
target and does nothing. Argentina reaches its target through the `edn.argentine` split.
Countries built by adapters (MEX, COL) are not affected by the workaround.

### 1b. Jewish overlay places nobody where a unit has no European/MENA/vague donors
Panama: target 10,000, placed 0 (stats info `overlay_jewish`); El Salvador 100 -> 0. The Jewish
overlay runs before the white overlay, so in countries modelled as all mestizo/Indigenous/Afro
there are no European, MENA or unknown donors and the documented fallback ("failing those,
everyone in the unit") does not happen. Fix the fallback, or run `white_latam` first.

### 1c. Build order: origin mixes come from the previous build of the origin country
Afro-Venezuelans abroad (Peru 190k, Chile 55k, Argentina 25k, DR 16k …) are 30% of Venezuelans,
while Venezuela's own build now has 3.6% Afro. Destination countries were built before
Venezuela's corrected stats existed. A second pass (or building origin countries first) fixes it;
the `(dest, VEN)` overrides in americas_overrides.csv also fix it for the destinations listed.

### 1d. "Hispanic or Latino, unspecified" (US, 4.8M) and "European, unspecified" (US, 4.15M)
These vague leaves are not resolved (D-033 resolves only continent-only and non-answers).
Proposal: treat `mix.latino_unspecified` as a continent-only answer resolved over the tract's
stated Hispanic origins (like "African, origin not stated"), and `nwe.european_unspecified`
in the US over the tract's stated European ancestries.

### 1e. Canada: multiple ethnic-origin responses dilute single-origin minorities
Audit 5 rows on Black (2.4% vs 4.3% visible minority), South Asian (5.5% vs 7.1%), Filipino
(1.7% vs 2.6%), Latin American (0.6% vs 1.6%), Korean, Vietnamese, Lebanese, Turkish, Armenian,
Somali, Métis (0.85% vs 1.72% Indigenous identity): `sources/CAN/adapter.py` scales ethnic-origin
responses (about 1.47 per person) to the DA population, so multi-origin Europeans gain and
single-origin minorities lose. Proposed: constrain each DA to its visible-minority and
Indigenous-identity totals (census profile characteristics) before splitting by origin, i.e.
allocate origins within visible-minority groups (South Asian, Chinese, Black, Filipino, Latin
American, Arab, Southeast Asian, West Asian, Korean, Japanese) and Indigenous identity
(First Nations, Métis, Inuit), and only the "not a visible minority" remainder by European origins.

### 1f. Brazil: Quilombola (1,330,186, IBGE 2022)
New leaf `afd.quilombola` proposed (americas_new_leaves.csv). Needs `sources/BRA/adapter.py` to
read the census quilombola variable by municipality/setor (IBGE "O Brasil Quilombola") and move
those people out of their cor ou raça row (mostly parda/preta) into the new leaf.

### 1g. Mexico: immigrants by birthplace
INEGI 2020 counts 1.2M born abroad (US 797k, Guatemala 57k, Venezuela 53k, Colombia 36k,
Honduras 35k, Cuba 26k, El Salvador 20k); only post-census Venezuelans are shown. Either add MEX
rows to taxonomy/overlays/second_generation.csv (people by origin) or let the MEX adapter read the
census birthplace question.

### 1h. Country labels
docs/compositions.csv shows "GLP", "MTQ", "GUF", "BES" as country names (no Natural Earth name
match). Add Guadeloupe, Martinique, French Guiana, "Bonaire, Sint Eustatius and Saba" to the
name table used by pipeline/webdata.py.

## 2. Shared taxonomy (proposal files)

- **americas_new_leaves.csv**: `mix.moreno_dom` (DOM moreno+mulato 29.9%), `mix.mulatto_hti`,
  `mix.dougla` (TTO 7.66%), `mix.caymanian`, `afd.caribbean_netherlands`, `nwe.mennonite`
  (Belize 3.84% ethnic group; Canada 70k/155k), `ind.maya_unspecified` (US 180-300k),
  `ind.embera_chami` (COL 77,714), `afd.quilombola` (needs 1f). All are used by the region's
  national_targets.csv / crosswalk.csv except `afd.quilombola`.
- `mix.saint_helenian` is used by sources/FLK/national_targets.csv; it is proposed in
  africa_new_leaves.csv (parent mix.africa), so it is not repeated here.
- **americas_renames.csv**: `mix.mestizo_cri` -> "Mestizo (Costa Rica)" (whites are now White
  Costa Rican); `afd.sint_maartener` -> "Sint Maartener and Saint-Martinois" (used for French
  Saint-Martin).
- **americas_overrides.csv**:
  - `(ARG, CHL, PER, ECU, PAN, DOM, URY, CRI, MEX, BRA, BOL, PRY, ABW, CUW; VEN)`: Venezuelan
    census colour mix without Indigenous and foreign-born (removes Wayuu in Peru/Chile/Argentina,
    fixes the stale 30% Afro share).
  - `(ARG, CHL; BOL)`, `(ARG, CHL; PER)`, `(ARG; PRY)`: non-Indigenous mixes, because the Argentine
    and Chilean census Indigenous counts (now in their national_targets.csv) already include
    immigrants (Chile's Quechua 0.79% vs census 0.2%).
  - `(USA, PHL)`, `(CAN, PHL)`: ACS home languages (Tagalog 92%, Ilocano 5% …) instead of the
    Philippine national mix (removes ~285k Maguindanao/Maranao/Tausug/Manobo in the US).
  - `(CAN, LKA)`: Sri Lankan Canadians mostly Tamil (StatCan mother tongue Tamil 140,720 vs
    Sinhala 16,335).
  - `(USA, NGA)`: Hausa 2.5% (ACS Chadic 8,565 vs Kru/Ibo/Yoruba 322,255); Yoruba/Igbo 50/50
    is a judgement.
  - `(USA, IRN)`: Persian 93% (ACS Persian 391,113).

## 3. Deferred (owner decision or data not found)

- **Levantine and other descent communities without a census measure**: Syrian/Lebanese in
  Argentina (estimates 1.2-3.5M), Brazil (0.9-10M; IBOPE 2019 survey 11.6M "Arab-origin"),
  Mexico (0.5-0.7M), Colombia, Venezuela (0.7-1M Syrian); Palestinians in Chile (0.4-0.5M,
  government estimate), Honduras (0.1-0.3M), El Salvador (60-150k); Maronites in Argentina;
  Chinese descendants in Panama (50-300k); Japanese descendants in Mexico (79k); Roma in Brazil
  (0.5-1M). All are descent estimates that overlap with white/mestizo majorities, with ranges of 2-10x.
  The owner should decide whether such communities get a cited overlay (like
  european_minorities.csv) and at which end of the range.
- **Guatemala**: Ch'orti', Poqomchi', Q'anjob'al, Achi, Popti' still use the equal "previous model"
  blocks; needs the INE 2018 table of Maya by linguistic community (only four communities
  were verified, from the auditor's Compendio citation).
- **Ecuador**: Kichwa pueblo split needs the INEC 2022 pueblo table (2010 counts in the audit
  were quoted from memory).
- **Paraguay**: Mennonite colonies (~0.6%) - no census figure found (INE 2022 indigenous census
  does not cover them); `nwe.mennonite` is ready once a figure is found.
- **US diaspora mixes without a citable split**: Ethiopian (Amhara vs Oromo), Pakistani
  (Sindhi, Saraiki, Baloch), Burmese (Karen, Chin vs Bamar). ACS language counts mix origin
  countries (Urdu, Panjabi) or omit groups (Chin, Tigrinya); refugee arrival data by ethnicity
  (WRAPS) would settle Burma.
- **US Somali** 439k on the map vs 221,043 (2020 DHC-A alone or in combination): the crosswalk
  maps only Somali answers to `horn.somali`; the excess likely comes from vague "African"/"Black"
  answers resolved over Minnesota/Ohio tracts. Needs the build's resolve diagnostics.
