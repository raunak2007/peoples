# Australia (AUS)

**Source.** ABS Census 2021 General Community Profile DataPack at SA1 (61,845 units): G01 Indigenous
status and G08 Ancestry (total responses). G08 "Other ancestry" is split with Table 4 (ancestry by
state, full classification, ~330 ancestries) of the ABS Cultural diversity data summary 2021.

**Method.**
1. Indigenous persons (G01): Aboriginal → `pma.aboriginal`, Torres Strait Islander →
   `pma.torres_strait_islander`, both → 50/50 (self-identification).
2. Remaining persons = total − Indigenous. They are spread over the SA1's G08 responses, excluding
   "Australian Aboriginal" (already counted via G01), and scaled to sum to the persons (brief §5).
   Ancestry not stated → `unk.no_response`.
3. G08 "Other" responses: split by the state's mix of every Table 4 ancestry outside the 30 G08
   categories (codes `T4|…`). Other Territories (state 9) use the national column. Table 4's residual
   sums to 3.73 M responses against 3.51 M in G08 "Other" (ABS perturbation and table differences);
   only the shares are used.
4. Units: SA1 2021 polygons; `rescale_group` = SA3 (D-014). 52,883 persons in "no usual address",
   migratory and offshore SA1s have no polygon and are dropped.

**Check (build 2026-12-01: 268,056 dots).** Shares of people vs Table 4 response shares (national):
English 23.6 vs 24.0; Australian 21.4 vs 21.7; Irish 6.8 vs 6.9; Scottish 6.1 vs 6.2; not stated 4.6
vs 4.5; Chinese 4.3 vs 4.0; Italian 3.2 vs 3.2; German 2.9 vs 2.9; Indian 2.4 vs 2.2. Aboriginal and
Torres Strait Islander: 2.9 + 0.2 % from Indigenous status (persons) vs 2.1 % "Australian Aboriginal"
ancestry responses; the difference (<1 pp) is the change of basis (self-identified status, one per
person). ABS's own "% of people reporting" figures (English 33.0 %, Australian 29.9 %) are higher
because people give up to two ancestries; the map splits each person (1/k).

**Choices to review.** Sikh → Punjabi (medium); Sudanese → `nsa.unspecified` (most Sudanese-ancestry
Australians came from what is now South Sudan); South African → `edn.white_zaf`; Mauritian →
`sas.indo_mauritian`; Singaporean → Han; Brazilian/Cuban → white leaves; Guyanese → mixed Guyanese;
Asian/Creole "so described" → `unk.other_unspecified`; African "so described" → `bnt.unspecified`.
Leaves that would help: Timorese, Malaysian, Sudanese and South African "unspecified" leaves; an
Anglo-Burmese leaf (now `mix.other`).
