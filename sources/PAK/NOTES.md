# Pakistan (PAK) — notes

## Source

PBS 7th Population and Housing Census 2023, Table 11 *Population by mother tongue, sex and
rural/urban*, direct XLSX from https://www.pbs.gov.pk/result-excel/ (district files: KP, Punjab,
Sindh, Balochistan; Islamabad). Each district block is followed by its tehsils / talukas /
sub-divisions / sub-tehsils (591 in all); these sum exactly to the districts (the adapter checks).
KP's "Malakand Protected Area" is a district-level block without the "DISTRICT" suffix.
The national file is used only as a check. Basis `language`.

Mother tongues → leaves (`crosswalk.csv`): Urdu `sas.urdu`, Punjabi `sas.punjabi`, Sindhi
`sas.sindhi`, Pushto `iac.pashtun`, Balochi `iac.baloch`, Kashmiri `sas.kashmiri`, Saraiki
`sas.saraiki`, Hindko `sas.hindko`, Brahvi `iac.brahui`, Shina `sas.shina`, Balti `tbu.balti`,
Mewati `sas.mewati`, Kalasha `sas.kalasha`, Kohistani `sas.kohistani`. "Others" (1.4%) →
`sas.unspecified` (low); in Balochistan → `unk.other_unspecified`, because there it is mostly
Quetta's Hazaragi/Dari speakers (8% of Quetta), not Indo-Aryan. "Others" is 99.8% of Upper Chitral
and 88% of Lower Chitral (Khowar); with a cited second source it could go to `sas.khowar`, but
rule 8 keeps it unspecified here.

## AJK and Gilgit-Baltistan

No Table 11 exists for Azad Jammu & Kashmir or Gilgit-Baltistan, so they have no units. Grid
cells there within 5 km of a tehsil join that tehsil (part of the 0.83M `filled_pop`); the rest,
**5.28M people (2.1% of the 2025 grid)**, form the pipeline's rest unit and get Pakistan's national
mix (`rest_pop` in data/stats/PAK.json). That mix (mostly Punjabi, Pashto, Sindhi) is wrong for
both territories (Pahari-Pothwari/Kashmiri/Gujari in AJK; Shina, Balti, Burushaski, Khowar, Wakhi
in GB). R21 says these territories should fall back to Tier 4; a per-territory source or a model
fallback for the rest unit would fix it (pipeline change, not done here).

## Boundaries and matching

OCHA COD-AB Pakistan adm3 (HDX `cod-ab-pak`, valid from 2022-09-09, CC BY-IGO) read from the
geodatabase zip. 2023 tehsils differ in places (new districts and sub-tehsils, Karachi's
sub-divisions vs the old towns, Peshawar and Lahore's new tehsils). Matching, in `match_units`:

1. normalised names within the province (suffixes such as TEHSIL/TALUKA/SUB-DIVISION and "Town"
   removed; `ALIAS` for renamings such as Khar Bajaur→Khar, 18-Hazari→Athara Hazari,
   Koh-e-Suleman→D.G Khan (Tribal Area)); duplicate names go to the district of the same name;
2. fuzzy names (difflib ≥ 0.75) only inside the COD districts linked to the census district;
3. a district's unmatched tehsils become one `-REST` unit over its unclaimed COD tehsils, or, if
   none are left, the whole census district becomes one `-ALL` unit;
4. unclaimed COD tehsils (e.g. Rakhni, now part of Barkhan tehsil; Lotkoh, Mulkhow, Balambat, Munda) join the nearest unit of
   a linked census district;
5. `merge_mismatched` reads the population grid (read-only) and merges a district into one unit
   when any of its units has a grid/census ratio, relative to the district's own ratio, outside
   0.5–2.0 — a sign that the 2022 polygon does not hold the 2023 tehsil (Karachi South, Malir,
   Hyderabad, Kohistan, Lower/Upper Dir, Killa Abdullah, Gwadar, Lasbela, Mastung, Kachhi, North
   Waziristan, Shangla, Kolai Palas).

Result: 384 units — 328 tehsils, 7 district remainders, 49 whole districts. 79.0M people (33%) are
placed at district level. Matching is deterministic (checked with several hash seeds).

## Checks

Build 2026-12-01: 2,532,023 dots; grid 253.2M (2025) vs census 240.5M (2023).

| leaf | build share | census share |
|---|---|---|
| sas.punjabi | 37.08 | 36.98 |
| iac.pashtun | 18.14 | 18.15 |
| sas.sindhi | 14.78 | 14.31 |
| sas.saraiki | 11.94 | 12.00 |
| sas.urdu | 8.79 | 9.25 |
| iac.baloch | 3.22 | 3.38 |
| sas.hindko | 2.48 | 2.32 |
| sas.unspecified | 1.32 | 1.30 |

All within 1 percentage point. Urdu is lower and Sindhi higher, most likely because the 2025 grid puts
relatively fewer people in Karachi than the 2023 census did, and the AJK/GB rest unit (2% of the
grid) takes the national mix. 88 units are more than 15% off the grid; 1st–99th percentile ratio
0.62–1.54.

## Not done / wanted

- A per-territory source for AJK and GB (not searched beyond PBS).
- `sas.khowar` for Chitral's "Others" given a citable count.
- Hazara (Quetta) cannot be separated: no Hazaragi category.

## Audit 5 (1 Dec 2026)

No crosswalk change. The audit's Pakistan items all need code or shared-file changes, written up in
`taxonomy/proposed/south_asia_notes.md`:

- **AJK and Gilgit-Baltistan** (5.28M on the national mix): use a per-territory composition —
  AJK Statistical Year Book (Pahari-Pothwari ~68%, Gojri ~19%, Kashmiri ~5%; district language
  estimates, Table 15.33) and GB MICS 2016-17 (Shina, Balti, Burushaski, Khowar, Wakhi). This fixes
  the Balti, Shina, Burusho, Pahari-Pothwari, Gujjar and Dogri rows and removes ~770k Sindhi, ~630k
  Saraiki and ~170k Baloch dots now drawn in Kashmir and the Karakoram.
- **District-scoped crosswalk keys** (`MT|<prov>|<district>|OTHERS`): Upper and Lower Chitral's
  "Others" (~474k, 88-99.8% of residents) → `sas.khowar`; Quetta's "Others" (~186k, 86% of
  Balochistan's) → `tms.hazara` once a source confirms they are Hazaragi/Dari speakers. A province key
  would smear Khowar over Mansehra and Swat and Hazara over Lasbela, so it is not done here.
