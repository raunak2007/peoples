# Jewish overlay: sources and judgement calls

Files: `jewish_countries.csv` (national core Jewish population and subgroup split, 105 countries and territories) and `jewish_regions.csv` (subnational placement for the largest diaspora countries). All URLs retrieved 2026-12-01.

## Definitions

- **Core Jewish population** (DellaPergola): people who identify as Jews (or are so identified by a household respondent) and have no other religion, plus people with a Jewish parent who have no current religious or ethnic identity. It excludes people of Jewish parentage who follow another religion, non-Jewish household members, and Law of Return eligibles. It is narrower than Pew's "net Jewish population" (US 7.5M) and Sheskin and Dashefsky's community-based count (US 7.7M).
- **Group ids** (from `taxonomy/groups.yaml`): `mena.ashkenazi`, `mena.sephardi`, `mena.mizrahi`, `mena.beta_israel`, `mena.bene_israel`, `mena.bukharan_jewish`, `mena.mountain_jewish`, `mena.georgian_jewish`, `mena.other_jewish` (Italkim, Romaniote, Cochin, Krymchak and others), `mena.jewish_unspecified`. In `jewish_countries.csv`, `other_share` is the sum of the `other_group_ids` pairs.

## Population sources

1. **DellaPergola, Sergio. "World Jewish Population, 2024."** In Arnold Dashefsky and Ira M. Sheskin (eds.), *American Jewish Year Book 2024*, vol. 124. Cham: Springer, 2025. Author's preprint hosted by Israel CBS: https://www.cbs.gov.il/he/Documents/World%20DellaPergola%202024%20complete.pdf. This is the primary source for every `core_jewish_pop`. Country figures come from Table 8.17 (core population as of 1/1/2024, 104 countries with at least 100 Jews). Israel and the West Bank come from Table 8.9. Metro figures come from Table 8.13. Country narratives (§8.4) give the UK, Russia, Germany and Canada detail. The world total is 15,736,800. The rows in the CSV sum to 15,735,600: the 1,200 difference sits in DellaPergola's "Rest of …" regional rows (100–200 each), which have no country.
2. **DellaPergola, Sergio. "World Jewish Population, 2025."** *AJYB 2026* (Springer, 2027). I could not obtain the full text. Its country figures are cited only in `notes`, via the Jewish Virtual Library transcription at https://www.jewishvirtuallibrary.org/jewish-population-of-the-world. That table mixes in non-DellaPergola figures (US 7,731,850 from Sheskin, Israel 7,828,000 from CBS) and has evident typos (Tunisia 3,500, Thailand 2,300, Cyprus 5,600), so I did not adopt it. JVL's own footnote gives DellaPergola's 1/1/2025 values as US 6,305,000 and Israel 7,212,900. Secondary sources put the 2025 world total at about 15.8M.
3. **Israel Central Bureau of Statistics. Media release 117/2026, "Israel's Independence Day 2026"** (19 April 2026). https://www.cbs.gov.il/he/mediarelease/DocLib/2026/117/11_26_117e.pdf. It reports 7.790M "Jews and Others" out of 10.244M. CBS does not give core Jews alone in that release; "Others" (about 6%) are non-Jewish Law of Return immigrants and their families. Also used: **CBS media release 124/2025** (22 April 2025), https://www.cbs.gov.il/he/mediarelease/DocLib/2025/124/11_25_124e.pdf, which puts world Jewry at 15.7M at the start of 2024 (45% in Israel, 40% in the US).

## Subgroup-split sources

