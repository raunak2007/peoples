# Multiracial (mixed-race) groups: official data outside the US

Research for the new `mix.multiracial` leaves (2 Dec 2026). The US is out of scope (the lead is using P.L. 94-171), and so are
Latin American mestizo/pardo identities. Machine-readable splits are in `taxonomy/proposed/multiracial_shares.csv`.
All counts below come from census or statistics-office tables unless a row says otherwise. Every split that is
modelled rather than tabulated is marked as modelled and given a confidence.

## 0. Summary of recommendations

| Country | What is published | Geography | Recommendation | Confidence |
|---|---|---|---|---|
| England & Wales 2021 | 4 Mixed tick boxes and 287 detailed codes, including write-ins such as "Chinese and White" and "White and South Asian" (TS022) | Write-ins down to MSOA, tick boxes down to OA | Map the write-ins directly. Split "White and Asian" (488,225) with a couples-propensity model at LA level: **South Asian 37.5 %, East Asian 29.9 %, Southeast Asian 24.9 %, West/Central Asian 7.7 %** nationally. Local shares range from 88 % South Asian (Blackburn) to 52 % East Asian (Cambridge) | write-ins high; split low–medium |
| Scotland 2022 | One category, "Mixed or multiple" (60,839) | OA | Low-confidence modelled split (CSV), or keep `mix.mixed_gbr` | low |
| Northern Ireland 2021 | Full detail (MS-B02), Northern Ireland total only; Data Zones have only "Mixed" (14,381) | NI (detail); DZ (total) | Apply the NI-wide MS-B02 shares in every DZ | medium |
| New Zealand 2023 | Single/combination ethnicity (CEN23_ECI_008: European/Māori 409,401, European/Pacific 58,215, European/Asian 44,142 …) | SA2 (API key needed), national figures public | **European–Māori stays Māori**. European–Pacific → `mix.white_pacific`. European–Asian → the White–Asian leaves. Three or more groups → `mix.three_or_more` | high (counts); low (Asian split) |
| Canada 2021 | Population group with 75 two-group combinations plus 3+ groups (98-10-0324-01): White and Black 155,240, White and Chinese 89,750, White and South Asian 74,400 … | Canada, provinces, CMAs/CAs | Province-level split of "Multiple population groups" (1.16 M, 3.2 %) into leaves (CSV) | high |
| Australia 2021 | Ancestry 1st × 2nd response exists only in TableBuilder; no public table (only Australian/NZ/Māori pairs) | — | No change now. Ancestry is not race; optional TableBuilder extract (free registration) | — |
| Singapore 2020 | Eurasian 18,060 (census). Double-barrelled race is not published in the census; ICA reports 2,326 DB-race births in 2023 | National | Keep `mix.eurasian`; no multiracial split possible | — |
| Ireland 2022 | "Other including mixed background" 64,992 (mixed and other together) | Small Area | No split published; keep the current treatment | — |
| Hong Kong 2021 | Mixed 66,732 (with a Chinese parent 54,541; other 12,191) | National | Keep `mix.unspecified`; the other parent is not tabulated | — |
| Jersey 2021 | Black and White 0.4 %, White and Asian 0.5 %, other mixed 0.4 % | Island | Small rows in the CSV | low |
| Fiji, Cook Is., Tonga, Niue, Tokelau, Kiribati, NC, PF, Mauritius, S. Africa | Existing community leaves (Part-European, Part-Cook Islands Māori, Demi, Métis/Plusieurs communautés, Coloured, Creole) | — | Keep as they are. They are named identities, not generic multiracial | — |

**Proposed extra leaf: `mix.white_mena`** (White and Middle Eastern / North African / West Asian), with parent `mix.multiracial`. The
evidence is large and consistent. England & Wales has 34,301 explicit write-ins (White and Arab 16,359; White and North African or Middle
Eastern 12,904 + 2,035; European and N. African/ME 3,003), and about 7.7 % of "White and Asian" is West Asian by
the model (≈ 37,600). Canada has White and Arab 101,645 and White and West Asian 25,160 (126,805; 26.5 % of all multi-group people in
Quebec). Northern Ireland has 400. If the leaf is not adopted, use `mix.white_asian_gbr` for the UK modelled share, `mix.mixed_gbr` for
the UK write-ins and `mix.unspecified` for Canada.

