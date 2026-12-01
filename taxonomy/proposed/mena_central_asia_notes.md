# Audit 5, region mena_central_asia: proposals and open items

Resolution of every input row: docs/reports/audit_5/mena_central_asia_resolution.csv.
Country files changed: national_targets.csv + NOTES.md for AZE, ARM, GEO, CYP, AFG, UZB, IRQ, TUR, MAR, EGY, LBY,
LBN, OMN, IRN, SYR, YEM; crosswalk.csv + NOTES.md for KWT and BHR.

## 1. New leaves that the country files already use (accept before the next build)

`mena_central_asia_new_leaves.csv`: `mena.syrian_alawite` (SYR 9%), `mena.afro_iraqi` (IRQ 0.5%), `mena.muhamasheen`
(YEM 1.2%), `mena.soqotri` (YEM 0.12%). If a leaf is refused, move its share to `mena.syrian`, `mena.iraqi_arab` or
`mena.yemeni` in the country file. Note: `mena.arab_mashriq` and `mena.arab_peninsula` are L2 groups whose children
are leaves except `mena.lebanese` (an L3 node) under `mena.arab_mashriq`.

## 2. Shared-file proposals

- `mena_central_asia_renames.csv`: `mena.egyptian.unspecified` → "Egyptian"; `eas.hui` → "Hui (Dungan)" (add alt name
  Dungan); `eeu.romani` → "Romani, Dom and Lom peoples".
- `mena_central_asia_overrides.csv`: Palestine-destination overrides (JOR, EGY, SYR, LBN, YEM, TUN, IRQ → Palestinian),
  like the existing Gulf → Palestinian rows.
- **Legend / macro.yaml (AFG row, TJK row; also audit 3 E7):** the Iranian family (`iac`: Pashtun, Tajik, Baloch, Aimaq,
  Pamiri, Persian ...) sits under the top-level group "Middle Eastern and North African", so Afghanistan reads ~76% and
  Tajikistan ~87% MENA while their Uzbeks/Hazaras are "Central Asian and Siberian". Either rename the top-level group
  ("Middle East, North Africa, Iran and Caucasus") or move the eastern Iranian clusters (Pashtun, Tajik, Pamiri, Baloch,
  Aimaq) to "Central Asian and Siberian" / a "Central and South Asian" group. Owner decision.
- **Dom/Lom top-level placement (JOR row):** after the rename above, consider a cluster-level move of Dom/Lom out of
  European (they are Indo-Aryan peoples of the Middle East); owner decision.
- **Known issues entry (JOR Palestinian row):** add to docs/known_issues.md "Deliberate choices": Jordan shows ~45%
  Palestinian, i.e. Jordanian citizens of Palestinian origin estimated at about half of citizens (published range 43-70%),
  plus 634,182 Palestinian non-citizens (census 2015); the census itself records only nationality.

## 3. Code / adapter changes needed (I may not edit these)

- **KWT adapter:** move from census 2021 (Kuwaiti 34.0%, taken at the low point for expatriates) to the PACI register by
  nationality (end-2024: Kuwaiti 1,567,983 of 4,987,826 = 31.4%; mid-2025 30.4%). The crosswalk now splits the census
  aggregates by PACI nationalities, but the Kuwaiti/non-Kuwaiti split can only change in the adapter.
- **UN DESA table gaps in the Gulf:** the OWID republication of UN DESA 2024 has no Iran and no China row for ARE, QAT,
  BHR, KWT, OMN (they are inside "Other countries", 248,004 in the UAE). Iranians (UAE 400,000-800,000; Kuwait ~30,000-50,000)
  and Chinese (UAE 200,000-370,000) are therefore 0 on the map. Proposal: a cited supplement table for origins missing from
  the UN table (pipeline/migrants.py), applied before the "foreign, origin not stated" spread. The brief forbids listing
  some immigrant groups next to `unk.foreign_unspecified`, so this cannot be fixed in ARE's national_targets.csv.
- **Israel (sources/ISR, pipeline/overlay.py):**
  - The DellaPergola Jewish total is forced as an absolute count onto a grid about 1M below the CBS population, so CBS
    "others" (non-Jewish FSU immigrants, 4.8%) and foreigners are squeezed to ~1.5% (Russian 0.15%). Scale the Jewish
    target to the grid share (CBS: Jews 70.8, Arabs 21.5, others 4.8, foreigners 2.9) or let the overlay replace only
    `mena.jewish_unspecified`, not the "others" leaves.
  - Ashkenazi/Sephardi/Mizrahi are one national split in every town (Bnei Brak = Beersheba); a locality split (CBS 2008
    census by origin, or continent of birth by locality) is needed.
  - FOREIGNERS → `unk.foreign_unspecified` is resolved with the UN DESA birthplace stock of Israel, which is mostly Jewish
    immigrants (Morocco-, Iraq-, Ethiopia-born ...), hence "Moroccan Arab 16k, Iraqi Arab 9k, Oromo 6k" in Israel. Split
    FOREIGNERS by CBS Statistical Abstract 2025 table 2.41 (foreign residents by citizenship: Thailand 32.8k, China 22.6k,
    Eritrea 22.1k, Philippines 19.7k, Sri Lanka 11.3k ... per audit 5; cbs.gov.il was not reachable from here, so not done).
    PIBA (May 2026) confirms the order of magnitude: 195,452 legal and 41,760 illegal foreign workers, 17,586 asylum seekers
    (Eritrea 13,460, Sudan 1,802), 22,400 overstaying tourists.
  - Negev Bedouin (304,513-325,000; State Comptroller citing CBS) could be separated from Palestinian by Bedouin localities
    (as Druze localities are), with a new leaf; owner decision (CBS Arabs → Palestinian was an owner decision).
  - West Jerusalem shows 34% Palestinian because Jerusalem's Arab share is spread over the whole municipality; use
    statistical areas.
