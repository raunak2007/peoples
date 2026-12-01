# Timor-Leste (TLS) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 5, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

New: 2015 census mother tongue as ethnic proxy (Table 1 in Henderson et al. 2022): Tetun Prasa + Terik 36.7%, Mambai 16.6%, Makasai + Sa'ani 11.0%, Baikenu 5.9%, Kemak 5.8%, Bunak 5.5% ... Midiki uses the proposed leaf `aun.midiki`; the small Kawaimina/other languages stay in Other Nusa Tenggara and Maluku (2.3%). 'English' as mother tongue (7,271) is treated as unknown.

Confidence: high. Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- Timor-Leste General Directorate of Statistics, Census 2015, mother tongue, reproduced in Henderson et al. (2022) Table 1: https://pmc.ncbi.nlm.nih.gov/articles/PMC9411783/

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| aun.tetum | 36.81 | aun.tetum | 36.66 |
| aun.mambai | 12.93 | aun.mambai | 16.60 |
| aun.other_eastern_indonesia | 9.95 | pma.makasae | 10.99 |
| pma.makasae | 9.95 | aun.atoni | 5.87 |
| aun.kemak | 5.97 | aun.kemak | 5.85 |
| aun.atoni | 5.97 | pma.bunak | 5.48 |
| pma.bunak | 4.97 | aun.tokodede | 3.97 |
| aun.tokodede | 3.98 | pma.fataluku | 3.52 |
