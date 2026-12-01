# Croatia (HRV) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2021 (DZS). Croatian census counts all residents, so Bosnia-born Croats no longer appear as Bosniaks/Serbs (UN stock is not added when targets exist). Non-ethnic answers (2.2%) -> `unk.no_response`.

Confidence: high.

## Sources

- DZS Croatia, Census 2021, population by ethnicity, as tabulated in Wikipedia '2021 Croatian census'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| eeu.croat | 82.15 | eeu.croat | 91.63 |
| eeu.serb | 8.01 | eeu.serb | 3.20 |
| eeu.bosniak | 5.70 | unk.no_response | 2.17 |
| nwe.german_people | 0.75 | eeu.bosniak | 0.62 |
| eeu.ukrainian | 0.55 | eeu.roma | 0.46 |
| eeu.roma | 0.47 | seu.albanian_people | 0.36 |
