# Spain: people born abroad who are of Spanish descent ("returnees")

Date: 3 December 2026. Follows `impl_b.md` (Spain is now counted by **country of birth**, INE Censo 2026).
**Written:** `taxonomy/proposed/esp_returnee_overrides.csv`, 331 rows, 14 (ESP, origin) pairs, each summing to 1.
No code, overlay or `diaspora_overrides.csv` was edited, and no build was run.

## 1. Problem and answer in one table

Everyone born abroad takes the birth country's mix (`pipeline/origin.py`). Many people born in Venezuela, Cuba,
Argentina, France, Switzerland, Germany ... are children or grandchildren of Spanish emigrants. Since the switch to
birth country, `seu.spanish` fell 1.1% (-308,000), `seu.galician` -5.5% and `seu.canarian` -3.7% (`impl_b.md`).

**Spanish-descended share** = born-in-X residents who arrived already Spanish, x a haircut (section 2):

| Origin | Born in X (2026) | Spanish nationals | Acquired in Spain 2013-25 | Est. before 2013 | Arrived Spanish | Raw | **Share used** | People |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Venezuela | 777,757 | 305,138 | 138,448 | 18,000 | 148,690 | 0.191 | **0.160** | 124,400 |
| Argentina | 471,593 | 208,105 | 69,332 | 49,000 | 89,773 | 0.190 | **0.160** | 75,500 |
| Cuba | 282,881 | 186,274 | 74,765 | 36,000 | 75,509 | 0.267 | **0.210** | 59,400 |
| Uruguay | 92,787 | 52,015 | 20,441 | 17,000 | 14,574 | 0.157 | **0.130** | 12,100 |
| Mexico | 95,078 | 50,998 | 19,948 | 9,500 | 21,550 | 0.227 | **0.190** | 18,100 |
| Chile | 85,581 | 42,991 | 19,498 | 17,000 | 6,493 | 0.076 | **0.060** | 5,100 |
| Brazil | 203,030 | 77,222 | 48,119 | 24,000 | 5,103 | 0.025 | **0.020** | 4,100 |
| United States | 83,729 | 24,881 | 3,158 | 2,000 | 19,723 | 0.236 | **0.200** | 16,700 |
| France | 224,719 | 117,236 | 3,279 | 1,500 | 112,457 | 0.500 | **0.425** | 95,500 |
| Switzerland | 60,843 | 45,877 | 412 | 300 | 45,165 | 0.742 | **0.630** | 38,300 |
| Germany | 184,559 | 71,090 | 1,144 | 800 | 69,146 | 0.375 | **0.315** | 58,100 |
| Belgium | 59,264 | 16,972 | 464 | 400 | 16,108 | 0.272 | **0.230** | 13,600 |
| United Kingdom | 282,890 | 34,333 | 2,936 | 600 | 30,797 | 0.109 | **0.090** | 25,500 |
| Netherlands | 68,024 | 8,663 | 340 | 200 | 8,123 | 0.119 | **0.100** | 6,800 |
| Dominican Rep. | 210,495 | 150,505 | 104,046 | ~73,000 | <= 0 | 0 | **no row** | |
| Colombia | 1,081,273 | 340,254 | 219,071 | ~142,000 | <= 0 | 0 | **no row** | |

Total moved from origin mixes to Spanish leaves: **553,000 people** (seu.spanish +421,000; regional leaves
+133,000: Canarian 43,400, Catalan 27,300, Galician 26,700, Andalusian 14,500, Basque 8,700, Asturian 4,800,
Balearic 2,400, Valencian 2,400, Aragonese 1,400, Navarrese 1,000). That more than offsets the -308,000 that
the birth-country switch took from seu.spanish, because the Padrón build counted European-born Spanish nationals as
Spanish while the census build gives them the French/Swiss/German mix.

## 2. Method

**Sources (INE API, servicios.ine.es/wstempus, fetched 3 Dec 2026):**

