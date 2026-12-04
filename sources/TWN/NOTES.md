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


## Audit 5 (1 Dec 2026): crosswalk changes

- `RIS|residual` (non-indigenous registered population, was all `eas.han.unspecified`) is split
  nationally by the Hakka Affairs Council 2021 survey, single self-identity, as reported by the Ministry
  of the Interior (Population Policy Data Collection 2022, p. 63:
  https://www.ris.gov.tw/documents/data/5/2/3/PopulationPolicyDataCollection%282022%29.pdf): Hoklo
  71.3%, Hakka 15.7%, Mainlander 5.0%, Indigenous 3.0% → Hoklo 0.758, Hakka 0.167, Mainlander 0.053
  of the residual. Correction to the note above: the council does publish township estimates (2021
  survey report); a per-township split needs adapter code (requested in
  taxonomy/proposed/east_se_asia_pacific_notes.md).
- Marriage migrants (MOI foreign and mainland spouses, Jan-Oct 2020, https://data.gov.tw/en/datasets/13503:
  Vietnam 110,217, Indonesia 30,742, Philippines 10,270, Thailand 9,252, Cambodia 4,341, mainland China
  350,686) are given as shares of a ~23.2M residual (includes spouses not yet naturalised, who were
  otherwise not shown). Confidence: medium (Han split), low (spouses).


## City detail (4 Dec 2026): village placement

- Counts are unchanged (townships). After the overlays, each township's people are placed on its
  villages (`fine_labels` / `fine_counts`, `pipeline.build.refine_fine`): indigenous peoples by the
  MOI village table (16 peoples, Pingpu peoples -> `CIP|平埔原住民`, not declared; Oct 2026), the
  Han and marriage-migrant residual by village population minus indigenous (ODRP014, same month),
  split by the crosswalk's national shares. Migrant workers have no village weights and fill the
  villages up to their share of the register.
- Polygons: taiwan-atlas 2021.9.20 `villages-10t.json` (7,701 villages, MOI/NLSC), matched to the
  register by the 11-digit village code (7,675 of 7,781). The 106 villages created since 2021
  (0.46 M people: Linkou, Zuoying, Taoyuan, Zhongli ...) are spread over the township's 2021
  villages that left the register, else over all its villages by population.
- Check (dots by village, townships with 3,000+ indigenous people): in Hualien and Taitung
  townships the indigenous share by village follows the table (correlation 0.90-0.97 in 13 of 15
  such townships, e.g. Taitung City 0.93; Hualien City 0.54); in New Taipei and Taoyuan, where indigenous people are 1-3% of a township, a village
  holds a few dots and the comparison is dot noise. Group totals are unchanged.
