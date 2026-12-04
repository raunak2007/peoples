# South Africa (ZAF)

**What was tried.**
- DataFirst Census 2011 Community Profiles (SAL) and 10% sample (catalogs 517, 485, 982): download
  needs a DataFirst login (free registration with a confidentiality declaration). No account here.
- Stats SA (www.statssa.gov.za) and SuperWEB2 (superweb.statssa.gov.za): Incapsula JavaScript bot wall.
- Census in brief 2011 via web.archive.org: blocked by the egress policy.
- census2011.adrianfrith.com: main/sub place marginals behind a GraphQL app; not used.
- **Used:** Code for South Africa's Wazimap database dump (git history of OpenUpSA/wazimap-za,
  commit a9c28be, `sql/census/populationgroup.sql` and `language.sql`): Stats SA Census 2011
  population group and first language for every ward, in two versions — 2011 wards (4,277) and
  2016 wards (4,392, re-aggregated). The 2016 version matches geoBoundaries ZAF ADM4 (MDB wards).

**Method (MILESTONE_0 R10, without the municipal cross-tab).** Each ward's 5 × 14 table of
population group × first language is fitted by IPF to the ward's two marginals. Seed
P(language | group):
- Black African: national 2011 shares from Stats SA SuperWEB (quoted in Wikipedia): isiZulu 28.1,
  isiXhosa 19.8, Sepedi 11.2, Setswana 9.7, Sesotho 9.3, Xitsonga 5.5, siSwati 3.1, Tshivenda 2.9,
  English 2.8, isiNdebele 2.6, Afrikaans 1.5, "other" 3.4 (spread as Other 1.6, Not applicable 1.1,
  Sign language 0.7).
- White: Afrikaans 59.1, English 35.0, other 5.9 (Other 3.0, Not applicable 1.5, Sign 0.2, African
  languages 1.2 in total).
- Coloured and Indian/Asian: language mix of wards where the group is ≥ 90 % (91 and 4 wards; e.g.
  Coloured Afrikaans 75.3 %, English 21.3 %).
- Other: national language distribution.
A floor of 1e-4 keeps every cell feasible. The 10%-sample municipal cross-tab (the preferred seed)
needs the DataFirst login; with it, `seed()` could become per-municipality.

**Crosswalk.** Black African × {isiZulu, isiXhosa, Sepedi, Setswana, Sesotho, Xitsonga, siSwati,
Tshivenda, isiNdebele} → the Bantu leaves (`basis: language`); Black African × other languages →
`bnt.black_south_african_unspecified`. White × Afrikaans → `edn.afrikaner`; White × English/other
→ `edn.white_zaf` (coordinator's instruction; `edn.english_south_african` exists and is a one-line
change). Coloured → `mix.coloured`; Indian or Asian → `sas.south_african_indian`; Other →
`unk.other_unspecified`.

**Boundaries.** geoBoundaries ZAF ADM4 names wards "<municipality> NNN"; matched on municipality
name + ward number (7 renamed municipalities mapped by hand, Emalahleni MP/EC separated by
province). All 41 Madibeng wards are named "Local Municipality of Madibeng 0" and are merged into
one unit (NW372). 4,352 units; `rescale_group` = local municipality (213). A first build rescaled
each ward to the 2025 grid on its own: WorldPop puts far more people (relative to 2011) into
suburban, formerly white wards, and the White share rose from 8.9 % to 16.1 %. Rescaling per
municipality keeps the census split between wards and only scales municipal totals.

**Check.** National shares from the adapter vs published 2011 (group share × language share):
Zulu 22.3 vs 22.5; Xhosa 15.6 vs 15.9; Pedi 8.9 vs 9.0; Tswana 7.8 vs 7.8; Sotho 7.4 vs 7.5;
Tsonga 4.4 vs 4.4; Swazi 2.5 vs 2.5; Venda 2.3 vs 2.3; Ndebele 2.1 vs 2.1; Coloured 8.9 vs 8.9;
Indian/Asian 2.5 vs 2.5; Afrikaner 5.1 vs 5.2 (59.1 % of 8.9 %). All within 1 pp.

**Limits.** 2011 data (2022 has no public sub-municipal release and a 31 % undercount). Within each
ward every group has the same spatial pattern.

**Build (2026-12-01, municipal rescale groups): 643,950 dots.** Shares after rescaling to the 2025
grid: Zulu 22.4, Xhosa 15.0, Pedi 9.1, Coloured 9.1, Tswana 7.5, Sotho 7.1, Black language not
stated 5.9, Afrikaner 5.2, Tsonga 4.6, white unspecified 3.8, Swazi 2.8, Indian 2.5, Venda 2.4,
Ndebele 2.2 — each within 1 pp of the 2011 census figures above (Xhosa −0.9 pp: Eastern Cape
municipalities grew less than the national grid). still_unlabelled_pop = 8.


## Audit 5 (1 Dec 2026)

- **Black African, first language 'Other'** (about 1.6% of Black Africans in the seed) now maps to
  `unk.foreign_unspecified`, which the resolve step fills with UN DESA 2024 migrants by origin (Zimbabwe,
  Mozambique, Lesotho, Malawi, Ethiopia, DR Congo, Somalia, Bangladesh ...). Before, it sat in 'Black South
  African, language not stated'; Zimbabweans (Census 2022: 1.01M Zimbabwe-born, 743,739 Shona speakers),
  Malawians, Ethiopians and Somalis were absent. This is a partial fix: the ward data are Census 2011, before
  much of that migration.
- English, Afrikaans, sign language and 'not applicable' among Black Africans stay in
  `bnt.black_south_african_unspecified`; a rename to 'Black South African, ancestry unspecified' is proposed
  (taxonomy/proposed/africa_renames.csv).
- White share (Census 2011 8.9% vs Census 2022 7.3%), Chinese South Africans and a move to Census 2022 wards are
  code/data changes (taxonomy/proposed/africa_notes.md).

## Census 2022 municipal totals (city detail audit 2, 4 Dec 2026)
- Each local municipality's population group counts are now Census 2022 (Stats SA dissemination API,
  `data/raw/zaf/fine/statssa_census2022_2011_popgroup_municipality.csv`; 213 municipalities, codes equal
  to the 2016 ward parents). `refresh_2022` scales each group's 2011 ward x first-language IPF cells
  inside its municipality to the 2022 total, so the 2011 ward and language pattern of each group is
  kept and the municipal totals are 2022. Census 2022 publishes no ward or language table.
- National shares: Black African 79.2 -> 81.5%, Coloured 8.9 -> 8.2%, Indian/Asian 2.5 -> 2.7%,
  White 8.9 -> 7.3%, other 0.5 -> 0.4% (equal to Census 2022). Final totals: Afrikaner -20%, white
  English -18%, Coloured -10.5%, Indian +11%, Xhosa / Tswana / Sotho / Ndebele +4 to +5%, Zulu +1%;
  migrant groups added by resolve and overlays unchanged within 1-2% (except small groups).
- Metros (white share 2011 -> 2022): Johannesburg 12.3 -> 7.0%, Tshwane 20.1 -> 13.4%, Cape Town
  15.7 -> 16.2%, eThekwini 6.6 -> 6.0%; Cape Town Coloured 42.4 -> 35.1%, eThekwini Indian 16.5 ->
  19.7%. Ward share correlation with 2011 inside each metro 0.995-1.000.
- Build 68 s, peak 2.0 GB.
