# Japan (JPN) — notes

**Source.** 2025 Census basic tabulation (released 2026-09-29), table 49-1: population by
nationality for 1,892 municipalities and designated-city wards: Japanese, Japanese/foreign
not stated, and 24 named foreign nationalities plus "other". Table 55 gives the national detail
(195 countries plus stateless/not stated) used to split "other" (two-level, D-011).

**Why not the ISA table 25-12-t2.** The verification notes name the Immigration Services
Agency's municipal table (about 196 nationalities). Its XLSX holds the data only in an Excel
Power Pivot model (`xl/model/item.data`, XPress9-compressed VertiPaq); the sheet has municipal
totals only. Installing a parser was not allowed here. The census table is a full count with the
same unit level and covers 99.4% of foreign residents in named categories.
Upgrade path: read the Power Pivot model on a machine with Excel, or use the e-Stat API (needs an appId).
Re-checked 4 Dec 2026 (city detail, `docs/reports/city_detail/impl_h.md`): e-Stat lists 25-12-t2 only
as this workbook (DB/API versions exist for 25-12-01-1 and 25-12-03-1, which are national), and
installing `pbixray` + `xpress9` was refused again. The gain would be the municipal split of "その他"
(257,041, 7.4% of foreign residents; Kawaguchi 12,219, mostly Turkish citizens of Kurdish origin;
Ōta 11,588; Shibuya, Shinjuku, Amagasaki), which now takes the national mix.

**Uploaded CSV (4 Dec 2026, `docs/reports/city_detail/impl_uploads2.md`).** The owner uploaded table 49-1
as e-Stat's CSV (`data/raw/jpn/fine2025/census2025_nationality_by_municipality.csv`). It is the same
table the adapter already used (2025 census, 1,892 municipalities incl. Tokyo's 23 special wards and
the designated-city wards): all 1,892 units x 28 columns are identical to `census2025_t49-1.xlsx`.
The adapter now reads the CSV (`census_table_csv`; aggregates dropped: national, prefectures,
特別区部, designated-city totals) and falls back to the XLSX. Output unchanged.

**Mapping.**
- 日本人 → `eas.japanese` (residual). Ryukyuan and Ainu are not counted by any source (rule 8);
  Okinawa's Japanese citizens are `eas.japanese`. The old Tier 4 build gave 1% Ryukyuan.
- 日本人・外国人の別「不詳」 (2,105,452; 1.71%) → `unk.unspecified` (rule 7). The census's
  不詳補完値 reference tables impute these; using them would be a documented alternative.
- 韓国、朝鮮 → `eas.korean_people` directly (Zainichi, whatever their passport).
- 中国: the census category includes Taiwan (assumption, consistent with census 中国 816,654 vs
  ISA 中国 930,428 + 台湾 73,256); split 92.7% CHN / 7.3% TWN with the ISA end-2025 ratio.
- Other named nationalities → `origin:XXX` rows, expanded with `pipeline.origin.origin_mix`
  (the origin's own build; EPR 2021 shares if no build; the row's group_id only as a last resort).
  At the last build only KIR, PLW, TUV (a few dozen people) lacked a build.
- Brazil and Peru: Nikkei overrides appended to `taxonomy/diaspora_overrides.csv` (JPN,BRA and
  JPN,PER). Nikkei share = Nikkei-descent purposes in ISA table 25-12-02 (child of a Japanese
  national, 3rd/4th-generation Nikkei, minor child of a long-term resident) over all holders of
  those statuses, applied to the 98.5% (98.7%) of nationals holding those statuses or permanent
  residence: Brazil 0.749, Peru 0.663. The rest takes IBGE 2022 / INEI 2017 shares.
- Stateless and country not stated (142,560) → `unk.foreign_unspecified`.

**Boundaries.** MLIT N03 2025-01-01 dissolved by 5-digit code; all 1,892 census codes match.
Dropped: six Northern Territories villages and 所属未定地 (no counts). Rescaled per prefecture.

**Check (shares of the build vs census).** Japanese 95.65 vs 95.47; not stated 1.70 vs 1.71;
Korean 0.28 vs 0.29; Chinese (Han + minorities) ≈ 0.62 vs 0.62. All within 1 pp.
`still_unlabelled_pop` 0. 183 municipalities differ from the grid by >15% (small towns; prefecture
rescaling keeps the census distribution).

**Known issues.** Selective emigration is not corrected except for Nikkei (e.g. Chinese
nationals of Korean ethnicity are not separated in Japanese data). Taiwanese nationals get
Taiwan's build mix, which now includes Taiwan's migrant workers (~4%); a JPN,TWN override would fix it.
