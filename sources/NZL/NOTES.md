# New Zealand (NZL)

**Source.** Stats NZ 2023 Census, "2023 Census totals by topic for individuals by SA2" (ArcGIS Online
feature service of StatsNZGeospatial, layer 0 clipped to coastline): ethnicity grouped total
responses (level 1: European, Māori, Pacific Peoples, Asian, MELAA, New Zealander, Other nec, Not
elsewhere included) and the usually resident population, with SA2 2023 polygons in the same layer.
National SA2 sums equal Stats NZ's published 2023 totals (European 3,383,742; Māori 887,493; Asian
861,576; Pacific 442,632; MELAA 92,760).

**Why level 1.** The level-3 table by SA2 (Aotearoa Data Explorer dataflow CEN23_ECI_016,
"Ethnicity (detailed total responses level 3), age, and gender … SA2") exists, but its data endpoint
(api.data.stats.govt.nz) returns 401 without a Stats NZ subscription key (free registration at
portal.apis.stats.govt.nz). Datafinder downloads also need an account. With a key the upgrade is:
`GET https://api.data.stats.govt.nz/rest/data/STATSNZ,CEN23_ECI_016,1.0/2023..all.99.99` (header
`Ocp-Apim-Subscription-Key`), then split each SA2's level-1 counts by its own level-3 mix.

**Method.** Total responses are scaled to each SA2's persons (brief §5). Level-1 groups are split by
2023 national level-3 counts (rule 8; figures from Wikipedia's "Demographics of New Zealand", which
reproduces Stats NZ's table — a labelled mirror):
- European: NZ European 91.6 %, British and Irish 3.6, South African European 1.4 (`edn.white_zaf`),
  Dutch 0.9, Australian 0.9, other European 1.5 (`nwe.european_unspecified`).
- Pacific: Samoan, Tongan, Cook Islands Māori, Niuean, Fijian in proportion to their responses
  (smaller Pacific groups are absorbed; the five named groups' responses exceed the level-1 total
  because of multiple Pacific responses).
- Asian: Indian 33.9 %, Chinese 32.4, Filipino 12.6, Korean 4.5, other Asian 16.6 % →
  `unk.other_unspecified` (no pan-Asian leaf).
- MELAA → `unk.other_unspecified` (spans three L1s); New Zealander → `edn.new_zealander`.
Confidential cells (-999) count as 0. `rescale_group` = territorial authority 2023 (by the SA2's
representative point).

**Limits.** The split is uniform inside each level-1 group: Indian and Chinese dots are mixed in the
same proportion everywhere; Auckland's very different local Asian mixes are not shown. Treat this as
an interim Tier 1 (level 1 local, level 3 national).

**Check (build 2026-12-01: 52,290 dots).** Person shares after rescaling vs national response shares
(level-1 responses / all responses, 5.72 M): European groups 59.5 vs 59.1; Māori 15.1 vs 15.5;
Pacific 7.6 vs 7.7; Asian (Indian + Chinese + Filipino + Korean + other Asian) 15.1 vs 15.1;
New Zealander 0.75 vs 0.75. All within 1 pp. still_unlabelled_pop = 0.