**Not adopted, but possible:** `mix.maori_european` (see §2; I recommend against it). Inter-Asian combinations such as Chinese+Japanese or
South Asian+Filipino (Canada 68,205) have no leaf. I map them to `mix.unspecified`. A `mix.multi_asian` leaf is possible if wanted.

---

## 1. United Kingdom

### 1.1 England & Wales 2021: what exists

- **TS022 Ethnic group (detailed)**, 287 categories down to MSOA (Nomis bulk file, already in `data/raw/gbr/ts022/`). Mixed
  tick boxes (E&W): White and Black Caribbean 513,042; White and Black African 249,596; White and Asian
  (unspecified) 488,225. Write-ins under "Other Mixed" and other headings that name both groups:

  | Write-in (E&W) | Count | Proposed leaf |
  |---|---:|---|
  | Chinese and White | 7,642 | `mix.white_east_asian` |
  | White and East Asian | 3,111 | `mix.white_east_asian` |
  | White and South Asian | 3,886 | `mix.white_south_asian` |
  | South Asian and European | 2,965 | `mix.white_south_asian` |
  | Asian (unspecified) and European | 2,805 | same model split as White and Asian |
  | Anglo Indian (Mixed 2,473 + Asian 2,065) | 4,538 | `mix.anglo_indian` (existing) |
  | Black and White (unspecified) | 18,164 | `mix.white_black` |
  | Black and European (Mixed 2,185 + Black Caribbean heading 3,173) | 5,358 | `mix.white_black` |
  | European and Black African | 3,450 | `mix.white_black_african_gbr` |
  | European and Black Caribbean | 2,266 | `mix.white_black_caribbean_gbr` |
  | Black and Asian (Mixed 14,355 + Asian 1,979 + Other 1,929) | 18,263 | `mix.black_asian` |
  | White and Arab | 16,359 | `mix.white_mena` (proposed) |
  | White and N. African or Middle Eastern (Mixed 12,904 + White 2,035) | 14,939 | `mix.white_mena` |
  | European and N. African or Middle Eastern | 3,003 | `mix.white_mena` |
  | Chinese and other Asian | 1,907 | `mix.mixed_gbr` (inter-Asian) |
  | African/Arab | 1,924 | `mix.mixed_gbr` |
  | Mixed Black, Mixed South Asian, Mixed White, Mixed Irish | 4,995 / 1,999 / 6,389 / 4,432 | `mix.mixed_gbr` (same-race mixes) |
  | Other Mixed (no detail) | 107,957 | `mix.mixed_gbr` |

  These rows currently go to `mix.mixed_gbr` in `sources/GBR/crosswalk.csv` (lines 164–217). Changing them only touches the crosswalk.
- **Religion × ethnic group (20 categories)**. RM031 on Nomis has only 8 ethnic categories, so Mixed is undivided and it does not help.
  The ONS custom dataset API has `ethnic_group_tb_20b × religion_tb` for every geography down to LTLA (66,000 cells,
  fetched for this note; MSOA is probably blocked by disclosure rules). White and Asian, E&W: no religion 46.8 %, Christian
  27.4 %, Muslim 11.5 %, Not answered 8.8 %, Hindu 1.6 %, Buddhist 1.4 %, Sikh 1.1 %, other 1.0 %, Jewish 0.2 %.
- **Country of birth × ethnic group**: `ethnic_group_tb_20b × country_of_birth_190a`. 84.2 % of White and Asian people were born in the UK.
  Those born in Asia: Southeast Asia 16,774 (Thailand 4,852, Philippines 3,499, Singapore 2,387, Malaysia 2,359, Indonesia 1,133);
  Southern Asia 10,233 (India 6,875, Pakistan 1,555, Sri Lanka 901); Eastern Asia 9,299 (Hong Kong 3,909, Japan 2,554, China 1,641);
  Middle East 5,949 (Iran 1,680, UAE 992, Iraq 885). A further 2,278 were born in Turkey.
