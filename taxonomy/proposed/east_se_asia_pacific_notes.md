# Audit 5, East and Southeast Asia and Pacific: requests outside the region's own files

Row-by-row outcomes are in docs/reports/audit_5/east_se_asia_pacific_resolution.csv.

## 1. Before the next build

- **Accept the proposed leaves first.** sources/{PHL,IDN,LAO,TLS,FSM,COK,NIU,TKL,TON,TUV}/national_targets.csv
  use ids from east_se_asia_pacific_new_leaves.csv (31 leaves). Without them the build would fail on
  unknown ids. If a leaf is refused, its row can go to the catch-all it came from (named in the leaf's `reason`).
- **Taxonomy clean-up with those leaves:** remove "Ogan" and "Lembak" from the alt names of
  `aun.other_sumatra`; "Tagakaulo" stays an alt name of `aun.blaan` (the PHL targets count it there).
- **Rebuild order.** Origin mixes come from each country's own build (D-024), so rebuild:
  PHL before GUM, MNP, PLW, ASM, HKG, MAC, BRN, MYS, KOR, JPN, TWN, SGP, NZL, AUS (Filipino answers abroad
  lose the EPR Han 1.5%, the synthetic equal splits and 'Filipino, unspecified');
  KIR before FJI and NRU (old Kiribati relics: Pohnpeian, Nauruan);
  MNG before KOR (Evenk relic); KHM before THA (Mạ relic); LAO, MMR, IDN before their destinations.

## 2. Pipeline or adapter code (not editable by region agents)

1. **Placement inside modelled countries (Tier 4).** National targets cannot fix groups that the GREG
   homeland map does not name; they are spread over relatives' homelands nationwide (D-022). Worst cases
   from audit 5, with the regional source that would fix them:
   - Indonesia: Betawi, Bantenese, Cirebonese, Papuan peoples, Han, Javanese surplus (rows IDN 46-102).
     BPS 2010 ethnicity by province (Ananta et al. 2015 has province tables; IPUMS-I 2010 microdata) as a
     regional source, i.e. a `model_regions` adapter like the DHS ones.
   - Philippines: Hiligaynon, Waray, Cebuano, Boholano, Masbateño, Tausug, Bikol (rows PHL 214-268).
     PSA 2020 'Household population by ethnicity, region, province and HUC' (psa.gov.ph blocks scripts;
     needs a manual download).
   - Micronesia (states), Wallis and Futuna (islands), Timor-Leste (municipalities: 2015 census mother
     tongue by municipality): allow `national_targets.csv` to carry a region column (ADM1 name) so the
     Tier 4 IPF fits per region.
2. **GREG seed crosswalk (taxonomy/seed, shared):**
   - Thailand: the northern homeland polygon is labelled Isan/Lao (Chiang Mai shows 71% Isan) and should
     be Northern Thai (Yuan); the Malay polygon reaches the upper South (Phuket 38% Malay) and should be
     limited to Pattani, Yala, Narathiwat, Satun and southern Songkhla.
   - Myanmar: Rakhine dots are spread nationwide (only 7% in Rakhine State); map the Arakanese/Rakhine
     polygon to `tbu.rakhine`.
   - Cambodia: a Vietnamese polygon over Mondulkiri/Ratanakiri puts Viet there (44% of Mondulkiri);
     those polygons should be Bunong/Tampuan/Jarai/Kreung.
   - Papua New Guinea: `pma.enga` and `pma.huli` exist but nobody is assigned; map the GREG Enga and Huli
     polygons to them (Enga Province about 0.43M, 2011 census; Huli about 0.1-0.25M) and give them
     targets once mapped.
3. **China (CHN adapter):** add the 2020 census resident foreigners (845,697; appendix table 2-6 by
   nationality, 2-1 by province): Myanmar 351,248 (Yunnan border), Vietnam 79,212, South Korea 59,242,
   USA 55,226, Japan 36,838, Canada 21,309 … The post-census Ukraine-born add-on adds about 9,400
   Ukrainians in China (census: 3,551 Ukrainian nationals); China is not a recorded refugee destination,
   so skip it there.
4. **Malaysia (MYS adapter, `STATE_OTHER`):** (a) use the 2020 census district tables for Sabah and
   Sarawak instead of one statewide ratio (east-coast Sabah districts are Bajau/Suluk/Bugis, not 20%
   Kadazan-Dusun; Kuching is Bidayuh-heavy); (b) cap Peninsular Orang Asli at the DOSM 2020 count
   213,461 (map 469k) and give the rest of Peninsular 'other Bumiputera' to the Borneo groups and
   Siamese; then the Senoi (53.5%) / Proto-Malay (44.4%) / Negrito (2.1%) split can be added;
   (c) the Kedayan leaf takes 35% of Sabah 'other Bumiputera' (325k) and the Dayak-unspecified leaf
   holds Sarawak's Orang Ulu: add Suluk (`aun.tausug`), Bruneian Malay, Rungus, Orang Sungai, and split
   Orang Ulu over Kayan/Kenyah/Punan, once the district tables are in.
5. **Singapore (SGP adapter):** the ~1.8M non-residents are drawn with the resident mix; use UN DESA 2024
   stock by origin (Malaysia, China, India, Indonesia …) for them.
6. **Taiwan (TWN adapter):** (a) the Hakka Affairs Council 2021 survey report gives Hakka shares by
   township; split the Han residual per township instead of nationally (crosswalk now national);
   (b) indigenous counts lose about 15% in per-township rescaling to the grid (550k on the map vs 644,686
   registered; Orchid Island Tao); rescale by county or keep CIP counts unscaled.
7. **Japan (JPN adapter):** Ainu (Hokkaido Ainu Living Conditions Survey 2023: 11,450, by municipality,
   mostly Hidaka and Iburi) need a municipal overlay; a crosswalk share would spread them over Japan.
8. **Viet Nam:** Koreans (about 178,000, MOFA Korea 2023) are temporary residents not in the 2019 census;
   only the post-census add-on (now Ukraine, Venezuela, Hong Kong) could add them.
9. **National-origin export of the Philippine mix** (Guam, CNMI, Palau, American Samoa): Muslim
   Mindanao and highland leaves appear among Filipinos abroad; no cited regional-origin table exists.
   A rule that drops national-origin leaves below, say, 2% of the origin mix for small destinations
   would reduce this.

## 3. Legend / macro groups (taxonomy/macro.yaml, shared)

- `aun.pacific_islander_unspecified` is under Southeast Asian; move it under Pacific Islander.
- Tibeto-Burman Himalayan/Tibetic peoples (Tibetan, Yi, Tujia, Bai, Qiang, Naxi; Ladakhi, Sherpa,
  Bhutia, Ngalop) sit under Southeast Asian; consider East Asian or a renamed macro group.
- Non-Austronesian peoples of Timor and North Maluku/Alor (Makasae, Bunak, Fataluku, Makalero, Ternate,
  Tidore, Tobelo, Galela, Alor) sit under Pacific Islander while their neighbours are Southeast Asian;
  consider listing them under Southeast Asian (colour can stay with the Papuan family).

## 4. Leaves that could not be proposed

- Thailand, Mahidol 1996 Korat Plateau survey: Nyaw (about 406,000), Kaloeng (68,000), Yoy (52,000) are
  distinct Tai peoples above 50,000, but their natural parent `msea.tai` has a non-leaf child
  (`msea.dai`), so the brief does not allow a leaf there. Options: move `msea.dai.*` up or create an
  L3 'Other Tai' group. They also need a placement (Sakon Nakhon, Nakhon Phanom, Udon Thani) before use.
  Khorat Thai and Thai Loei were rejected as dialect groups of Central Thai and Lao; Phuan and Nyeu are
  under 50,000 at the cited (northeast only) figure.
- Malaysia: Senoi and Proto-Malay (see 2.4).

## 5. Deferred (no citable source found, or owner decision)

- **South Korea (12 rows):** national targets from the Ministry of Justice nationality table (Sept 2024:
  China 987,280, Vietnam 318,160, Thailand 189,361, USA 182,192, Uzbekistan 93,979, Nepal 73,148, Russia
  71,689, Philippines 66,932, Cambodia 65,002, Indonesia 64,939, Mongolia 56,383, Myanmar 52,070, Japan
  49,901, Kazakhstan 45,742, Sri Lanka 35,216, Bangladesh 30,232, Pakistan 18,246, India 17,856, Laos
  10,520) would raise the labour-migrant origins 1.6-2.9x, but the table includes short stays and
  ethnic Koreans of Chinese, US and CIS nationality (F-4/H-2 visas) cannot be separated with cited
  figures except Korean-Chinese (existing override). Suggested: Statistics Korea register census
  foreign residents by nationality (Nov 2025) for long-term residents; Korean-Chinese override as now;
  US/CIS ethnic-Korean shares from the F-4 visa counts in the MoJ monthly statistics.
- Vietnamese migrants in Japan, Korea and Taiwan take Viet Nam's full minority mix (Hmong, Tày, Tai Dam
  about 25-62k per country). An override with Viet (Kinh) about 0.97 is plausible but no source gives
  the ethnicity of labour migrants; Chinese nationals in Japan likewise (Korean-Chinese share unknown).
- Malaysia: (MYS, IDN) override (Sasak, East Javanese, Madurese, Bugis rather than Sundanese/Betawi)
  and (MYS, PHL) override (Tausug, Sama) need a cited origin table (BP2MI by province of origin).
- Chinese sub-groups (China, Thailand, Malaysia): no census split in China or Thailand; Malaysia's
  census dialect groups by state were cited from memory and could not be checked.
- Batak sub-groups in Indonesia: need IPUMS-I 2010 microdata.
- Okinawans/Ryukyuans: owner decision, like the regional peoples of Spain, Italy and France.
- Papua New Guinea 'unspecified' (96%): no ethnicity census; judged acceptable in audit 3.
