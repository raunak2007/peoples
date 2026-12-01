# Taiwan (TWN) — notes

**Sources.** MOI household registration ODRP014 (2026-10, village level, summed to 368
townships by district_code[:8]); Council of Indigenous Peoples A53000000A-110049-001 (indigenous
population by township, sex and people; list of 2026-11-27); Ministry of Labor migrant workers by
county and nationality (end 2025, A17000000J-030123-Q5d).

**Parsing.** The CIP rows give township names without the county; the county is taken from the
preceding county row in `Seq` order (aggregate rows 合計/臺灣省/福建省 skipped). `不分平地山地`
= lowland + mountain + Pingpu (checked). Pingpu (平埔原住民, registered since 2025, 3,981 people)
are all "people not declared"; they are separated and mapped to `aun.other_formosan`
(whose alt_names include Pingpu, Siraya).

**Mapping.** 13 peoples to their leaves; Thao, Hla'alua, Kanakanavu → `aun.other_formosan`
(would want own leaves); 尚未申報 → `aun.formosan_unspecified`. Registered population minus
indigenous → `eas.han.unspecified` (residual). Hoklo/Hakka/Mainlander are not split: the Hakka
Affairs Council publishes only national estimates (downloaded: hakka_DTST20171200004.csv) and
household registration stopped recording provincial origin in 1992 (rule 8). The old Tier 4 split
(EPR) is therefore dropped.

**Migrant workers** (857k, not in household registration) are county counts spread over the
county's townships by registered population (confidence low) and converted with origin_mix
(IDN, VNM, PHL, THA, MYS, MNG). Thai workers in Taiwan are mostly from Isan; THA's whole mix is
used (no cited override). About 0.15 M other foreign residents are not separately counted.

**Boundaries.** MOI/NLSC townships via the npm package taiwan-atlas 2021.9.20 (TGOS download
returned 403). TOWNCODE matches all 368 register townships.

**Check.** Indigenous share 2.68% of the source total (644,686 / 24.07 M incl. migrant workers);
build: Han 94.13 vs source 93.72 (grid 23.16 M vs source 24.07 M; differences come from per-township
rescaling). 168 townships differ from the grid by >15%.
