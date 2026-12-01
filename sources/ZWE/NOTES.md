# Zimbabwe (ZWE) — notes (national targets only, Tier 4)

`national_targets.csv` sets national shares for the homeland-map model (audit 5, 1 Dec 2026). Shares sum to 1,
so groups not listed get no one; `unk.foreign_unspecified` (where listed) is filled with UN DESA 2024 migrants by
origin, and `unk.no_response` is spread to the area's mix.

## What changed (audit 5)

- New file (EPR 2021 sizes over GREG homelands before). The 2022 census asked language, not ethnicity:
  Shona 80.9%, Ndebele 11.5%, 13 minority languages 7%, English 0.3%, other 0.3% (via CIA final edition).
- **Subiya** (2.9% = 494k) was an artefact of the GREG 'Basubia' polygon near Hwange/Victoria Falls; Subiya live in
  Namibia's Zambezi region and Botswana's Chobe. Its share went to Tonga and Nambya (Matabeleland North), and
  the 'minority languages 7%' is split over the minority leaves by the previous model's shares (Ndau, Kalanga,
  Tonga, Nambya, and Malawian/Mozambican-origin Chewa, Makhuwa, Lomwe, Yao, Sena ...).
- **Europeans** 1.06% (178k) -> 0.25%, **Coloured** 0.01 -> 0.1%, Asians 0.05%: within the CIA's 2022 'other
  0.4% (Caucasian, Asiatic, mixed race)'; the split is judgement (audit 5 quoted 0.2/0.1/0.04 from a secondary
  source; ZIMSTAT's report could not be downloaded).
- Shona dialect clusters (Karanga, Zezuru, Korekore, Manyika) are not split: no census counts them.
- Shares were normalised after adding the non-African 0.4% (sum 1.0057 before).

Confidence: medium for Shona/Ndebele; low for minorities and non-Africans.

## Sources

- ZIMSTAT 2022 Population and Housing Census (language), via CIA World Factbook final edition (factbook.json mirror)
- CIA World Factbook, Zimbabwe: ethnic groups 2022 est.

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| bnt.shona | 76.49 | bnt.shona | 81.06 |
| bnt.ndebele_zimbabwe | 10.31 | bnt.ndebele_zimbabwe | 11.52 |
| bnt.ndau | 4.06 | bnt.ndau | 2.40 |
| bnt.subiya | 2.94 | bnt.tonga_zambezi | 1.54 |
| bnt.kalanga | 1.65 | bnt.nambya | 1.28 |
| bnt.tonga_zambezi | 1.13 | bnt.kalanga | 0.98 |
| bnt.nambya | 0.69 | nwe.english | 0.17 |
| nwe.english | 0.65 | bnt.chewa | 0.16 |
| bnt.chewa | 0.28 | bnt.makhuwa | 0.14 |
| bnt.makhuwa | 0.24 | bnt.lomwe | 0.11 |