- Censo 2026, table **68525**: population by country of birth x nationality (española / extranjera). This is the
  same table the ESP adapter reads, with the nationality dimension set to "Española" (`tv=141:21386`).
- Estadística de Adquisiciones de Nacionalidad Española de Residentes (ANES), table **15072**: acquisitions by
  country of birth, 2013-2025, all modes. Table 15083 gives the mode only nationally: 82-87% by residence, the rest by
  option, carta de naturaleza and similar. INE does not publish the mode by country.
- PERE 1 Jan 2026, table **71121**, filtered on place of birth = abroad (`tv=97:68`): Spanish nationals born
  abroad, by country of residence and province of inscription. People born abroad are inscribed where a parent or
  ancestor was registered, so this table gives the regional origin of the descendant population itself. It is a
  better base for descendants than 71122 (Spain-born emigrants), which `regional_abroad.md` used for Venezuela,
  Mexico, Chile and Europe.
- Estadística de Migraciones, table **24290**: inflows 2008-2021 by country of previous residence x country of
  birth x nationality. Used as a cross-check (section 3).

**The estimate.** Spanish nationals born in X are the descended (Spanish by origin, by option, or under the 2007
and 2022 Memoria laws, acquired abroad before arriving) plus those naturalised in Spain. Naturalised in Spain =
ANES 2013-2025, which is exact, plus pre-2013 acquisitions, which have to be estimated: INE's series starts in 2013,
and the Ministry's 1996-2012 files and PC-Axis tables (inclusion.gob.es) returned 403 from here. The pre-2013
estimates come from published fragments of the DGRN concession series:

- 2003 (ACNUR 2010, *Nacionalidad de los hijos de extranjeros nacidos en España*): Peru 2,932, Dominican Republic
  2,639, Ecuador 1,951, Colombia 1,802, Argentina 1,015.
- January 2005 to July 2006 (Mugak): Ecuador 21,945, Colombia 15,214, Morocco 8,804, Peru 6,620, Argentina 4,425,
  Venezuela 1,297.
- 2007-2008 (eldiario.es, DGRN data): Ecuador 46,906, Colombia 29,261, Peru 14,696, Argentina 9,999.
- 1992-2004: 191,865 in all, 60% from Latin America (Mugak).
- 2009-2012: scaled from ANES 2013-2014, which mostly cleared applications filed in 2010-2012.

These fragments were read from search-result summaries, not from the original pages. Each estimate is set at the
high end (see the "Est. before 2013" column), so the descended share errs low.

**Haircut x0.85 (Cuba x0.80).** Two things in the residual are not Spanish descent:

1. Children born abroad to parents naturalised in Spain who went home and came back. They are Spanish by origin but
   not of Spanish descent. The mechanism is real: 21% of Ecuador-born arrivals from Ecuador in 2008-2021 were already
   Spanish nationals (table 24290). It is small where few people had naturalised before 2013 (Venezuela 18,000 of
   305,000).
2. Mixed parentage, and grandchildren of emigrants (one Spanish grandparent) with weaker Spanish identity.

Cuba gets 0.80 because the 2008-2011 Memoria Histórica law made about 70,000 Cubans Spanish as grandchildren, and many
then moved to Spain.

**Errors in the other direction (not corrected, so conservative):**

- Naturalised people who have died or left Spain are still subtracted.
- All post-2013 acquisitions are subtracted, including option and 1-year residence acquisitions, which are mostly
  descendants of Spaniards.
- Descendants who hold only the foreign nationality (for example French nationals of Spanish parents) are not counted.

