# French Polynesia (PYF) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 5, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

New: French Polynesia has no ethnic census since 1988; shares from the UN decolonisation working paper A/AC.109/2025/7 (Polynesian 65, Demis 16 -> `mix.demi`, Chinese 5 -> Hakka, Popaa 12 -> French). Polynesians split Tahitian / Marquesan / other by island-group population (estimate). Replaces the homeland map plus France's ethnic mix for France-born residents (Algerian Arab etc.).

Confidence: low (1988-based). Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- United Nations General Assembly, A/AC.109/2025/7, French Polynesia working paper, 'Territory at a glance': https://documents.un.org/api/symbol/access?l=en&s=A%2FAC.109%2F2025%2F7&t=pdf
- 1988 census of French Polynesia (last with ethnicity), as cited in Wikipedia 'French Polynesia'

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| aun.tahitian | 87.26 | aun.tahitian | 54.60 |
| nwe.french_people | 6.95 | mix.demi | 16.00 |
| aun.marquesan | 2.93 | nwe.french_people | 12.00 |
| mena.algerian_arab | 0.43 | aun.other_polynesian | 7.00 |
| pma.kanak | 0.35 | eas.han.hakka | 5.00 |
| eas.han.unspecified | 0.23 | aun.marquesan | 3.40 |
| edn.caldoche | 0.22 | unk.other_unspecified | 2.00 |
| seu.portuguese | 0.17 |  |  |
