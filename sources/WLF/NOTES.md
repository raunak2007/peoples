# Wallis and Futuna (WLF) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

The build showed 87% 'French' (audit 4 item 15). Note: there is no homeland polygon, so the model cannot keep Futunans on Futuna and Wallisians on Wallis; both leaves spread over both islands.

Confidence: high (Polynesian share), medium (island split). Rows marked 'estimate' in `source` are not from a published table.

## Sources

- INSEE / STSEE, Recensement de la population de Wallis-et-Futuna 2018 (11,558

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| nwe.french_people | 37.94 | aun.wallisian | 70.43 |
| edn.caldoche | 23.23 | aun.futunan | 27.07 |
| pma.kanak | 17.85 | nwe.french_people | 2.50 |
| mix.mixed_ncl | 6.56 |  |  |
| aun.wallisian | 3.40 |  |  |
| msea.viet | 2.58 |  |  |
| pma.ni_vanuatu | 2.18 |  |  |
| aun.futunan | 1.47 |  |  |