**Composition of each pair.** Share D is split by PERE regional origin x home identity rate. The rates are those
of `regional_abroad.md`: Galician 0.265, Catalan 0.434, Basque 0.43 (Navarre 0.22 Basque + 0.162 Navarrese),
Canarian 0.524, Andalusian 0.267, Valencian 0.072, Asturian 0.196, Aragonese 0.161, Balearic 0.294. The rest of D is
seu.spanish. Madrid and other regions without an identity leaf stay seu.spanish, which is conservative: Madrid is
13-38% of the base for Mexico, Chile, the USA, the UK and Belgium, where it is inflated by naturalised people who
re-emigrated. The remainder 1 - D takes the origin's own mix from `pipeline.origin.origin_mix(o, min_share=0.005)`,
which keeps only current leaves, drops `unk.*`, applies the census-Romani correction (FRA 0.6%) and drops groups
under 0.5% before renormalising. Shares are rounded to 4 decimals, and the rounding residue goes to the largest group.

Spanish-descended share split per pair (D = regional leaves + seu.spanish):

| Origin | D | Regional leaves | Largest (share of all born in X) | seu.spanish (descended) |
|---|---:|---:|---|---:|
| VEN | 0.160 | 0.049 | Canarian 0.033, Galician 0.008, Catalan 0.004 | 0.111 |
| ARG | 0.160 | 0.033 | Galician 0.014, Andalusian 0.006, Catalan 0.005 | 0.127 |
| CUB | 0.210 | 0.072 | Canarian 0.047, Galician 0.016, Asturian 0.004 | 0.138 |
| URY | 0.130 | 0.033 | Galician 0.020, Catalan 0.004 | 0.097 |
| MEX | 0.190 | 0.026 | Catalan 0.009, Asturian 0.005, Basque 0.005 | 0.164 |
| CHL | 0.060 | 0.011 | Catalan 0.004, Basque 0.003 | 0.049 |
| BRA | 0.020 | 0.004 | Galician 0.002 | 0.016 |
| USA | 0.200 | 0.040 | Canarian 0.011, Catalan 0.011, Galician 0.007 | 0.160 |
| FRA | 0.425 | 0.084 | Catalan 0.036, Andalusian 0.016, Basque 0.011 | 0.341 |
| CHE | 0.630 | 0.126 | Galician 0.046, Catalan 0.039, Andalusian 0.019 | 0.504 |
| DEU | 0.315 | 0.064 | Catalan 0.024, Andalusian 0.017, Galician 0.008 | 0.251 |
| BEL | 0.230 | 0.045 | Catalan 0.019, Andalusian 0.009, Asturian 0.004 | 0.185 |
| GBR | 0.090 | 0.018 | Catalan 0.008 | 0.072 |
| NLD | 0.100 | 0.021 | Catalan 0.008, Andalusian 0.004 | 0.080 |

PERE regional origin of the born-abroad nationals matches the history: Canarias 39% and Galicia 18% for Venezuela;
Canarias 43%, Galicia 28% and Asturias 10% for Cuba; Galicia 58% for Uruguay and 33% for Argentina; Asturias 14% for
Mexico; Galicia 27% for Switzerland; Asturias 9% for Belgium.

## 3. Cross-checks

- **Inflows (table 24290, 2008-2021).** Arrivals born in the country they came from who were already Spanish
  nationals: Venezuela 76,600 (22%), Cuba 41,000 (29%), Argentina 30,000 (17%), Mexico 11,800 (17%), Uruguay 5,300
  (14%), USA 8,300, Switzerland 4,100 (25%), France 9,600. Add the pre-2008 stock (returnees of the 1980s-2000s and
  the 2001-2003 Río de la Plata wave) and 2022-2025, and these are consistent with the residuals in the table above.
- **Age.** 75% of Switzerland-born and 52% of France-born residents are Spanish nationals, and their acquisitions
  are negligible (412 and 3,279 since 2013). Both populations peak at ages 50-64 (table 68522; France-born 55-59:
  38,000, against about 5,000 per five-year group under 20), the cohort of children of the 1960s-70s emigrants.
- **ENI 2007 (Reher and Requena, Real Instituto Elcano DT 49/2008).** 22% of the foreign-born held Spanish
  nationality, and the authors note that many of these were Spanish from birth, "hijos e hijas de españoles". The
  survey gives no breakdown by country.

