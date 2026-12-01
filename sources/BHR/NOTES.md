# Bahrain (BHR) — notes

Census 2020 (iGA, data.gov.bh Opendatasoft export): population by governorate (4) and nationality
group. Bahraini → `mena.bahraini`; GCC and other Arab nationals → `mena.arab_unspecified`;
Asian (43.4% of the population) → `unk.asian_unspecified`; African → `unk.african_unspecified`;
European → `nwe.european_unspecified`; North American → `edn.unspecified`; others → `unk.other_unspecified`.
No country-level breakdown of non-Bahrainis was found (LMRA data not on the portal), so
origin_mix is not applied. Governorates are placed with model_regions (D-020).
Check: Bahraini 48.3 vs 47.4 (grid rescaling by governorate), Asian 42.5 vs 43.4.

## Audit 5 (2026-12-01)

'European nationals' (was one vague leaf, 1.9%) are split in `crosswalk.csv` by the UN DESA 2024 Bahrain stock of European origins
(UK 2,748, France 1,715, Netherlands 296; the only European origins in the table), each with its origin mix. Pakistanis (and their
Pashtun/Baloch share) come through the BHR,PAK override when Asian nationals are resolved. Iranians are absent: the UN table has no
Iran row for Bahrain (proposals notes).
