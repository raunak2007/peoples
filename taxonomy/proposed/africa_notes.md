# Audit 5, Africa: proposals and open items

Companion to `africa_new_leaves.csv` (33 leaves), `africa_renames.csv` (4), `africa_overrides.csv`
(14 destination-origin mixes) and `docs/reports/audit_5/africa_resolution.csv`. Everything here needs the owner
or a pipeline change; nothing in this file is applied by the build.

## 1. Taxonomy requests the brief's leaf rule blocks

A new leaf may only go under a node whose children are all leaves. Two African L2 nodes hold one branch each,
so qualifying groups cannot be proposed there:

- `bnt.great_lakes` holds the branch `bnt.luhya`. Blocked: **Nyambo** (Tanzania, Afrobarometer 0.48-0.94%),
  **Batagwenda** (60,296) and **Banyaruguru** (53,027) (Uganda 2024 census Table 3.2). They stay in
  `bnt.other_great_lakes`.
- `waf.kwa` holds the branch `waf.akan`. Blocked: **Akposso** (122,369, 2.06%) and **Akebu** (63,135, 1.06%)
  (Togo RGPH 2010), **Gonja** (Ghana 2000 census 1.2%). They stay in `waf.ghana_togo_mountain` / `waf.guan`.
- Suggestion: move `bnt.luhya` and `waf.akan` one level down (e.g. under new L3 nodes) or relax the rule; then
  add `bnt.nyambo`, `bnt.batagwenda`, `bnt.banyaruguru`, `waf.akposso`, `waf.akebu`, `waf.gonja`.

Structure follow-ups for the proposed leaves:

- **Ovambo**: the eight proposed communities (`bnt.kwanyama`, `bnt.ndonga`, `bnt.kwambi`, `bnt.mbalantu`,
  `bnt.ngandjera`, `bnt.mbadja`, `bnt.kwaluudhi`, `bnt.kolonkadhi`) are siblings of `bnt.ovambo` (which keeps
  Ovambo n.e.c. and Angola's Ovambo). Better: make `bnt.ovambo` an L3 with these as children plus
  `bnt.ovambo.unspecified`. Angola's 2024 census 'Oxikwanyama' could then use the Kwanyama leaf.
- **Kavango**: if `bnt.kwangali` and `bnt.gciriku` are accepted, drop 'Kwangali' and 'Gciriku' from the alt
  names of `bnt.kavango`. Likewise drop 'Tchamba' and 'Ngangam' from `waf.other_gur` if `waf.tchamba` and
  `waf.ngamgam` are accepted.
- **Malbar (Réunion)**: `sas.malbar` sits under `sas.indentured_diaspora` (Indo-Aryan family) although Malbars are
  of Tamil origin; move it to the Dravidian family (a parent change, so not in the renames file).
- **'West African' family** (`waf`): it holds the Adamawa-Ubangi peoples of the Central African Republic, DR Congo
  and South Sudan, so 88% of the CAR is drawn as West African. Either rename the family (renames file: 'West and
  Central African') or split out a 'Ubangian and Central African' family for `waf.adamawa_ubangi`.

## 2. Pipeline and data changes (described, not made)

1. **DHS adapters drift from their own surveys** (NGA, MLI, CMR, COG, GIN, GAB, TCD, BEN). Unit shares are weighted
   by 2025 grid population, which moves national shares far from the survey's own weighted shares (from each
   country's stats meta: NGA Hausa 33.0 survey vs 25.3 grid-weighted, Yoruba 13.0 vs 17.4, Igbo 11.0 vs 14.7;
   MLI Dogon 7.2 vs 4.7, Songhai 4.1 vs 6.8; CMR Bamoun 4.9 vs 3.2, Boulou 3.3 vs 1.7; COG Kongo 54.2 vs 48.6;
   GIN Kissi 5.6 vs 3.9; GAB Mbede-Teke 5.4 vs 7.2; TCD Sara 30.9 vs 26.9). Proposal: an option in
   `dhs_regional.build` to IPF the unit x code matrix to the survey's national code shares (the same step as
   `census_fit`, with survey targets). Caveat: Mali's EDSM 2023-24 could not visit 19% of selected clusters,
   mostly in the north, so for Mali the grid may be nearer the truth; owner decision per country.