- **Jewish overlay in Palestine (PSE rows):** DellaPergola assigns all 491,100 core Jews in the territories to the West
  Bank, but the overlay spreads them over the Palestinian population, including ~150,000 in Gaza, Jenin and Tulkarm, and
  none in Modi'in Illit, Beitar or Ma'ale Adumim. Restrict to the West Bank and place by CBS Judea and Samaria localities
  (left out of the ISR adapter).
- **National-origin leaves in Tier 4 targets** (`sas.indian_unspecified`, `horn.ethiopian_unspecified` ... used in OMN, LBN,
  GEO, CYP, EGY, LBY, TUR, JOR) get no homeland and are spread evenly; they should get the migrant weighting (urban 1,
  rural 0.2) that model_tier4.add_migrants gives `migrant_only` groups.

## 4. Placement inside countries (homeland map / crosswalk; taxonomy/seed xwalk or regional data needed)

| Country | Problem (auditor measurement) | Suggested fix |
|---|---|---|
| AFG | Kabul 76% Pashtun (inside the 1960s Pashtun polygon); Panjshir 50% Pashai | GREG crosswalk: Kabul/Panjshir polygons to Tajik/Hazara mix, or a provincial survey split (Asia Foundation by province) |
| DZA | Chaoui 4.7% in the Aurès (= national rate); Béjaïa only 11.5% Kabyle; Sahrawi refugees at Tindouf shown as 'Moor (Bidhan)' spread over the north, and the camp population (~173,600, UNHCR) is missing from the grid | crosswalk: Bidhan polygon in DZA → `mena.sahrawi`; add the Tindouf camps to the population grid; check why Chaoui/Kabyle polygons get the national rate |
| EGY | Copts 9.5% in Minya = national rate | governorate shares of Christians (census 1996) as a regional table |
| IRN | Kermanshah city 2.5% Kurd while Shiraz 12.7%; Afghans on the Caspian, few in Mashhad/Tehran | province-level placement (Kurds: Kurdistan, Kermanshah, Ilam, W. Azerbaijan; Afghans: census 2016 province table of foreign nationals) |
| IRQ | Erbil plain 69% Arab; Yazidis spread nationwide (Sinjar 1.9%) | crosswalk: Erbil plain → Kurd; Sinjar/Shekhan → Yazidi; Nineveh Plain → Shabak/Assyrian |
| ISR | see section 3 | |
| JOR | Syrians ~13-15% in every governorate (Zaatari 9%) | census 2015 governorate table and camps |
| KGZ | Uzbeks 11% in Chuy/Bishkek, Osh city 21% (census ~44%) | regional census table (2022 by oblast) |
| LBN | every district the national confession mix | district split from electoral rolls (needs an adapter) |
| LBY | Nafusi 8.5% in the Nafusa mountains, 9-12% in Benghazi/Tripoli | check the Nafusi/Zuwara polygons |
| MAR | Central Atlas polygon over Marrakech (82%); Shilha 19.5% in the Souss | RGPH 2024 language by region (HCP platform resultats2024.rgphapps.ma) |
| PSE | Jews in Gaza (section 3) | |
| SDN | Beja/Nuba/Fur spread over all regions | check SDN polygons/crosswalk (Red Sea hills → Beja, South Kordofan → Nuba, Jebel Marra → Fur) |
| SYR | Druze 0% in As-Suwayda, 2-3.5% everywhere else; new Alawite leaf will behave the same; Kurds 0% in Afrin | crosswalk: Jabal al-Druze polygon → Druze, coastal Alawite polygon → `mena.syrian_alawite`, Afrin/Jazira → Kurd |
| TUR | uniform Kurdish layer (10-12% in Rize, Edirne); Diyarbakır 61%; Syrians follow Arab polygons (Gaziantep 2%) | province table (KONDA regional or 2023 PMM Syrians by province) as a regional adapter |
| UZB | Tajiks 0% in Samarkand/Bukhara, 3% elsewhere | regional table when the 2025/26 census publishes it |

## 5. Deferred (could not verify or no fix available)

- **ARE:** Emirati share (15.0%; ~11.5% suggested from an uncited 2025 estimate, no federal figure), British, Chinese,
  Indonesian, Nepali and Iranian sizes (press/embassy estimates only; see section 3 for the UN table gap).
- **QAT:** Nepali 8.4% vs ~11.9% (Nepal government count via ekantipur, not re-opened); needs Nepal DoFE or PSA data.
- **SAU:** Copts (142,543) and Druze (16,525) among Egyptian/Syrian/Lebanese migrants come from the origins' national
  mixes; no data on the religion of Gulf migrants. An override (SAU,EGY / SAU,SYR / SAU,LBN) would need a citation.
- **ISR:** Bukharan/Mountain/Georgian Jews (no CBS table by sub-group); foreign residents by citizenship (table 2.41).
- **DZA:** 'Amazigh, unspecified' 7.8% (total Amazigh matches estimates; no census to allocate it).
- **TUN:** Amazigh speakers (50,000-100,000, Djerba/Matmata/Tataouine): no census or survey figure found.
- **IRN:** naming the 0.85% 'Other Iranian ...' leaf (Talysh ~430k, Tat ~300k, Georgian >100k are undated, uncited).
- **TUR:** Bosniaks (1-3 million by descent) and Crimean Tatars (1-5 million by descent): no self-identification count.
- **KWT:** Iranians (no UN or PACI figure); Kuwaiti share (adapter).
- **UZB:** the 2023 counts of small groups are twice the 2026 census residual; reconcile when the full census table appears.
