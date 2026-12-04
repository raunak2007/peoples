# Sri Lanka (LKA) — notes

**Since 4 Dec 2026 an adapter** (`adapter.py`, Tier 2a) replaces the national-targets model. The
model placed the census's national shares over GREG homelands; the adapter counts every DS division.

## Source

Department of Census and Statistics, *Census of Population and Housing 2024*, table A6 *Population
by ethnicity and district according to Divisional Secretary's Division* (XLSX from
statistics.gov.lk, CPH2024/PopulationA/A6): 25 districts, 340 DS divisions, ten groups, exact counts.
National 21,781,800, identical to Table 6.1.8 of the final report, which `national_targets.csv`
cites (that file stays as the model fallback; the adapter build does not read it).

| A6 column | leaf |
|---|---|
| Sinhalese | `sas.sinhalese` |
| Sri Lanka Tamil | `dsa.sri_lankan_tamil` |
| Indian Tamil / Malaiyaga Thamilar | `dsa.malaiyaha_tamil` |
| Sri Lanka Moor / Muslim | `dsa.sri_lankan_moor` |
| Burgher | `mix.burgher` |
| Malay | `aun.malay` |
| Sri Lanka Chetty | `dsa.sri_lankan_chetty` |
| Bharatha | `dsa.bharatha` |
| Veddhas | `dsa.vedda` |
| Other (9,160) | `unk.no_response` (spread to the unit's mix) |

A7 (religion by DS division) is saved next to A6 but not used: no religion-based leaves.

## Units

geoBoundaries LKA ADM3 (330 DS divisions, OCHA ROAP / Survey Department 2020, CC BY 3.0 IGO;
stored simplified to 0.0003°), district by ADM2 representative point. A6 names are matched within
the district: normalised exact, `ALIAS` (8), names without the bracketed part, then difflib ≥ 0.75
(51 spelling variants, all checked by hand, e.g. Thirukkovil/Tirukkovil, Pothuvil/Pottuvil).

Ten divisions created after 2020 have no polygon and are merged with the one they were carved from
(`PARENT`); the 2025 grid confirms each parent (grid people in the 2020 polygon vs the 2024 census
of parent + children): Baddegama ← Wanduramba (82k vs 79k), Hikkaduwa ← Madampagama + Rathgama
(111k vs 101k), Kothmale ← Kothmale West + East, Hanguranketa ← Mathurata, Walapane ← Nildandahinna,
Nuwara Eliya ← Thalawakele (220k vs 218k), Ambagamuwa ← Norwood (213k vs 204k), Balangoda ←
Kalthota, Kalmunai ← Kalmunai North. So 330 units; rescale group = district (D-014): the grid is
matched per district and the census distribution between divisions is kept.

## Checks (build 4 Dec 2026)

- Total 21,984,199 (grid). National shares: Sinhalese 74.53 (census 74.12), SL Tamil 12.02 (12.31),
  Moor 10.41 (10.48), Indian Tamil 2.75 (2.76), Burgher 0.14, Malay 0.12. Tamils are 2.3% below the
  old build because the 2025 grid has relatively fewer people than the 2024 census in Mannar (0.83 of
  the national grid/census ratio), Mullaitivu (0.87), Kilinochchi (0.93) and Batticaloa (0.94).
- DS divisions (share of the unit): Jaffna 92.8% SL Tamil; Manmunai North (Batticaloa town) 89.9%
  Tamil; Kattankudy 99.8% Moor; Kinniya 96.8% Moor; Eravur Town 87.3% Moor; Colombo DS 42.0% Moor,
  33.2% Tamil, 22.1% Sinhalese; Dehiwala 29.5% Moor; Akurana 67.0% Moor; Beruwala 37.9% Moor; Nuwara
  Eliya + Thalawakele 68.9% Indian Tamil; Maharagama 96.0% Sinhalese.
- Dissimilarity across the 330 units: Indian Tamil 0.80, SL Tamil 0.70, Moor 0.61 (0 before).
- The UN DESA migrant-stock floor (34,700 people of 38 origins, mostly India-born) no longer
  applies: it is for modelled countries, and the census counts every resident by ethnicity (India-born
  repatriates are Indian or Sri Lankan Tamils there). Foreign groups (Italian 4,797, Hindi 4,100 …)
  therefore drop out; only the Russian and Jewish minority overlays remain.
- Burgher and Malay relocation overlays now move 3.6k / 0.6k people instead of 18k / 19k: the census
  already places them in Colombo, Gampaha and Hambantota.

## Not done

GN-division ethnicity (14,000 divisions) was not found as a table; placement inside a DS division
follows the grid only.

## History: national targets (Audit 5, 1 Dec 2026)

`national_targets.csv` moved the model from Census 2012 to Census 2024 (Table 6.1.8): Sinhalese
74.12%, Sri Lanka Tamil 12.31%, Moor 10.47%, Indian Tamil 2.76%, Burgher 0.15%, Malay 0.12%, Chetty
and Bharatha 0.01% each, Veddas 1,373, "Other" 9,160 → `unk.no_response`. Source: DCS, CPH 2024 final
report, https://www.statistics.gov.lk/Resource/en/Population/CPH_2024/CPH2024_Final_Eng.pdf
