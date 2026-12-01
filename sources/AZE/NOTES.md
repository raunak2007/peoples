# Azerbaijan (AZE) — notes (national targets only, Tier 4)

`national_targets.csv` (new, audit 5) replaces the EPR 2021 sizes + homeland map, which gave Tat 3.1% (census 0.28%),
Armenian 1.3% (census 178 people), Avar 0.001% (census 0.49%) and no Meskhetian Turks or Tsakhurs.

Source: State Statistical Committee, 2019 census (9,951,409): Azerbaijani 94.82, Lezgin 1.68, Talysh 0.88, Russian 0.71, Avar 0.49,
Turks (Meskhetian) 0.31, Tat 0.28, Tatar 0.18, Ukrainian 0.14, Tsakhur 0.13, Georgian 0.08, Jews 0.05, Kurd 0.04, Udi 0.04,
Armenian 0.002, others 0.16 (Wikipedia 'Demographics of Azerbaijan' citing azstat.org; the same shares are in the UN Demographic
Yearbook, audit 5 astra rows). The census did not cover Karabakh; its Armenian population left in September 2023 (UN mission
October 2023: 50-1,000 remained), so no Karabakh addition is made. Census 'Jews' → Mountain Jewish (the Jewish overlay sets the
final total). 'Others' → `unk.no_response`. No `unk.foreign_unspecified`: the census counts every resident.

Confidence: high (census). Placement inside the country still follows the 1960s homeland polygons (Tat on Absheron/Quba,
Avar/Tsakhur in Zaqatala-Balakan-Qakh), which is roughly right for these groups.

## Before and after

| Before (docs/compositions.csv) | % | After (national_targets.csv, before resolution of unk.* and national-origin leaves) | % |
|---|---|---|---|
| iac.azerbaijani | 91.49 | iac.azerbaijani | 94.82 |
| iac.tat | 3.05 | iac.lezgin | 1.68 |
| iac.lezgin | 1.97 | iac.talysh | 0.88 |
| iac.armenian_people | 1.29 | eeu.russian | 0.71 |
| iac.talysh | 1.28 | iac.avar | 0.49 |
| eeu.russian | 0.19 | iac.meskhetian_turk | 0.31 |