## 4. Countries with no row

- **Colombia, Dominican Republic, Ecuador, Peru, Bolivia, Paraguay, Honduras.** Spanish nationals minus
  naturalisations leave nothing measurable. PERE there is dominated by Madrid inscriptions (Colombia 57%, Peru 53%),
  i.e. naturalised people who re-emigrated. Spanish emigration to these countries was small, and their own mixes
  already carry the colonial white groups. A row would only restate the origin mix.
- **Morocco** (1.22 M; 310,000 Spanish nationals; 236,000 acquisitions since 2013). It has a real but unmeasured
  group: Spaniards born in the Protectorate and Tangier before 1956. 56,000 Morocco-born residents are 70 or older
  (table 68522), but nationality by age is not published. A row of about 1-2% would be plausible. Not written: low
  confidence, and it would include Sephardic Jews of northern Morocco.
- **Algeria** (122,800; 18,600 Spanish nationals; pieds-noirs of Oran), **Equatorial Guinea** (28,100; 14,800),
  **Portugal** (97,900; 23,800) and **Italy** (170,100; 9,200). These are candidates for a later round.
- **Andorra** (6,875; 84% Spanish). Andorra's own mix already holds 17% Spanish and 8% Catalan, so a row would double
  count. It is too small to matter.
- **Ukraine.** The existing `ESP,UKR` rows in `taxonomy/diaspora_overrides.csv` (Razumkov 2017) are the only ESP
  rows there. No new UKR pair is written, so they stay as they are. No other ESP pair exists to merge.

## 5. Caveat: double counting with the regional overlays

`convert_rest.csv`, `convert_rest2.csv` and `convert_subethnic.csv` convert `seu.spanish` **by place of residence**:
Galicia 0.265, Canarias 0.524 and so on. That is how returnees were counted before the birth-country switch.

The explicit split in these rows gives a Canarian-origin returnee the Canarian leaf at 0.524. If they live in
Canarias, the overlay then converts 0.524 of their remaining seu.spanish again.

Spanish nationals born in these countries often live in their family's region. Residence share divided by PERE
origin share is about 0.5 for Venezuelans in Canarias, 0.6 in Galicia, and 1 for the Switzerland-born in Galicia.

| | People |
|---|---:|
| Explicit regional labels in these rows | 133,000 |
| Estimated double counted | 55,000 |
| Largest double counts | VEN 12,900, FRA 9,800, DEU 6,700, CUB 6,200, ARG 6,000, CHE 4,600 |

The CSV follows the brief (explicit split). Two options for the lead:

- **(a) Overlay-aware.** Scale each regional term by (1 - h_r), where h_r is the share of that region's descendants
  living in the region (estimated from table 68525, Spanish nationals by CCAA). The explicit regional total falls to
  about 43,000 (VEN 15,300, CUB 8,600, ARG 6,800, FRA 3,800, CHE 900), and the difference goes to seu.spanish.
- **(b) No explicit split.** Put all of D in seu.spanish and let the overlays handle the regional identity by
  residence. This undercounts returnees who live outside their ancestral region, for example Canarian-origin
  Venezuelans in Madrid.

The national-level descended shares (section 1) do not depend on this choice.

## 6. Confidence

- **Medium:** Europe-born (naturalisation is negligible, so the residual is close to the census figure), Venezuela,
  Argentina and Cuba (pre-2013 naturalisation is small relative to the stock).
- **Low:** Uruguay, Mexico, Chile, Brazil and the USA, where the pre-2013 estimate is a large part of the residual.
  For Chile and Brazil the share could plausibly be twice or half the value used.

Files: `taxonomy/proposed/esp_returnee_overrides.csv`. Working data and scripts are in the session scratchpad
(INE JSON downloads, `work/build.py`, `work/diag.json`) and are not part of the repo.
