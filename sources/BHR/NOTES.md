# Bahrain (BHR) — notes

Census 2020 (iGA, data.gov.bh Opendatasoft export): population by governorate (4) and nationality
group. Bahraini → `mena.bahraini`; GCC and other Arab nationals → `mena.arab_unspecified`;
Asian (43.4% of the population) → `unk.asian_unspecified`; African → `unk.african_unspecified`;
European → `nwe.european_unspecified`; North American → `edn.unspecified`; others → `unk.other_unspecified`.
No country-level breakdown of non-Bahrainis was found (LMRA data not on the portal), so
origin_mix is not applied. Governorates are placed with model_regions (D-020).
Check: Bahraini 48.3 vs 47.4 (grid rescaling by governorate), Asian 42.5 vs 43.4.
