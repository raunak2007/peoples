# Oman (OMN) — notes (national targets only, Tier 4)

`national_targets.csv`: Omanis 56.8% (NCSI mid-2024 via GLMM 11432); the 43.2% expatriates split by
NCSI 2018 population by country of citizenship (selected nationalities: India, Bangladesh,
Pakistan, Egypt, Philippines, Uganda, Sri Lanka, Nepal, Tanzania, Indonesia, Ethiopia; the
remaining 5.9% → `unk.foreign_unspecified`), each converted to leaves with origin_mix(…, "OMN") when
the file was written (2026-12-01). Regenerate after the origin countries are rebuilt.
Omani/expatriate counts by wilaya (2021-2023, GLMM 10857) were downloaded but not used: the only
boundaries at hand (geoBoundaries OMN ADM1, 2010) predate the 11 governorates. An adapter on wilaya
boundaries would be the upgrade. India's whole mix is applied (Kerala bias not corrected).
