# Audit 5, South Asia: proposals for shared files and code

Region files changed: sources/BGD, MDV, NPL (new national_targets.csv + NOTES.md), sources/LKA and
BTN (national_targets.csv + NOTES.md replaced), sources/IND/crosswalk.csv and NOTES.md,
sources/PAK/NOTES.md. New leaves: `south_asia_new_leaves.csv` (29 Indian tribes, 2 Bhutanese
East Bodish groups). **The IND crosswalk and BTN targets already use these ids**, so add them to
groups.yaml before the next build (or revert those rows: IND to the `was ...` group in each note,
BTN `tbu.kheng`/`tbu.bumthap` to `tbu.ngalop`).

## 1. Taxonomy follow-ups if the new leaves are accepted

- Remove from `dsa.other_adivasi_other` the alt names that now have leaves: Naikda, Dhanka, Damor,
  Patelia, Bhumia, Dhanwar, Binjhwar. Remove Konda Reddi from `dsa.other_dravidian_adivasi`.
- Owner question carried over from sources/IND/NOTES.md: caste-like ST categories (Karnataka
  Naikda/Nayaka/Valmiki/Beda 3.30M, Kunbi of the Dangs 65k, Kammara 56k, Marati of South Kanara 82k,
  Rabari of the Gir nesses 60k, Valmiki of the Andhra agency 71k). Not split here (brief: no caste
  splits of majority groups; owner's open question).
- Brahui family: either the rename in `south_asia_renames.csv` or move `iac.brahui` to the Dravidian
  family (dsa). Pashtun/Baloch/Brahui put 22% of Pakistan under the top-level group "Middle Eastern
  and North African" (audit 3 note 7, again in audit 5): rename the macro group (e.g. "Middle East,
  North Africa, Iran and Caucasus") or give the Iranian family its own top-level entry in
  taxonomy/macro.yaml.

## 2. Code changes requested

1. **Pakistan, AJK and Gilgit-Baltistan composition** (sources/PAK/adapter.py or a fallback for the
   rest unit, R21). 5.28M people there take Pakistan's national mix. Cited compositions:
   - AJK: AJ&K Planning & Development, Statistical Year Book 2021 Tables 15.3/15.33 (district
     population 2017 and district language estimates; auditor's weighting: Pahari-Pothwari ~2.76M,
     Gojri/Gujjar ~0.75M, Dogri ~0.13M), Year Book 2020 (Pahari-Pothwari 68%, Gojri 19%, Kashmiri 5%,
     other 8%). https://pndajk.gov.pk/uploadfiles/downloads/Statistical%20Year%20Book%202021%20.pdf
   - GB: Gilgit-Baltistan MICS 2016-17 (UNICEF), Table WS.1, household language: Shina 49.3%,
     Balti 29.7%, Burushaski 11.0% of the weighted household population (auditor astra); a
     second compilation (Pamir Times 2023) gives Balti 37.9, Shina 35.9, Burushaski 17.1, Khowar 3.2,
     Wakhi 2.5 — the two disagree, prefer the MICS report itself.
     https://www.unicef.org/pakistan/media/3131/file/MICS%202016-17%20GB%20Full%20Report.pdf
   These PDFs were not opened here; figures are the auditors'. The leaves exist:
   `sas.pahari_pothwari`, `sas.gujjar`, `sas.dogri`, `sas.kashmiri`, `sas.shina`, `tbu.balti`,
   `sas.burusho`, `sas.khowar`, `iac.pamiri` (Wakhi).
2. **District-scoped crosswalk keys for PAK** (`MT|<prov>|<district>|<lang>`): Upper/Lower Chitral
   "Others" → `sas.khowar` (Census 2023 Table 11, district rows: Upper Chitral 194,851 of 195,161,
   Lower Chitral 279,298 of 318,234; about 474k); Quetta "Others" (~186k) → `tms.hazara` once a
   citable source says they are Hazaragi/Dari (NOTES says "source does not say").
3. **Placement inside modelled countries by region counts.** Bangladesh: Rohingya are 100% in
   Cox's Bazar camps (UNHCR register; plus Bhasan Char) but the model spreads them like Bengalis;
   BBS 2022 district tables would place Santal, Oraon, Garo, Khasi, Koch, Manipuri. Sri Lanka: Vedda
   by division. Needs a region-level target (e.g. `regional_targets.csv` read by model_regions).
4. **India unit rescaling.** Tulu 4.06M on the map vs 1.85M speakers (C-16), Kutchi 2.03M vs 1.03M:
   per-unit rescaling to the 2025 grid inflates a few Karnataka/Gujarat units (statutory towns
   "Area not under any sub-district" in Dakshina Kannada/Udupi; the Rann of Kachchh polygon whose
   cells join Kachchh units). Cap the grid/census ratio or rescale at district level.
5. **India "Hindi: Others"** (16.7M): `leaf_lookup` keeps one leaf per mother-tongue key, so a
   Bihar district split into `sas.bajjika` / `sas.angika` would need district-scoped keys or shares.
6. **Post-census groups in India and Pakistan** (overlay like D-038's "European minorities"): Sri
   Lankan Tamil refugees in Tamil Nadu (MHA Annual Report 2020-21: 58,843 in 108 camps; about
   34,135 outside; ~93k, now counted as Tamil speakers) → `dsa.sri_lankan_tamil` by camp district.
   Rohingya in Karachi (press estimates 200k-500k, no official figure) — not proposed without a
   statistics-office or UNHCR source.

## 3. Diaspora mixes without a citation (deferred)

- Indians in Bhutan (India-born 48,810) and the Maldives (32,971 Indian nationals) take India's
  national language mix (Marathi, Telugu, Gujarati, Bhil ...). Auditors say they are mostly
  West Bengal/Assam/Bihar labourers (Bhutan) and Kerala/Tamil Nadu professionals (Maldives); no
  official state or language split was found, so no override is proposed (same as the pending
  Myanmar/Kenya item in known_issues.md).
