# Afghanistan (AFG) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

No census. CIA pre-2014 estimate (the current Factbook lists groups without shares). 'Other 4%' split over Pashai, Nuristani, Qizilbash etc. by the previous model. The previous map was already close; this file mainly makes it stable.

Confidence: high.

## Sources

- CIA World Factbook, Afghanistan, ethnic groups (pre-2014 edition, last with shares

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| iac.pashtun | 40.96 | iac.pashtun | 42.00 |
| iac.tajik | 24.96 | iac.tajik | 27.00 |
| tms.hazara | 10.98 | tms.hazara | 9.00 |
| tms.uzbek | 7.99 | tms.uzbek | 9.00 |
| iac.aimaq | 5.90 | iac.aimaq | 4.00 |
| sas.pashai | 2.86 | tms.turkmen | 3.00 |

## Audit 5 (2026-12-01): national survey instead of CIA

Both auditors showed that every national sample survey disagrees with the CIA 2013 shares. The targets now follow The Asia Foundation,
Survey of the Afghan People 2019, appendix 2, D-14 (15,930 adults; opened and checked): Pashtun 39, Tajik 37, Hazara 11, Uzbek 8,
Turkmen 1, Sadat 1, Arab 1, Pashai 1, Nuristani 1; Baloch, Kyrgyz, Aimak, Qizilbash, Gujar, Temori, Jamshidi <0.5 each. Other rounds
(2015-2021) give Tajik 34-39%, Aimaq 0-1%, Turkmen 1-2%.
- 'Sadat' (Sayyids, a descent status) are counted with Tajiks; 'Arab' → Central Asian Arab (new in Afghanistan).
- Aimaq 0.8% (incl. Temori/Jamshidi), Baloch 0.5%, Turkmen 1.2%, Qizilbash 0.2%, Kyrgyz 0.1%, Gujar 0.2%.
- Pashtun 38.5% is kept at the survey value although adult surveys under-cover insecure, mostly Pashtun districts.
Confidence: medium (adult surveys, no census). The 'Confidence: high' above referred to the CIA file and no longer applies.

Kabul still lies inside the 1960s Pashtun polygon and Panjshir inside a Pashai one; placement is a homeland-map issue (proposals notes).

### Before and after (audit 5)

| Before (docs/compositions.csv) | % | After (national_targets.csv, before resolution of unk.* and national-origin leaves) | % |
|---|---|---|---|
| iac.pashtun | 42.00 | iac.pashtun | 38.50 |
| iac.tajik | 27.00 | iac.tajik | 36.50 |
| tms.hazara | 9.00 | tms.hazara | 11.00 |
| tms.uzbek | 9.00 | tms.uzbek | 8.00 |
| iac.aimaq | 4.00 | tms.turkmen | 1.20 |
| tms.turkmen | 3.00 | mena.central_asian_arab | 1.00 |
