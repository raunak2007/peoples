# United States — notes

## Sources

- **2020 Census Detailed DHC-A**, table T01001 (bulk zip, no key needed). 2,996 population groups:
  30 detailed Hispanic origins and, for each race, detailed groups "alone" and "alone or in any
  combination" (AOIC). Published for tracts when a group's noisy count is at least 22.
  The group list and codes come from the *2020 Census Hispanic Origin and Race Iterations List* (xlsx).
- **2020 Census P.L. 94-171**, P1 (race, 63 categories) and P2 (Hispanic, and not Hispanic by race)
  for every tract, from the 51 state zips plus Puerto Rico. These give the tract population and an
  exact partition of it. The Census API needs a key from this machine; the bulk files do not.
- **ACS 2020-2024 5-year** B04006 (ancestry responses) and B04007 (ancestry specified / not) at tract,
  used only to split White people who wrote no origin (rule 8 second source).
- **Boundaries**: 2020 cartographic boundary tracts (cb_2020_us_tract_500k). 84,414 tracts in the 50
  states and DC; the island areas and Puerto Rico are left to their own grids/adapters.

## Method (one person, one dot)

Per tract, P1/P2 give these pools, which add up exactly to the tract population:

| Pool | Size (US) | Split by |
|---|---|---|
| AIAN alone, any Hispanic origin | 3.73 M | AIAN tribes "alone" |
| Hispanic, not AIAN alone | 60.6 M | 30 Hispanic origins (ethnicity question) |
| Not Hispanic, one race (W, B, A, NHPI, SOR) | 253.6 M | that race's detailed groups "alone" |
| Not Hispanic, two or more races | 13.5 M | 1/k to each of the k races, then AOIC − alone of that race's groups |

Details and choices:

1. **Indigenous identity first.** All AIAN-alone people (including 1.47 M Hispanic) go to tribes, because
   the DDHC-A tribe counts include Hispanic people (Maya, Aztec, Mexican American Indian, Taíno…) and
   the brief puts Indigenous identity ahead of the mestizo residual.
2. **Hispanic people by origin, whatever their race** (coordinator: keep it simple). Mexican →
   mix.mestizo_mex, Puerto Rican → mix.puerto_rican, Dominican → mix.mestizo_dom, Salvadoran →
   mix.mestizo_slv, Spaniard → seu.spanish, "Hispanic"/"Latino"/"Spanish"/other → mix.latino_unspecified,
   Argentinean → edn.argentine. Hispanic Black people (about 1.2 M) are not split out as Afro-Latino:
   no tract table crosses origin with race.
3. **Hispanic people in the race tables.** DDHC-A race groups count people of any origin. Hispanic people
   who ticked a race box with no write-in sit in that race's "…, not specified" group; that group is
   reduced by the tract's Hispanic people of that race alone (P1 − P2) before it is used for the
   non-Hispanic pool. Hispanic answers in the race question (SOR "Mexican", "Hispanic"…) are dropped
   from the race tables.
