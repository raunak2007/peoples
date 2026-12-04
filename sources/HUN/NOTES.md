# Hungary (HUN) notes

## Source (since 4 Dec 2026: city detail)
- KSH census 2022 database (nepszamlalas2022.ksh.hu/adatbazis), an open JSON API behind the
  single-page app: `GET /api/dataflows/WBS003/V67/d/<dims>`. Dataflow WBS003 "Population data by
  settlement" gives, for the country, 20 counties, 197 járás (Budapest's 23 districts are járás
  001-023) and 3,177 settlements (incl. one row per Budapest district), the population and four
  nationality blocks. Used: BEG_* ("belonging to the nationality based on all questions", the basis
  of national table 1.1.6.2), BEG_NA (no answer), T. Saved as
  `data/raw/hun/fine/ksh_nsz2022_settlement_ethnic.csv.gz` (wide; downloaded in the Europe-2 audit).
- Codes: BEG_GI Roma (cigány, incl. Boyash), BEG_GE German, BEG_D = total of the 13 domestic
  nationalities (not used: a person may belong to two), BEG_O other, BEG_HU Hungarian.
  NB: the audit's totals (Roma 419,273, Germans 284,307) summed settlements and Budapest twice; the
  correct national values are Roma 209,909, Germans 142,551 (= table 1.1.6.2).
- The previous source (106 constituencies, adults only, aggregated to 20 counties, placed inside
  counties by GREG homelands) is no longer read.

## Method
- Units: 174 járás + 23 Budapest districts, counts from the járás rows; rescale group = county.
- Groups: the 13 minorities = BEG_x; no answer = BEG_NA (published per area; before: the county
  residual split in the national proportion); Hungarian = T - minorities - no answer. Dual
  Hungarian + minority identities count in the minority only (unchanged rule). BEG_O stays in the
  Hungarian residual (unchanged).
- Placement inside each járás: settlements by `refine_fine` (fine_labels = GISCO LAU 2024
  settlements rasterised on the WorldPop cells; fine_counts = the same groups per settlement).
- Suppression: blank járás cells = county - published járás, by population; blank settlement cells
  = (recovered) járás - published settlements, by population.
- Roma overlay anticipation (`anticipate_roma`): the minorities overlay converts ~513k Hungarians to
  Roma per county (CoE 750,000), spread over the járás by Hungarian counts. Since refine_fine places
  Roma by census Roma weights, the Hungarian weights of each settlement are reduced by the expected
  conversions in proportion to its census Roma. Without it, settlements with 50%+ census Roma were
  drawn with 1.49x their census population; with it 1.22x (95th percentile of all settlements 1.08).

## Verification (build 4 Dec 2026)
- Stage totals (before overlays) vs the previous build: every minority within ±0.4%; no answer
  +4.6% (published value instead of the national-proportion split); Hungarians -0.6%.
- Final totals: Roma 750,000 (overlay target, unchanged), Hungarians +0.3%, Germans -2.9%,
  Slovaks -21%, Croats -16%, Romanians -12%, Serbs -13%. The minorities' falls come from `resolve`,
  which spreads the 1.09 M non-answers over each unit's mix: before, the units were GREG homeland
  classes where minorities were concentrated, so they received a large share of the non-answers;
  now the units are járás. Census-based expectation: census count x (1 + ~11% non-answers).
- D across settlements and Budapest districts (counts after overlays; source / map / each járás
  spread evenly): Germans 0.42 / 0.42 / 0.36, Slovaks 0.63 / 0.64 / 0.56, Roma 0.51 / 0.45 / 0.35
  (the overlay's added Roma follow Hungarians across járás).
- Places (map % vs census %): Méhkerék Romanian 70 (65), Hajós German 34 (32), Pilisvörösvár German
  19 (16), Tótkomlós Slovak 12 (12); Budapest VIII Roma 5.1 (2.4 census; overlay).
- Build 35 s, peak RSS 1.0 GB (was 9 s with the county model).