2. **Census fitting with newer censuses** (`census_fit=True` + a census national_targets.csv; each needs the
   adapter to opt in):
   - Zambia: 2022 census Table C3.0 (one census group per DHS code; Bemba 25.4% vs map 22.2, Ushi 0.87 vs 1.79).
   - Namibia: 2023 census ethnicity (UN Demographic Yearbook table 26, 81 categories; Ovambo 50.4% vs ~52 now,
     San 2.36 vs ~2.0). The crosswalk already splits codes by the census; fitting would fix code totals.
   - Liberia: 2022 census (other African 3%, non-African 0.2%, absent now).
   - Niger: 2001 census (Kanouri 4.68% vs map 6.9%).
   - Benin: RGPH 2013 sociocultural tables (Dendi 2.9% vs map 4.5%; Afrobarometer 6.8-7.6% self-ID).
   - Togo: RGPH 2010 table (CERD/C/TGO/18-19), already used for the splits inside codes.
3. **Post-census refugees**. Only Ukraine, Venezuela and Hong Kong arrivals are added after census dates. UNHCR
   end-2024 stocks (Refugee Data Finder API, read): Chad 1,109,357 Sudanese; Ethiopia 420,129 South Sudanese,
   171,105 Eritreans, 90,442 Sudanese; Kenya 192,825 South Sudanese (census 62,894); Uganda 975,020 South
   Sudanese, 556,998 Congolese; Mauritania ~290,000 Malians (UNHCR Feb 2026) vs UN DESA 122,945 Mali-born.
   Proposal: extend the post-census migrant step to UNHCR refugee stocks by origin, using the origin mixes in
   `africa_overrides.csv` where given (camp placement).
4. **Gabon**: Fang is 23.6% grid-weighted but 29.5% on the map, because the survey's 12.6% 'other' answers are
   resolved to the unit's stated mix (Libreville, Port-Gentil); 'not asked' (foreigners, 16.0% of respondents)
   ends up ~9.4%. Check how `unk.foreign_unspecified` and `unk.other_unspecified` are resolved in DHS units.
5. **South Africa**: the adapter uses Census 2011 wards. Census 2022 (White 7.3% vs 8.9% in 2011; 2.4M foreign-born)
   would need its ward tables. For Black Africans whose first language is English, Afrikaans, sign or 'not
   applicable', a within-race resolution (spread over the ward's Black language mix) would replace
   `bnt.black_south_african_unspecified`. Chinese South Africans (community estimates 250-350k, no census count)
   would need an overlay with a cited figure.
6. **Ethiopia**: zone tables of the 2007 census scaled to the 2025 grid give Oromo 38.2% vs 34.5% in the census,
   Amhara 23.6 vs 27.0. Decide whether to fit national totals (2007 census or CSA projections). Qemant
   (`horn.qimant` exists; 172,327 in 1994) have no 2007 code: a cited split of Central Gondar Amhara is needed.
7. **Lebanese overlay**: Côte d'Ivoire (45,000-100,000; ISS West Africa Report 13, NC State Khayrallah Center),
   also Senegal (15,000-30,000) and others; DHS codes cannot carry them. Extend the D-038 minorities overlay
   (urban cells) with cited counts.
8. **Kenya national_targets.csv** still lists `mena.arab_unspecified` (Kenyan Arabs 59,021); the crosswalk now
   maps them to `mena.omani`/`mena.yemeni`, so code 96's census target is 0.12 points low until the targets file
   is updated (outside audit 5's remit for adapter countries).
9. **Uganda**: `sources/UGA/source.yaml` still describes the 2014 census; national_targets.csv now uses the 2024
   census Final Report Vol. 1 Table 3.2 (url in NOTES.md). Update the metadata (year, title, url, sha256).
10. **Overrides** in `africa_overrides.csv` take effect only once merged into `taxonomy/diaspora_overrides.csv`;
    BDI and UGA national targets already route their immigrants through `unk.foreign_unspecified` so they use
    them. Most weights there are judgement (UNHCR publishes no ethnicity) and are flagged as such.

## 3. Not fixed (need sources)

- **South Sudan**: Komo 1.08% is a GREG homeland artefact; Kuku, Pojulu, Moru are 0 and Bari 0.9% while Toposa has
  the EPR 7.4%. No census by ethnicity exists; a cited national estimate is needed before writing
  national_targets.csv. The refugee/returnee overrides add some Equatorians.
- **Somalia**: Bajuni 0.5% is an unsourced allocation; the suggested ~10,000 has no citation.
- **Angola**: Portuguese 1% (CIA 'European 1%', undated) kept; no count of residents found.
- **DR Congo**: Banyamulenge (leaf exists) estimates range 50,000-400,000.
- **Congo**: Echira 1.1-2.1% (Afrobarometer) likely inside the DHS Punu code; no ratio to split it.