4. **Shortfall.** Published "alone" groups do not fill a pool: people who reported two groups of one
   race (German and Irish: 43.7 M White people nationally) are in no "alone" group, groups under 22 are
   suppressed, and some catch-alls ("Other European" 3.4 M, "Other White, specified" 3.0 M, Hispanic
   "Hispanic"/"Latino"/"All other" 4.3 M, "Other Sub-Saharan African") are published only for states.
   The shortfall is split between (a) the tract's multiple-response counts (AOIC − alone, halved because
   each such person gives about two responses) and (b) the county's "unseen" mass of each group
   (county count minus its tracts' published counts, plus state minus counties for state-only groups),
   in proportion to their sizes. Without this, the 4.3 M state-only Hispanic answers were all assigned to
   Mexican (39.9 M instead of 35.9 M).
5. **Multiracial people** (brief section 5): each P2 combination of k races gives 1/k of its people to
   each race, split by that race's AOIC − alone counts in the tract (county, state if none). This keeps
   the multiracial people in their reported groups instead of a "Mixed" leaf. SOR answers "Mixed",
   "Biracial", "Multiracial" go to mix.unspecified.
6. **No write-in.** White checkbox only → edn.white_usa, unless ACS moves them (below). Black checkbox
   only (14.3 M) → afd.unspecified (rule 7: unspecified leaf under the best-known parent; 83% of US Black
   people who wrote an origin wrote African American, but the rest are not split, rule 8). Asian →
   unk.asian_unspecified, NHPI → aun.pacific_islander_unspecified, SOR → unk.other_unspecified, AIAN →
   ind.american_indian_unspecified.
7. **ACS ancestry for White, no write-in.** The edn.white_usa count from "Other White, not specified" in
   each tract is multiplied by the tract's ancestry-reporting rate (B04007 specified / total) and that
   part is split by the tract's ancestry responses among European, "American" and new-nation ancestries
   (B04006; "American" → edn.american). The rest stays edn.white_usa. About 51.8 M of 70.4 M moved.
   Caveats: ACS is a sample with large tract MOEs, counts responses (up to two per person), covers all
   races, and people who wrote no origin in 2020 may differ from those who did. Connecticut's 2020-2024
   ACS uses planning regions; tracts are matched on the unchanged tract code.
8. **Sub-person rows.** The allocation produces about 70 M (tract, group) rows, most under one person.
   Rows under one person are randomly rounded to 0 or 1 person (seeded by tract and group, unbiased),
   leaving about 8 M rows. The pipeline's own rounding to dots is equally unbiased.
9. **Memory.** States are allocated one at a time (peak about 3.5 GB in the adapter).
10. **Rescaling.** rescale_group = county (D-014). Tracts are about 3,900 people.

## Crosswalk

`crosswalk.csv` is generated by `build_crosswalk.py` (MAP for non-AIAN groups, keyword rules for the
1,187 AIAN groups; Alaska rules only for groups under the Alaska Native header). Codes are
"<block>|<group>" for blocks HISP, W, B, AIAN, A, NHPI, SOR, plus "ACS|<ancestry>". Regional
(starred) groups are subtotals and are not used.

National-origin answers that span several L1s use the country's majority or "unspecified" leaf:
Chinese → eas.han.unspecified, Asian Indian → sas.indian_unspecified, Nigerian → waf.nigerian_unspecified,
Congolese → bnt.congolese_drc_unspecified, Sudanese → mena.sudanese_arab (low), Bosnian → eeu.bosniak
(low), Kosovan → seu.albanian_people, Israeli → mena.jewish_unspecified, Iraqi → mena.iraqi_arab,
Malaysian/Bruneian → aun.malay, Singaporean → eas.han.unspecified, Bhutanese → sas.nepali (Lhotshampa
refugees), Guyanese/Surinamese → sas.indo_caribbean, Brazilian → mix.pardo_bra, Belizean →
mix.mestizo_blz, Mauritanian → mena.haratin, Sikh → sas.punjabi (religion answer).

Leaves I would want (not added; existing leaves used meanwhile):
- `mix.cuban_unspecified` "Cuban, unspecified" — Cuban origin (2.2 M) now uses edn.blanco_cub.
- Tribes over 2,000 people (alone) that fall into ind.other_north_american: Chumash, Yurok, Karuk,
  Klamath, Hupa, Pomo, Miwok, Haliwa-Saponi, Catawba, Costanoan (Ohlone), Miami, Acjachemem (Juaneño),
  Tongva (Gabrieleño), Otoe-Missouria, Gros Ventre, plus confederations (Warm Springs, Grand Ronde,
  Siletz, Colorado River Indian Tribes). Omaha, Nez Perce, Pawnee, Ponca and Wampanoag are listed as
  alt names of ind.other_north_american, so they were left there on purpose.

## Results

See the end of this file (filled after the build).