- **Couples by ethnic group, 2021**: ONS ad hoc CT21_0297 (opposite-sex couples, male × female ethnic group, 20 × 20, E&W,
  published 25 June 2024). This was the key new input. White partners (WB, Irish, Gypsy/Traveller, Roma, Other White) × Asian partners:

  | Asian partner | White man + Asian woman | Asian man + White woman | Total couples | Asian population | Couples per Asian person |
  |---|---:|---:|---:|---:|---:|
  | Indian | 34,571 | 34,695 | 69,266 | 1,864,318 | 0.0372 |
  | Pakistani | 6,003 | 14,329 | 20,332 | 1,587,822 | 0.0128 |
  | Bangladeshi | 2,639 | 3,752 | 6,391 | 644,882 | 0.0099 |
  | Chinese | 37,115 | 8,785 | 45,900 | 445,619 | 0.1030 |
  | Other Asian | 75,928 | 19,079 | 95,007 | 972,785 | 0.0977 |

  (The companion table CT21_0265, which also has partner country of birth, has Asia only as Bangladesh / India / Pakistan / "rest of
  Middle East and Asia", so it cannot split Other Asian.)
- No published ONS estimate splits White and Asian into East and South Asian. The 2011 ONS article on inter-ethnic relationships
  has only 2011 couples (Indian + White British 40k, Chinese + WB 29k, Other Asian + WB 63k), which agree with the 2021 couples table.

### 1.2 Method for White and Asian (recommended)

1. For each Asian group g, the national propensity is p_g = 2021 White–g couples / g population (table above).
2. In each area, weight w_g = p_g × N_g, where N_g is the Indian, Pakistani, Bangladeshi, Chinese and Other Asian
   population from TS021 (already cached at OA/MSOA/LTLA). White share cancels within an area. Normalise the weights.
3. Split Other Asian partners nationally as South Asian 6.1 %, East Asian 15.1 %, Southeast Asian 60.2 % and West/Central
   Asian 18.6 %. These are the shares of White and Asian people born in Asian countries outside China/HK/India/Pakistan/Bangladesh,
   excluding Gulf states (expatriate births) and Singapore (mainly Chinese-heritage). Source: ONS custom dataset, ethnic × country of birth.
4. Shares: South Asian = (Indian + Pakistani + Bangladeshi + 0.061·OA) / Σ; East = (Chinese + 0.151·OA) / Σ;
   Southeast = 0.602·OA / Σ; MENA = 0.186·OA / Σ.
5. Compute at **LTLA**, not MSOA, because MSOAs with no Asian residents give zero weights. Apply the LTLA shares to the White and Asian count of
   every OA/MSOA in that LA.

**Validation.** Across 331 LTLAs, the modelled South Asian share correlates with the observed Muslim+Hindu+Sikh share of White and Asian
people (2021, ethnic × religion) at r = 0.79 (weighted by W&A count). The implied rate is that 44 % of South-Asian-heritage W&A report
Muslim, Hindu or Sikh, against about 0 % of the rest. A free nonnegative regression of W&A counts on local Asian group sizes gave South Asian
≈ 22 %, Chinese 41 % and Other Asian 36 % (R² 0.88). That points the same way but is less stable. The specific write-ins (East 10,753 against
South 6,851, 61:39) lean more East Asian. That is expected: many East-Asian–White people find the UK "Asian" box (understood as
South Asian) a poor fit and write in instead. A plausible range for the South Asian share is 30–45 %.

**Results (White and Asian, LTLA model aggregated):**

| Area | W&A | South Asian | East Asian | Southeast Asian | West/Central Asian (→ `mix.white_mena`) |
|---|---:|---:|---:|---:|---:|
| England & Wales | 488,241 | 37.5 % (≈183k) | 29.9 % (≈146k) | 24.9 % (≈122k) | 7.7 % (≈38k) |
| England | 474,208 | 37.9 % | 29.7 % | 24.8 % | 7.6 % |
| Wales | 14,033 | 26.1 % | 38.8 % | 26.8 % | 8.3 % |
| Blackburn with Darwen | 1,329 | 88 | 4 | 6 | 2 |
| Leicester | 3,659 | 79 | 7 | 11 | 3 |
| Bradford | 6,458 | 74 | 8 | 14 | 4 |
| Birmingham | 13,132 | 57 | 18 | 20 | 6 |
| Tower Hamlets | 4,375 | 48 | 36 | 12 | 4 |
| Manchester | 6,149 | 39 | 37 | 18 | 6 |
| Barnet | 6,030 | 30 | 29 | 32 | 10 |
| Bristol | 5,554 | 31 | 41 | 22 | 7 |
| Westminster | 3,715 | 23 | 41 | 28 | 9 |
| Cambridge | 2,988 | 21 | 52 | 21 | 6 |

Caveats. The couples stock in 2021 includes older and childless couples. Fertility and the way children identify vary by group:
some children of White–Pakistani couples may identify as Pakistani, and some children of White–Chinese couples as "Other Mixed". The
modelled count of W&A from the couples (438.6k) is close to the observed 488k. Confidence: **low–medium** for the split, **high**
for the write-ins.

### 1.3 Scotland 2022

The only output category is "Mixed or multiple ethnic group" (UV201; 60,839 summed over output areas; NRS reports 1.1 %, up 41,100
since 2011). NRS's classification has detailed mixed codes (White and Asian, Chinese and White, Black and White …), but they are
available only as commissioned output (scotlandscensus.gov.uk/metadata/ethnic-group). Apply the E&W propensities to Scotland's parent groups
(Pakistani 72,860, Indian 52,878, Bangladeshi 6,904, Chinese 47,276, Other Asian 32,258, African 58,632, Caribbean 2,220). This
predicts 49.9k against 60.8k observed and gives: White–South Asian 11.9 %, White–East Asian 26.6 %, White–SE Asian 8.1 %,
White–MENA 2.5 %, White & Black Caribbean 4.1 %, White & Black African 19.7 %, other/unspecified 27.1 % (low). If the
owner wants only tabulated splits, keep `mix.mixed_gbr` for Scotland. A commissioned NRS table would settle it.

### 1.4 Northern Ireland 2021

DZ-level data (`dz21_ethnic.csv`, ETHNIC_GROUP_INTERMEDIATE) has only "Mixed" (14,370). NISRA **MS-B02 "Ethnic group – full
detail"** (NI total) lists the mixed write-ins: Black and White (unspecified) 1,017; White and South Asian 807; Chinese and White 803;
White and Asian (unspecified) 780; White and Black African 715; White and East Asian 456; Mixed Irish 389; White and Black Caribbean
352; European and Black African 267; White and Arab 243; White African 240; White Caribbean 174; Black and European 150; White and
N. African/ME 146; Asian (unspecified) and European 125; Black and Asian 124; South Asian and European 88; Anglo Indian 47 …; Other
mixed 7,143. Aggregated (W&A unspecified split by the specified East:South ratio 1,307:895): White–East Asian 12.8 %, White–South
Asian 8.8 %, White–Black 8.1 %, White & Black African 6.8 %, White–MENA 2.8 %, White & Black Caribbean 2.6 %, Black–Asian 0.9 %,
Anglo-Indian 0.3 %, unspecified 56.8 %. Apply these to every DZ (medium).

---

## 2. New Zealand 2023

**Data.** Stats NZ dataflow **CEN23_ECI_008**, "Ethnicity (detailed single / combination), age, and gender … (RC, TALB, SA2, Health),
2013, 2018 and 2023". It exists at **SA2**. The structure is public, but data calls to api.data.stats.govt.nz return 401 without a free
subscription key (portal.apis.stats.govt.nz). National 2023 single/combination counts (Stats NZ, as tabulated in Wikipedia "List of
ethnic origins of New Zealanders", which cites CEN23_ECI_008):

| Category | People | % |
|---|---:|---:|
| European only | 2,790,354 | 55.9 |
| Asian only | 782,646 | 15.7 |
| **European/Māori** | **409,401** | **8.2** |
| Māori only | 366,015 | 7.3 |
| Pacific only | 277,002 | 5.5 |
| MELAA only | 72,588 | 1.5 |
| **European/Pacific** | **58,215** | **1.2** |
| Other (incl. "New Zealander") only | 44,763 | 0.9 |
| Māori/Pacific | 44,796 | 0.9 |
| **European/Asian** | **44,142** | **0.9** |
| European/Māori/Pacific | 43,908 | 0.9 |
| Two groups n.e.i. | 37,446 | 0.7 |
| Three groups n.e.i. | 19,401 | 0.4 |
| Four or more groups | 3,234 | 0.1 |
| Total | 4,993,911 | |

Stats NZ ethnic group summaries (tools.summaries.stats.govt.nz) give the number of ethnic groups per group. Of 887,490 Māori, 41.2 %
identify with one group, 49.2 % with two and 9.6 % with three or more. Detailed (level-4) groups are counted, so "NZ European + English"
counts as two.

**European–Māori: recommendation = keep as Māori (`aun.maori`).** Reasons:
1. Māori identity rests on whakapapa (descent) and is self-identified regardless of other ancestry. 59 % of Māori report
   more than one ethnicity. Splitting them off would leave only 366k "Māori" against 887k people who identify as Māori, and the map would
   understate the Indigenous people by more than half.
2. Stats NZ's own prioritised ethnicity (Māori > Pacific > Asian > MELAA > Other > European), used across NZ health and
   official statistics, assigns every European–Māori person to Māori. Te Mana Raraunga's Māori data sovereignty principles also
   favour Māori-defined counting.
3. "Pākehā–Māori" is not a recognised identity group, unlike Métis in Canada (already `mix.metis`) or the Pacific "Part-…"
   census categories.
4. The current adapter splits each multi-response person across groups, so Māori show at 15.1 % of persons. Māori-first gives 17.8 %
   (887,493). That matches the Stats NZ total-response count, the figure New Zealanders know.

If the owner prefers symmetry with the US White+AIAN treatment, the alternative is a new leaf `mix.maori_european` (409,401 + European/Māori/
Pacific 43,908). I don't recommend it.

**Other combinations:** European/Pacific → `mix.white_pacific` (58,215). European/Asian (44,142) → White–East / South / SE Asian
45.7 / 32.4 / 21.9 %. This is a low-confidence proxy: people with 2+ groups among Chinese 36,699, Japanese 7,122, Korean 2,808, Indian 28,437,
Sri Lankan 1,992, other Asian L3 2,622 and Southeast Asian 22,350. Indian is probably inflated by Indian + Fijian-Indian answers. Replace
it with the detailed combinations in CEN23_ECI_008. Māori/Pacific and European/Māori/Pacific → `aun.maori` (Māori-first). Two groups
n.e.i. (Māori/Asian, Pacific/Asian, European/MELAA …) → `mix.unspecified` until the detail is fetched. Pacific/Asian would become
`mix.asian_pacific`. Three groups n.e.i. and four or more → `mix.three_or_more`.

**Geography.** With a Stats NZ key, fetch CEN23_ECI_008 by SA2 (same pattern as the CEN23_ECI_016 call in `sources/NZL/NOTES.md`) and map
the combinations directly. Without a key there is a reasonable SA2 approximation:
- Māori persons are exactly the SA2's Māori total-response count.
- Each Māori person adds about 0.64 other level-1 responses nationally: (409,401 + 44,796 + 2·43,908 + part of n.e.i.) / 887,493.
- Subtract those responses from the European/Pacific/Asian/MELAA/Other totals. The remainder minus non-Māori persons is the
  number of non-Māori multi-group persons.
- Split that remainder by the national non-Māori combination shares: European/Pacific 58,215, European/Asian 44,142, n.e.i. ….

---

## 3. Canada 2021

**Data.** Statistics Canada **98-10-0324-01**, "Visible minority and population group by generation status": population group
(87 categories), including **all 75 two-group combinations**, "White and multiple population groups" and "Multiple
population groups, n.i.e.". Geography: Canada, provinces/territories, and CMAs/CAs with parts (174 geographies). 25 % sample. It
was downloaded through the WDS API (`getFullTableDownloadCSV/98100324`; www150 worked on 2 Dec 2026). DA-level Census Profile
tables have only the 15 visible-minority categories. In those, a White+X person is counted as visible minority X (White and Chinese →
"Chinese"; White and Arab / White and Latin American → "Not a visible minority"). Two non-White groups are counted as "Multiple
visible minorities" (172,885 nationally). Indigenous people (1,772,025) are outside the population-group variable, so White +
Indigenous cannot be tabulated (Métis already has a leaf).

National counts (people, 2021): Multiple population groups 1,162,055 (3.2 %). White and Black 155,240; White and Latin American
146,580; White and Arab 101,645; White and Chinese 89,750; White and South Asian 74,400; White and other n.i.e. 66,225; White and
Filipino 56,560; Chinese and Southeast Asian 53,850; White and Japanese 36,950; White and Southeast Asian 30,855; White and West Asian
25,160; Arab and other n.i.e. 22,915; Chinese and Filipino 18,680; White and Korean 11,905; Black and Arab 12,130; Black and Latin American 11,620;
South Asian and Black 11,115; three or more groups 91,730 (White and multiple 75,780).

Leaf mapping (all combinations are listed in the CSV notes):
- `mix.white_east_asian` 138,605 (White + Chinese/Korean/Japanese); `mix.white_south_asian` 74,400;
  `mix.white_southeast_asian` 87,415 (White + Filipino/SE Asian); `mix.white_black` 155,240.
- `mix.white_mena` 126,805 (White + Arab/West Asian; proposed).
- `mix.black_asian` 24,820 (Black + South Asian/Chinese/Filipino/SE Asian/Korean/Japanese).
- `mix.three_or_more` 91,730.
- `mix.latino_unspecified` for White + Latin American and all other Latin American combinations (out of scope; existing leaf).
- Chinese + Southeast Asian → `eas.han.unspecified`: mostly ethnic Chinese from Vietnam, Cambodia or Malaysia, not a racial mix.
- Remaining inter-Asian, Arab/West Asian–non-White and n.i.e. combinations → `mix.unspecified`.

National leaf shares of the multi-group population: White–Black 13.4 %, White–East Asian 11.9 %, White–MENA 10.9 %, White–SE
Asian 7.5 %, White–South Asian 6.4 %, three or more 7.9 %, Black–Asian 2.1 %, Latin 15.7 %, Chinese+SE Asian 4.6 %,
unspecified 19.5 %. Provincial patterns: Nova Scotia White–Black 40 % (historic African Nova Scotians); Quebec White–MENA 27 %; BC
White–East Asian 23 %; Manitoba White–SE Asian (Filipino) 14 %.

**Implementation note.** `sources/CAN` uses ethnic-origin (ancestry) responses at DA, split per person. A White–Chinese person who
reported "Chinese, English, Scottish" is now about one-third Chinese and two-thirds British. A province-level `convert` would then take each
mixed count roughly half from the non-White origin leaves and half from the White/European leaves (e.g. BC White–East Asian 45,850:
about 22.9k from `eas.*` and 22.9k from European leaves). CMA rows exist (Toronto multi 5.37 %, Vancouver 5.44 %, Montréal 4.10 %) if a
point/radius convert is preferred for the cities.

---

## 4. Australia 2021

The ABS creates ANC1P (first ancestry response) and ANC2P (second response). The ABS says they "can be cross tabulated to examine ancestry
combinations", but the only published cross-tab is Table 4 of *Cultural diversity: Census, 2021*. It covers Australian / New
Zealander / Māori / all other: Australian + New Zealander 69,347; Australian + Māori 24,325; NZer + Māori 6,234. 5,538,503 people stated
two ancestries, neither of them Australian/NZ/Māori. **No public table gives English + Chinese etc. at state or national level.** It can be
built in Census TableBuilder (free registration): ANC1P × ANC2P by STE or SA4.

Ancestry is not race. "Australian" is a cultural/national answer that many Chinese- or Indian-Australians pair with their
origin, and most pairs are European–European. Recommendation: **no multiracial leaves for Australia now**. If wanted, take a TableBuilder
ANC1P × ANC2P by state. Count as mixed only pairs with one European/Anglo-Celtic ancestry (excluding "Australian") and one
Asian/African/Pacific/Aboriginal ancestry, and map them to the leaves as above (low).

---

## 5. Other countries

- **Singapore.** The census uses CMIO race and records the *first* component of a double-barrelled race. Census 2020: Eurasian
  18,060 residents (Others detailed table; already `mix.eurasian`). Double-barrelled race has been available since 1 Jan 2011. ICA's
  *Report on Registration of Births and Deaths 2023* (p. 11) gives 8,190 babies of mixed parentage in 2023 (parents of different
  races, inter- or intra-CMIO), of whom 2,326 (28.4 %) were registered with double-barrelled race, up from 1,067 of 8,273 (12.9 %) in 2014.
  This is a flow of births with no geography and no stock. **No change** (keep `mix.eurasian`).
- **Ireland 2022.** The question has "Other including mixed background", 64,992 (CSO F5066; Irish citizens 33,519, Brazil 7,597, other
  Americas 5,222 …). Mixed is not separated, and no write-in breakdown is published. **Keep** the current `mix.unspecified`
  treatment (Brazilians already mapped by IBGE shares).
- **Hong Kong 2021** (repo: `sources/HKG/national_targets.csv`). Mixed 66,732 (with a Chinese parent 54,541; other mixed 12,191; C&SD
  *Thematic Report: Ethnic Minorities*, Table 3.1). The other parent is not tabulated. Many "Mixed with Chinese parent" are
  Chinese–White (Eurasian) or Chinese–Filipino/South Asian, but there are no numbers. Keep `mix.unspecified`.
- **Jersey 2021.** Black and White 0.4 %, White and Asian 0.5 %, other mixed 0.4 % (R.45/2023 table 3.4). CSV rows: White and Asian split
  with the England model (low). **Isle of Man 2021:** Mixed 1.0 %, no detail.
- **South Africa** (Coloured), **Namibia**, **Mauritius**: skip. Mauritius has had no ethnic census since 1972, and Creole is an existing leaf.
- **Pacific:** Fiji Part-European (`mix.part_european_fji`), Cook Islands Part-CI Māori, Niue, Tonga, Tokelau, Kiribati "part-" leaves,
  New Caledonia "Plusieurs communautés" 30,758 (ISEE 2019, `mix.mixed_ncl`), French Polynesia Demis. These are existing census-named
  identities. Keep them, perhaps reparented under `mix.multiracial` if the tree is reorganised.
- **Caribbean** (`mix.mixed_tto`, `mix.mixed_guy`, `mix.dougla`, Bermuda mixed 9.1 %): out of scope for this change.

---

## 6. Sources

- ONS, Census 2021 TS022 Ethnic group (detailed), Nomis bulk: https://www.nomisweb.co.uk/output/census/2021/census2021-ts022.zip (cached in `data/raw/gbr/ts022/`)
- ONS custom dataset API, ethnic group (20) × religion (10) by nat/rgn/ltla: https://api.beta.ons.gov.uk/v1/population-types/UR/census-observations?area-type=ltla&dimensions=ethnic_group_tb_20b,religion_tb
- ONS custom dataset API, ethnic group (20) × country of birth (190): https://api.beta.ons.gov.uk/v1/population-types/UR/census-observations?area-type=nat&dimensions=ethnic_group_tb_20b,country_of_birth_190a
- ONS ad hoc CT21_0297 (couples by ethnic group, 2021): https://www.ons.gov.uk/peoplepopulationandcommunity/populationandmigration/populationestimates/adhocs/2157ct210297census2021
- ONS ad hoc CT21_0265 (couples by country of birth and ethnic group): https://www.ons.gov.uk/peoplepopulationandcommunity/populationandmigration/populationestimates/adhocs/2049ct210265census2021
- ONS (2014), What does the 2011 Census tell us about inter-ethnic relationships?: https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/marriagecohabitationandcivilpartnerships/articles/whatdoesthe2011censustellusaboutinterethnicrelationships/2014-07-03
- ONS FOI: inter-ethnic relationships in the UK (no further 2021 analysis planned): https://cy.ons.gov.uk/aboutus/transparencyandgovernance/freedomofinformationfoi/interethnicrelationshipsintheuk
- Nomis RM031 Ethnic group by religion (8 ethnic categories only): NM_2131_1
- NRS, Scotland's Census 2022 UV201 (output areas): https://www.scotlandscensus.gov.uk/documents/2022-output-area-data ; classification: https://www.scotlandscensus.gov.uk/metadata/ethnic-group
- NISRA, Census 2021 MS-B02 Ethnic group – full detail: https://www.nisra.gov.uk/system/files/statistics/census-2021-ms-b02.xlsx (and MS-B04 multiple ethnic groups in households)
- Stats NZ, CEN23_ECI_008 (detailed single/combination): https://explore.data.stats.govt.nz/vis?df[ds]=ds-nsiws-disseminate&df[id]=CEN23_ECI_008&df[ag]=STATSNZ&df[vs]=1.0 ; national counts as tabulated in https://en.wikipedia.org/wiki/List_of_ethnic_origins_of_New_Zealanders ; ethnic group summaries https://tools.summaries.stats.govt.nz/ethnic-group/maori (and /chinese, /indian, /southeast-asian, /japanese, /korean, /sri-lankan, /other-asian-level-3)
- Statistics Canada, table 98-10-0324-01: https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810032401 (full CSV https://www150.statcan.gc.ca/n1/tbl/csv/98100324-eng.zip)
- ABS, Understanding and using Ancestry data (Table 4): https://abs.gov.au/statistics/detailed-methodology-information/information-papers/understanding-and-using-ancestry-data ; ANC1P/ANC2P dictionary entries
- ICA Singapore, Report on Registration of Births and Deaths 2023: https://www.ica.gov.sg/docs/default-source/ica/stats/annual-bd-statistics/stats_2023_annual_rbd_report.pdf
- Singapore Department of Statistics, Census of Population 2020, Others detailed (cached `data/raw/sgp/cop2020_others_detailed.csv`)
- CSO Ireland, Census 2022 F5066: https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/F5066/CSV/1.0/en
- C&SD Hong Kong, 2021 Population Census Thematic Report: Ethnic Minorities: https://www.census2021.gov.hk/doc/pub/21c-ethnic-minorities.pdf
- Statistics Jersey, 2021 Census report R.45/2023: https://statesassembly.je/publications/assembly-reports/2023/r-45-2023

## 7. Not sourced / open

- Scotland mixed detail: needs a commissioned NRS table. The CSV split is modelled.
- NZ detailed combinations by SA2 and the European/Asian split: need a free Stats NZ API key. Header `Ocp-Apim-Subscription-Key` for
  api.data.stats.govt.nz.
- Australia ancestry pairs: TableBuilder only.
- E&W White and Asian split: there is no direct table of parents' ethnicity. A commissioned ONS table (ethnic group of dependent children by
  ethnic group of parents in the family) would replace the model.
