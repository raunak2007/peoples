# Western Sahara (ESH) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. The `unk.foreign_unspecified` row is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with `taxonomy/diaspora_overrides.csv`).

Replaces the homeland map's 99% `mena.bidhan` (audit 4 item 10). Sahrawis now use `mena.sahrawi`. No source counts residents by origin; the Sahrawi/settler split is an estimate. The Tindouf camps are in Algeria and not counted here. Moroccan settlers are split Arab/Amazigh roughly as Morocco's south (estimate).

Confidence: low (CONTESTED; needs the owner's confirmation). Rows marked 'estimate' in `source` are not from a published table.

## Sources

- No census by origin. HCP Morocco RGPH 2024 regional totals for Laâyoune-Sakia El Hamra and Dakhla-Oued Ed-Dahab (https://www.hcp.ma)
- UN DESA International Migrant Stock 2024

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| mena.bidhan | 99.12 | mena.sahrawi | 48.00 |
| waf.fula | 0.14 | mena.moroccan_arab | 42.00 |
| waf.wolof | 0.14 | mena.shilha | 6.00 |
| waf.balanta | 0.10 | mena.central_atlas_amazigh | 2.00 |
| waf.malinke | 0.06 | mena.riffian | 1.00 |
| waf.manjak | 0.05 | unk.foreign_unspecified | 1.00 |
| waf.toucouleur | 0.05 |  |  |
| waf.serer | 0.04 |  |  |
