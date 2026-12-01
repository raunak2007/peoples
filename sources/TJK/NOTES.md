# Tajikistan (TJK) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2020 published Tajik, Uzbek, Kyrgyz, Russian and 'other 1.9%' only. Pamiris are counted as Tajiks; 2% is moved to `iac.pamiri` (approximate GBAO share; low confidence). Turkmen, Tatars and Arabs take their 2010 census shares out of 'other'; the rest of 'other' -> `unk.no_response`. Central Asian Arabs drop from 2.05% to 0.05%.

Confidence: high.

## Sources

- Agency on Statistics under the President of Tajikistan, Population and Housing Census 2020 (Rizoev 2020, 'Dissemination of the ... Census Data 2020'), as tabulated in Wikipedia 'Demographics of Tajikistan'
- Pamiris are inside census 'Tajik'
- Census 2010 shares of total (Turkmen 15,171, Tatars 6,495, Arabs 4,184 of 7,564,502) applied to 2020 'other'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| iac.tajik | 80.01 | iac.tajik | 84.10 |
| tms.uzbek | 11.98 | tms.uzbek | 11.30 |
| eeu.russian | 2.37 | iac.pamiri | 2.00 |
| iac.pamiri | 2.14 | unk.no_response | 1.56 |
| mena.central_asian_arab | 2.05 | tms.kyrgyz | 0.40 |
| tms.kyrgyz | 0.85 | eeu.russian | 0.30 |
