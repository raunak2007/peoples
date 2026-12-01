# Nepal (NPL) — notes (national targets only, Tier 4)

`national_targets.csv` (new, audit 5, 1 Dec 2026) replaces the EPR 2021 sizes split by approximate
2011 shares (taxonomy/seed xwalk_epr). Shares sum to 1.

Source: NSO Nepal, National Population and Housing Census 2021, as tabulated in the Nepal Statistical
Year Book 2023: Table 1.5 (142 castes/ethnicities) and Table 1.6 (124 mother tongues), total
29,164,578.

Method (the taxonomy names hill and Janajati groups by ethnicity and Madhesi groups by language):

1. **Janajati and other ethnic groups** take their Table 1.5 count. Rai sub-groups counted separately
   in 2021 (Bantawa, Chamling, Kulung, Yamphu, Nachhiring, Bahing, Thulung, Khaling, Aathpahariya,
   Mewahang, Sampang, Loharung) → `tbu.rai`; Rana Tharu → `dsa.tharu` (an alt name there); Pun →
   Magar; Pahari and Phree (Newar-related) → Newar; Ghale, Hayu, Kusunda, Bankariya, Nurang →
   `tbu.other_himalayan`; Bhote → `tbu.bhutia` (15,818; the model had 108,650); Dolpo, Lhomi, Walung,
   Lhopa, Topkegola, Mugal, Karmarong, Chumba/Nubri → `tbu.other_tibetic`; Gond → `dsa.gond`; Marwadi
   → `sas.marwari`; Bangali → Bengali; Meche → Bodo; Koche → Koch; Raute → Raji; Surel → Sunuwar.
2. **Hill castes and hill Dalits** (Kshetri, Brahman-Hill, Thakuri, Sanyasi, Bishwokarma, Pariyar,
   Mijar, Gaine, Badi; 11.29M) → `sas.nepali`, except the speakers of Doteli and the Far-Western
   varieties counted separately in Table 1.6 (Doteli, Baitadeli, Achhami, Bajhangi, Bajureli,
   Darchuleli, Dadeldhuri; 1,012,040), which go to `sas.doteli`. Khash, Jumli and Dailekhi stay Nepali.
3. **Madhesi castes, Musalman and other Tarai groups** without an ethnic leaf (60 categories,
   7,746,301) are split by the Tarai mother tongues of Table 1.6 (Maithili, Bhojpuri, Bajjika, Avadhi,
   Urdu + "Musalman", Magahi, Hindi, Angika; 7,835,729). The pool and the language total differ by
   1.1%, so these leaves match the census language shares (Awadhi 2.93% vs 2.96%, Urdu 1.46% vs 1.42%).
4. **Foreigner** (137,407) → `unk.foreign_unspecified`, filled from UN DESA 2024 stock with the
   existing NPL overrides (India-born → Madhesi languages, China-born → Tibetan, Bhutan-born → Nepali).
   "Others" and "Not stated" → `unk.no_response`.

Rejected as separate leaves (below 50,000 and 0.5%): Bantawa, Chamling, Kulung (in Rai), Ghale,
Khawas (in the Madhesi pool), Pahari (Newar). Rana Tharu (83,308) stays in Tharu, where the taxonomy
lists it.

Confidence: high for ethnic counts; medium for the language split of the Madhesi pool and for Doteli.

## Sources

- NSO Nepal, Nepal Statistical Year Book 2023, Tables 1.5 and 1.6, https://giwmscdnone.gov.np/media/pdf_upload/Nepal%20Statistical%20Year%20book%202023_e3ovoqz.pdf

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| sas.nepali | 40.06 | sas.nepali | 35.24 |
| sas.maithili | 9.75 | sas.maithili | 10.92 |
| tbu.magar | 7.37 | tbu.magar | 6.94 |
| dsa.tharu | 6.82 | dsa.tharu | 6.48 |
| tbu.tamang | 6.02 | sas.bhojpuri | 6.17 |
| tbu.newar | 5.91 | tbu.tamang | 5.62 |
| sas.bhojpuri | 5.42 | tbu.newar | 4.65 |
| sas.bajjika | 2.63 | sas.bajjika | 3.84 |
| sas.urdu | 2.52 | sas.doteli | 3.47 |
| tbu.rai | 2.39 | sas.awadhi | 2.93 |