4. **Pew Research Center. *Israel's Religiously Divided Society*.** 8 March 2016, chapter "Identity". https://www.pewresearch.org/religion/2016/03/08/identity/. Israeli Jews are 45% Ashkenazi and 48% Sephardi or Mizrahi (combined), from 5,601 face-to-face interviews, 2014–15.
5. **Israel CBS. *Statistical Abstract of Israel 2024*, Table 2.8 "Jews and others, by country of origin and age", 2023 average** (published 14.01.2025, corrected 05.02.2025). https://www.cbs.gov.il/he/publications/DocLib/2024/2.ShnatonPopulation/st02_08x.pdf. Country of origin is the person's own birthplace, or the father's birthplace for the Israel-born. Also used: Statistical Abstract 2025, Table 2.7 (continent of origin), https://www.cbs.gov.il/he/publications/DocLib/2025/2.ShnatonPopulation/st02_07.pdf.
6. **Pew Research Center. *Jewish Americans in 2020*, ch. 9 "Race, ethnicity, heritage and immigration among U.S. Jews".** 11 May 2021. https://www.pewresearch.org/religion/2021/05/11/race-ethnicity-heritage-and-immigration-among-u-s-jews/. Results: 66% Ashkenazi, 3% Sephardic, 1% Mizrahi, 6% mixed, 7% clearly Sephardic or Mizrahi in any combination, 17% "just Jewish", 8% other customs, 5% unsure.
7. **Cohen, Erik H. *The Jews of France at the Turn of the Third Millennium: A Sociological and Cultural Analysis*.** Ramat Gan: Rappaport Center, Bar-Ilan University, 2009 (research paper no. 19). https://archive.jpr.org.uk/download?id=1591. Uses the 2002 FSJU survey: Table 15 gives 70% Sephardi and 24% Ashkenazi, Table 2 gives country of birth, and the geographic-distribution section gives department shares. Corroborated by Religioscope, "France: un portrait de la population juive", 5 December 2002, https://religion.info/2002/12/05/france-un-portrait-de-la-population-juive (70% Sephardi, 24% Ashkenazi, 6% both).
8. **Graham, David and Jonathan Boyd. *Jews in the UK today: Key findings from the JPR National Jewish Identity Survey*.** London: Institute for Jewish Policy Research, February 2024. https://archive.jpr.org.uk/download?id=19538. Results: 82% Ashkenazi, 5% Sephardi, 9% mixed, 2% other, 2% don't know.
9. **Brym, Robert, Keith Neuman and Rhonda Lenton. *2018 Survey of Jews in Canada: Final Report*.** Environics Institute, 2019. https://president.yorku.ca/files/2019/03/historicstudy-JewsInCanada.pdf. Results: 83% Ashkenazi and about 10% Sephardi or Mizrahi. Chapter 9 says Sephardim are probably undercounted, at more than 40,000, and puts Montreal at 25% Sephardi on the 2011 NHS (Shahar 2015).
10. **Jewish Virtual Library (American-Israeli Cooperative Enterprise), country "Virtual Jewish History Tour" pages:** Argentina (~15% Sephardic; Rosario 15–20k; Córdoba 5–9k), Uruguay (75% Ashkenazi, 11% Sephardic; 95% in Montevideo), Turkey (96% Sephardim; Istanbul ~17,000, Izmir ~1,500), Mexico (Comité Central 2000 study, families by community), Panama, Chile, Venezuela, Iran, Belgium, Brazil. All at https://www.jewishvirtuallibrary.org/<country>-virtual-jewish-history-tour. This is a secondary source.
11. **Azerbaijan:** Modern.az, "Things you didn't know about Jews in Azerbaijan" (https://modern.az/en/olke/586026/things-you-didnt-know-about-jews-in-azerbaijan-interesting), which gives about 16,000 Jews: 11,000 Mountain, 4,300 Ashkenazi, 700 Georgian. Also JVL Azerbaijan. Low reliability.
12. **Russia census 2021:** reported in DellaPergola 2024 §8.4.8 (83,896 including subgroups) and Jewish News/JTA, "Number of Russian Jews down sharply in last decade, pre-Ukraine war census reveals", 2023 (https://www.jewishnews.co.uk/number-of-russian-jews-down-sharply-in-last-decade-pre-ukraine-war-census-reveals/), which gives 82,644 "Jews". The 2010 subgroup counts (Mountain 762, Georgian 78, Central Asian 32, Krymchak 90) are Tolts's figures as reported in secondary sources.
13. **US Bukharan Jews:** JTA, "In Demographic Shift, Bukharians Remaking Kew Gardens Hills", 12 February 2020 (https://www.jta.org/2020/02/12/ny/in-demographic-shift-bukharians-remaking-kew-gardens-hills). Communal leaders estimate about 50,000 in Queens.
14. **Argentina composition:** besides JVL, a Meldar (Univ. Pablo de Olavide) article says Ashkenazim are about 80% of Argentine Jews.

## Subnational sources

15. **Sheskin, Ira M. and Arnold Dashefsky. "United States Jewish Population, 2024."** *AJYB 2025*. Cham: Springer, 2026. The CSA table comes via JVL, "Largest Jewish Populated Metropolitan Areas in the United States", https://www.jewishvirtuallibrary.org/largest-jewish-populated-metropolitan-areas-united-states. The state table comes via JVL, "Jewish Population in the United States by State", https://www.jewishvirtuallibrary.org/jewish-population-in-the-united-states-by-state (US total 7,731,850). San Diego MSA (100,700) is from DellaPergola 2024 Table 8.13.
16. **Statistics Canada. Census 2021, Table 98-10-0354-01, "Religion by gender and age: Census divisions"** (includes census subdivisions). https://www150.statcan.gc.ca/n1/tbl/csv/98100354-eng.zip. Statistics Canada Open Licence.
17. **Office for National Statistics. Census 2021, TS030 Religion, lower-tier local authorities**, via Nomis bulk download https://www.nomisweb.co.uk/output/census/2021/census2021-ts030.zip. Open Government Licence. The UK denominator of 277,600 (E&W 271,327 plus Scotland and NI) is from DellaPergola 2024 §8.4.5.
18. **Australian Bureau of Statistics. Census 2021, G14 Religious affiliation**, LGA and SUA, through the ABS Data API (`C21_G14_LGA`, `C21_G14_SUA`), https://data.api.abs.gov.au/rest/data/C21_G14_LGA/all. Judaism total 99,956. CC BY 4.0.
19. **IBGE. Censo Demográfico 2010, Tabela 137 (População residente, por religião: Judaísmo)**, metropolitan regions, SIDRA API https://servicodados.ibge.gov.br/api/v3/agregados/137. The 2022 census tables published so far fold Judaism into "Outras religiosidades".
20. **Zentralwohlfahrtsstelle der Juden in Deutschland (ZWST). *Mitgliederstatistik der jüdischen Gemeinden und Landesverbände in Deutschland 2024*.** Frankfurt, 2025. https://zwst.org/sites/default/files/2025-06/ZWST-Mitgliederstatistik-2024-web.pdf. 89,197 members on 31.12.2024.
21. **Graham, David. *The Jews of South Africa in 2019: Identity, community, society, demography*.** JPR / Kaplan Centre, University of Cape Town, 2020. https://archive.jpr.org.uk/download?id=7342. Estimates Johannesburg 30,000 (58%), Cape Town 12,500 (24%) and Durban 3,400 (7%) of 52,300.
22. **Russia, city counts from census 2021:** Wikipedia, "Ethnic groups in Moscow" (Moscow 28,014), https://en.wikipedia.org/wiki/Ethnic_groups_in_Moscow; and ru.wikipedia, "Население Санкт-Петербурга" (St Petersburg 9,205), citing Rosstat. Rosstat itself was unreachable from this environment.
23. **Ukraine census 2001:** uk.wikipedia, "Українські євреї" (Kyiv 17.9k, Odesa 12.4k, Dnipropetrovsk 11.0k), https://uk.wikipedia.org/wiki/Українські_євреї; and en.wikipedia, "2001 Ukrainian census" (Kharkiv oblast 11.5k).
24. **Switzerland:** World Jewish Congress, "Community in Switzerland", https://www.worldjewishcongress.org/en/about/communities/CH. Citing DellaPergola, it gives a 2016 total of 18,600, with Zurich 6,800, Geneva 4,400 and Basel 2,600.
24a. **Mexico City share:** ReVista (Harvard DRCLAS), "Exploring Mexican Judaism", https://revista.drclas.harvard.edu/?p=23352 ("over 95 percent living in the capital city"). This is consistent with the Comité Central 2000 family counts, in which only Guadalajara (2.5%) and Monterrey (2.5%) lie outside Mexico City.
25. **Hungary:** Wikipedia, "History of the Jews in Hungary", citing Kovács (2010): about 90% live in Budapest.
26. **Staetsky, L. Daniel and Sergio DellaPergola. *Jews in Europe at the turn of the Millennium: Population trends and estimates*.** JPR, October 2020. https://archive.jpr.org.uk/download?id=8763. Used for Belgium (Antwerp vs Brussels affiliation), Turkey (Istanbul) and the Channel Islands (mostly Jersey).

## Judgement calls

**Edition choice.** The 2024 edition (AJYB 2024, published 2025) is the latest DellaPergola chapter whose full table I could read. The 2025 edition exists, but only a JVL transcription was available, and that transcription contains errors and mixes sources, so its numbers appear only in `notes`. The 2024 and 2025 editions differ by at most a few percent for any large country, apart from Israel's growth (7,153,000 to 7,212,900).

**Israel and the West Bank.** DellaPergola counts the 491,100 West Bank Jews under the State of Israel. I moved them to `PSE`, so `ISR` = 6,661,900. `ISR` still contains East Jerusalem (239,100) and the Golan (27,000). If the basemap's PSE polygon (Natural Earth) includes East Jerusalem, move 239,100 to PSE; likewise move the Golan figure if the basemap puts the Golan in SYR. The PSE row reuses Israel's split. Settlers are probably more Ashkenazi than average because of the large Haredi towns, but no source quantifies this.

**Sephardi vs Mizrahi rule.** As instructed, I coded origin as follows:
- North Africa (Morocco, Algeria, Tunisia, Libya, Egypt), Turkey and the Balkans (Bulgaria, Greece, Bosnia, Macedonia, Serbia in part) as Sephardi.
- Iraq, Iran, Yemen, Kurdistan, Afghanistan and other non-FSU Asia as Mizrahi.
- Syria and Lebanon 50/50. Aleppo and Damascus had a Spanish-exile elite on top of an older Musta'arabi majority.

This differs from Israeli everyday usage, which calls Moroccan Jews "Mizrahi". `groups.yaml` also lists "Moroccan Jews" as an alt name of `mena.mizrahi`. Under the instructed rule they go to `mena.sephardi`; fix that alt name or the rule so the two agree.

**Israel split.** Pew's self-identification (2016) is the only national source that covers the third generation. That generation is 47.9% of CBS's "Jews and others", all with an Israel-born father, and CBS assigns them no origin. Pew does not separate Sephardi from Mizrahi, so I split its 48% by the ratio of Sephardi-origin to Mizrahi-origin people in CBS Table 2.8 (first and second generation): 817.1k to 496.8k, or 0.622 to 0.378. That assumes the third generation has the same mix. Beta Israel (Ethiopia origin, 170.0k, about 2.4%) and Bene Israel (India and Pakistan origin, 49.7k, about 0.7%) come from CBS. The rest of Pew's 7% (mixed, other, don't know) went pro rata to Ashkenazi and Sephardi/Mizrahi. Result: Ashkenazi 0.469, Sephardi 0.311, Mizrahi 0.189, Beta Israel 0.024, Bene Israel 0.007. Bukharan, Mountain and Georgian Jews are not split out because CBS folds them into "USSR (former)". Community figures of roughly 100k each circulate, but none is citable. They therefore sit inside Ashkenazi and Mizrahi, mostly Ashkenazi, since FSU immigrants answer that way.

**United States.** I derived the split from Pew 2020 heritage answers (see the CSV note), which gives Ashkenazi 0.920. That is above the 85–90% suggested in the brief, because Pew's "just Jewish" and "unsure" answers (32%) are allocated like the rest. Mizrahi (0.018) is probably too low: Pew itself says its labels miss many Iranian and Syrian Jews, which would be roughly 100k or more in Los Angeles and Brooklyn/New Jersey. A version with Mizrahi about 0.03 and Ashkenazi about 0.905 is equally defensible. Bukharan (0.008) comes from the commonly cited 50,000 in Queens. The subnational distribution uses Sheskin and Dashefsky's community-based geography (7.73M) and applies those shares to DellaPergola's 6.3M core. That assumes core Jews are distributed like the broader count; the excess is concentrated in big metros with high intermarriage, so the assumption is roughly neutral. The 25 CSAs, San Diego and ten state residuals place 91% of US Jews explicitly. The remaining 9% (e.g. CT outside the NY CSA, Wisconsin, Kansas City, Tennessee, Virginia outside DC) is left to be spread by population.

**France.** Cohen's 2002 survey (70% Sephardi, 24% Ashkenazi, 6% both) is old, but nothing newer publishes the split. Since 2002, aliyah (about 60,000) has been disproportionately Sephardi, while Ashkenazi intermarriage is higher, so the two effects partly cancel. I reassigned 3 points to Mizrahi for Iranian, Iraqi, Lebanese, Egyptian and Syrian-origin Jews. For regions: Île-de-France is 53% (DellaPergola PJP ratio). Within it, the five named departments carry Cohen's 2002 survey shares, and the outer three departments take the residual, 4.2%. Marseille, Nice, Lyon and Strasbourg use department shares. I found no figure for Toulouse, so that row is blank.

**UK and Canada.** Both surveys use an "Ashkenazi vs Sephardi" frame in which "Sephardi" also covers Mizrahi (Iraqi, Persian, Indian-Baghdadi). The 0.07/0.03 split (UK) and 0.085/0.025 split (Canada) are judgement. Canada's census counts Jews by religion (335,295); I applied their distribution to the 400,000 core.

**Mexico.** I split the Syrian majority 50/50 per the Syrian rule. Shares come from family counts (2000) in the Comité Central study, not persons.

**Russia and Azerbaijan.** The Russian 2021 census almost certainly undercounts Mountain Jews, who mostly write "Jew"; the 1.2% Mountain share is a floor. Azerbaijan's split comes from a single journalistic source.

**Regional defaults.** These apply where no country source was found; the CSV flags them in `source_split`.
- **D_ASHK** (Central/Eastern Europe and European FSU): Ashkenazi 1.0.
- **D_WEST** (small Northern/Western European communities, NZ): Ashkenazi 0.90, Sephardi 0.06, Mizrahi 0.04.
- **D_LATAM**: Ashkenazi 0.75, Sephardi 0.20, Mizrahi 0.05.
- **D_CARIB**: Ashkenazi 0.80, Sephardi 0.20.
- **D_EXPAT** (Asia, sub-Saharan Africa, Gulf, Pacific): Ashkenazi 0.80, Sephardi 0.10, Mizrahi 0.10.
- **North Africa**: Sephardi 1.0.

Several mid-sized countries also have explicitly labelled JUDGEMENT splits, because I found no quantitative source: Germany, Australia, Brazil, South Africa, Netherlands, Belgium, Italy, Switzerland, Spain, Austria, Panama, Venezuela, India, Greece, Georgia, Uzbekistan and others. Italy gives 0.40 to `mena.other_jewish` for the Italkim. Austria and Uzbekistan get Bukharan shares, Georgia gets Georgian Jews, and India gets Bene Israel. These follow well-documented community histories, but the magnitudes are mine.

**Small or ambiguous DellaPergola rows.**
- "Netherlands Antilles incl. Aruba" goes to CUW.
- "Virgin Islands" goes to VIR (US).
- "Channel Islands" goes to JEY.
- "Syria and Lebanon" (100) goes entirely to SYR.
- "China" includes Hong Kong and Macao (footnote r); split HKG out if the basemap separates it.
- "Turkey" and "Russia" include their Asian parts.
- Ethiopia's 100 excludes the thousands of Falash Mura/Zera Beta Israel awaiting aliyah.
- Nigeria's 100 excludes the Igbo Judaizing groups.

**Regions file conventions.** For each country, `share_of_country` values sum to at most 1, and the remainder is meant to be spread by population. Coordinates are city or metro centres, or the main Jewish district where the note says so (e.g. Stamford Hill, Prestwich, Sarcelles, North York, Glenhazel). Blank shares mean no quantitative source was found; the note says what is known qualitatively (Belgium, Netherlands, Italy, Sweden, Chile, Panama, Iran, Venezuela, Toulouse, Rosario, Córdoba, Glasgow). Census-of-religion distributions (UK, Canada, Australia, Brazil), German community membership, and 2001 Ukrainian census shares are proxies for where core Jews live. The Ukrainian distribution predates the 2022 war and is now unreliable.

**Not done.** Several figures were not retrieved:
- Iran census 2016 religion by province.
- Hungary census 2022 Jews by county.
- Scotland census 2022 by council area.
- Israel's internal distribution (not requested; CBS publishes Jews by district and locality, for example in Statistical Abstract Table 2.11, if needed).
- A direct read of the Sheskin and Dashefsky chapter. The JVL transcription was used instead.
