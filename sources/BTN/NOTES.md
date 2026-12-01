# Bhutan (BTN) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4
model. Shares sum to 1, so groups not listed get no one. The `unk.foreign_unspecified` row is filled
by the build from UN DESA 2024 migrant stock (each origin's mix, with
`taxonomy/diaspora_overrides.csv`).

Audit 4 replaced the EPR + homeland model (which put 18% of Bhutan in Arunachal peoples) with
estimates inside the CIA Factbook frame (Ngalop 50 / ethnic Nepali 35 / other 15).

**Audit 5 (1 Dec 2026):** no census asks ethnicity, but the Centre for Bhutan Studies' 2015 GNH
Survey (nationally representative, weighted, Bhutanese aged 15+) reports mother tongue (Table 65).
A major survey ranks above the CIA estimate, so the citizen 93.5% now follows it: Tshangla 33.72%
(Sharchop), Dzongkha 21.13% + Cho-cha nga-chakha 2.95% (Ngalop), Nepali 18.69%, Khengkha 8.05%
(proposed leaf `tbu.kheng`), Bumthangkha 2.89% + Kurtöp 2.93% + Nyenkha 1.70% + Dzala 1.22% + Chali
0.30% (proposed leaf `tbu.bumthap`, East Bodish), Dakpa 0.61% + Monpakha 0.19% (Monpa), Layap,
Brokpa, Lakha (other Tibetic), Gongduk + Lhokpu (other Himalayan), Tibetan 0.25%, Lepcha 0.15%,
others 4.30% (`unk.no_response`). Foreign-born 6.5% as before.

Caveats: mother tongue of adults, applied to all ages; Nepali-speakers fall from 29% (an estimate
that assumed the pre-1990s share) to 17.5%; the survey covers Bhutanese households. `tbu.kheng` and
`tbu.bumthap` are proposed in taxonomy/proposed/south_asia_new_leaves.csv; the build needs them
added to groups.yaml (else move those rows back to `tbu.ngalop`).

Indian workers (India-born 48,810) still take India's national language mix (Marathi, Telugu ...);
no cited split by Indian state was found (see taxonomy/proposed/south_asia_notes.md).

Confidence: medium.

## Sources

- Centre for Bhutan Studies and GNH Research, A Compass Towards a Just and Harmonious Society: 2015
  GNH Survey Report, Table 65, https://base.socioeco.org/docs/2015gnhsurveyreport.pdf
- UN DESA International Migrant Stock 2024
- (audit 4) CIA World Factbook 2021-2023 archives

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| tbu.ngalop | 36.00 | tbu.sharchop | 31.53 |
| sas.nepali | 29.25 | tbu.ngalop | 22.51 |
| tbu.sharchop | 27.00 | sas.nepali | 17.47 |
| sas.hindi | 1.70 | tbu.bumthap | 8.45 |
| tbu.other_tibetic | 1.00 | tbu.kheng | 7.53 |
| sas.bengali | 0.48 | unk.foreign_unspecified | 6.50 |
| sas.marathi | 0.44 | unk.no_response | 4.02 |
| dsa.telugu | 0.40 | tbu.monpa | 0.75 |
| dsa.tamil | 0.34 | tbu.other_himalayan | 0.46 |
| tbu.lepcha | 0.30 | tbu.other_tibetic | 0.41 |
