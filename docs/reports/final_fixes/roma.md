# Roma: one rule for every country (task `roma`)

Files written (nothing else was changed, nothing was built):

- `taxonomy/overlays/minorities_roma.csv`: 433 placement rows, 31 (country, group) pairs, same header as
  `minorities.csv`. The build reads it automatically (`_rows("minorities.csv")` also reads `minorities_*.csv`).
- `taxonomy/proposed/roma_overrides.csv`: 164 diaspora-override rows, 19 (destination, origin) pairs (DEU and AUT),
  `diaspora_overrides.csv` header, each pair sums to 1.
- This report.

Generator scripts (scratch, not part of the repo):
`/tmp/claude-0/-home-user-peoples/131d9ac5-4963-5812-95fd-9812af017cd8/scratchpad/roma/gen.py` (rows),
`/tmp/claude-0/-home-user-peoples/131d9ac5-4963-5812-95fd-9812af017cd8/scratchpad/roma/ovr.py` (overrides),
`/tmp/claude-0/-home-user-peoples/131d9ac5-4963-5812-95fd-9812af017cd8/scratchpad/roma/spill.py` (side effects).

## How the rows work

Each row is one place's share of the country's cited total. Its note starts `Cited total N; map before M`. The build
(`pipeline/overlay.py:minorities`) adds N minus the current map value, splits that by the rows' shares, and takes
the people from the row's donors in the place. It only raises: where the map is already at or above N, nothing
happens. The census Roma already on the map stay where they are, so placing the increment by the census regional
distribution gives a total that follows that distribution.

All rows use `admin1` (exact geoBoundaries gbOpen `shapeName`, checked against the files; lon/lat is a
representative point) or `point` + radius where ADM1 is too coarse (SVN has 2 halves, GBR 4 nations, GRC 8 regions)
or for city-level placement (BIH, GBR, GRC, SVN, AZE, MEX, USA, CAN). Every `group_id` and donor was checked to be a
leaf of `taxonomy/groups.yaml`. No new leaves were needed.

**Checking the CoE figures.** rm.coe.int and coe.int are blocked from here (Cloudflare 403), and so is the Internet
Archive. Figures were checked where a second source quotes the CoE table:

- European Commission Roma country pages ("The Council of Europe estimates that there are approximately …"): CZE
  250,000; HRV 30-40,000; SVN 8,500; GRC 265,000; FIN 11,000; LVA 5,600; LTU 3,000; EST 1,250; DNK 5,500; BEL 30,000;
  CYP 1,250; DEU 105,000; ITA 140,000.
- BIH 58,000 (range 40,000-76,000, "July 2012 estimates of the Council of Europe"): Wikipedia, citing the CoE table.
- UKR range 120,000-400,000: OSCE/ODIHR HDIM document.
- MDA 107,100, BLR 47,500, ALB 115,000, MNE 20,000, POL 32,500, TUR 2,750,000, RUS 825,000, GBR 225,000: the owner's
  table and the July 2012 table as I know it. **These were not re-checked online.**
- **Conflicts:** the EC pages give **AUT 25,000** (the owner's table says 35,000) and **NLD 37,500** (owner: 40,000).
  The EC pages probably quote an earlier version of the CoE table. The EC Poland page gives 12,731, which is the 2002
  census count, not an estimate, so I used the CoE 32,500.

## 1. New rows (Europe, Turkey, Russia, the Caucasus)

"Map" = current value of the leaf in `data/stats/<ISO3>.json`. "After" = what the build should reach (the cited
total, since every one is above the map). Confidence is low for all except LVA (medium).

| Country | Leaf | Map | Cited | Source of the total | Placement (rows) |
|---|---|---:|---:|---|---|
| CZE | roma | 29,712 | 250,000 | CoE avg (150-350k); EC page | Census 2021 by kraj, Romská 21,691 (`data/raw/cze`): Ústecký 19%, Moravskoslezský 16%, Středočeský 9%, Praha 8% … (14 kraje) |
| UKR | roma | 34,738 | 260,000 | CoE avg (120-400k) | Census 2001 by region (`data/raw/ukr/oblast`): Zakarpattia 29%, Donetsk, Dnipropetrovsk, Odesa 8.5% each, Kharkiv, Luhansk … (25 regions). War displacement not reflected |
| MDA | roma | 10,289 | 107,100 | CoE avg (14.2-200k) | Census 2024 by raion (`data/raw/mda`): Ocnița/Otaci 19%, Soroca 9%, Chișinău 8%, Rîșcani, Edineț … (29). No Transnistria row (not enumerated) |
| BIH | roma | 11,532 | 58,000 | CoE July 2012 avg (40-76k) | Census 2013 by canton: Zenica-Doboj 3,158 (Zenica, Kakanj-Visoko), Tuzla 2,821, RS 2,057 (Bijeljina, Prijedor-Banja Luka, Doboj), Sarajevo 1,775, Central Bosnia 1,347; rest (Bihać, Brčko, Mostar) by judgement. 11 points |
| ALB | roma | 10,442 | 101,500 | CoE avg 115,000 (80-150k) minus the map's 13,535 Balkan Egyptians (CoE's "Roma" includes Egyptians; conservative reading) | Judgement by qark: Tiranë 22%, Fier 13, Korçë 12, Elbasan 11, Durrës 9, Berat 8, Vlorë 7 … (12) |
| MNE | roma | 6,026 | 20,000 | CoE avg (15-25k) | Census 2011 municipal shares, rounded: Podgorica (Konik) 60%, Nikšić 8, Berane 8 … (11 municipalities) |
| POL | roma | 12,675 | 32,500 | CoE avg (15-50k) | NSP 2021 by voivodeship (`data/raw/pol`): Silesia 13%, Lesser Poland (Bergitka Roma) 12%, Lower Silesia 11%, Masovia 11% … (16) |
| HRV | roma | 18,478 | 35,000 | CoE avg (30-40k); EC page | Census 2011 by county (hr.wikipedia infobox, citing DZS): Međimurje 29%, Zagreb 16%, Osijek-Baranja 11%, Sisak-Moslavina 8% …; last 1,743 by judgement (13 counties) |
| BLR | roma | 6,776 | 47,500 | CoE avg (25-70k) | Judgement by oblast: Gomel 24%, Minsk City 18%, Minsk 16%, Mogilev 14%, Vitebsk 12%, Brest 9%, Grodno 7%. The Belstat 2019 oblast table was not checked |
| SVN | roma | 6,266 | 8,500 | CoE avg (7-10k); EC page | Prekmurje 38%, Novo mesto/Dolenjska 30%, Bela krajina 10%, Krško-Brežice 7%, Kočevje 7%, Ljubljana, Maribor (7 points; judgement) |
| GBR | romanichal | 37,270 | 70,000 | CoE avg 225,000 Gypsies, Roma and Travellers minus the map's Roma (109,646) and Irish Travellers (45,040) | Judgement informed by Census 2021 "Gypsy or Irish Traveller" and the caravan count: Kent, Essex, Surrey/Sussex, Cambridgeshire, Yorkshire, London … South Wales, Central Scotland (15 points) |
| TUR | roma | 1,319,187 | 2,640,000 | CoE avg 2,750,000 (0.5-5M) minus 110,000 Dom | Judgement by province: İstanbul 22%, İzmir 10%, Edirne 6, Bursa 6, Tekirdağ 5, Manisa 5, Ankara 5 … (23) |
| TUR | dom | 0 | 110,000 | MRG/Zerda 2023 (Hatay ~70k, Adıyaman 15k, Malatya 10k) + Diyarbakır ~14k (academic) | Hatay 50%, Adıyaman 12, Diyarbakır 12, Malatya 9, Şanlıurfa 7, Gaziantep 6, Kahramanmaraş 4 |
| RUS | roma | 209,636 | 825,000 | CoE avg (450k-1.2M) | Census 2021 "Tsygane" by federal subject, 54 subjects with 500+ (`data/raw/rus`): Stavropol 23%, Rostov 9%, Krasnodar 7%, Tambov, Voronezh … |
| GRC | roma | 173,022 | 265,000 | CoE avg (180-350k); EC page | Judgement (21 points): West Attica/western Athens 19%, Thessaloniki 10%, Larissa 7%, eastern Attica 6%, Patras 6%, Karditsa, Aitoloakarnania, Komotini … |
| FIN | roma | 696 | 11,000 | CoE avg (10-12k); EC page. Finnish Kale | Judgement: Uusimaa 40%, Pirkanmaa 8, Kymenlaakso, Päijät-Häme, Finland Proper 7 each … (14) |
| LVA | roma | 4,779 | 5,600 | CoE via EC page | CSB IRE031, Roma by municipality 2021 (`data/raw/lva`): Rīga, Ventspils, Jelgava, Daugavpils, Jūrmala … (20) |
| LTU | roma | 0 | 3,000 | CoE via EC page (census 2011: 2,115) | Judgement: Vilnius County 50% (Kirtimai), Kaunas 15% … (10) |
| EST | roma | 0 | 1,250 | CoE via EC page (official 584) | Judgement: Harju 30%, Tartu, Valga, Viljandi, Ida-Viru, Pärnu … (8) |
| DNK | roma | 4,073 | 5,500 | CoE via EC page (1-10k) | Hovedstaden 75% (Helsingør, Copenhagen), rest by judgement |
| BEL | roma | 23,954 | 30,000 | CoE via EC page (20-40k; Roma, Manouches, Voyageurs) | Brussels 35%, Flanders 40%, Wallonia 25% (judgement) |
| CYP | roma | 0 | 1,250 | CoE via EC page | Limassol 45%, Nicosia 25%, Paphos 20%, Larnaca 10% (Kurbet in the south; judgement) |
| AZE | dom | 0 | 2,000 | CoE, "Mirrors" manual (2015) p.179 (Garachi) | Goychay-Ujar-Agsu 80%, Nakhchivan 20% (Patkanov 1887; judgement) |
| AUT | roma | 70,744 | 35,000 | CoE avg (20-50k) | Raise-only floor; it does nothing today (map above). Wien 45%, Burgenland 12% (Oberwart), Lower and Upper Austria, Styria … It matters only if the AUT overrides in section 4 are adopted |

The note on each row says which parts of the split are judgement. A regional split by judgement is still better
than the current map, where most of these countries' Roma are spread in proportion to everyone else (modelled
countries: BIH, ALB, MNE, HRV, BLR, SVN, TUR) or sit only where the census found them.

## 2. Countries that already had Roma rows (not duplicated)

Nothing needs to change in `minorities.csv` or `minorities_srb.csv`.

| Country | Leaf | Map | Cited now | CoE avg | Comment |
|---|---|---:|---:|---:|---|
| ROU | roma | 1,849,480 | 1,850,000 | 1,850,000 | OK |
| BGR | roma | 749,815 | 750,000 | 750,000 | OK |
| HUN | roma | 748,192 | 750,000 | 750,000 | OK |
| SRB | roma | 599,528 | 600,000 | 600,000 | OK (`minorities_srb.csv`) |
| MKD | roma | 197,557 | 197,570 | 197,570 | OK |
| SVK | roma | 449,712 | 450,000 | 490,000 | Keep: Atlas rómskych komunít 2019 is newer, official and better than the CoE figure |
| ESP | gitano | 724,862 | 725,000 | 725,000 | OK |
| PRT | gitano | 47,487 | 47,500 | 52,000 | Keep: INE ICOT 2023 is newer and official |
| FRA | roma | 396,827 | 400,000 | 400,000 | OK |
| ITA | roma | 139,893 | 140,000 | 140,000 | Total OK, but see section 4: about 103,000 of it comes from the ROU migrant mix (9.7% Roma), so the rows meant for Italian Sinti and Rom citizens add almost nothing |
| SWE | roma | 49,898 | 50,000 | 50,000 | OK |
| DEU | sinti | 59,901 | 60,000 | (105,000 all Roma) | OK; see section 4 for DEU Roma |

## 3. Left without rows, and why

- **XKX**: map 37,627 (Census 2024: Roma 9,172, Ashkali 17,268, Egyptians 11,188) = the CoE 37,500 for Roma, Ashkali
  and Egyptians. Nothing to add.
- **NLD**: map 15,166; CoE 40,000 (EC page: 37,500). The CoE figure includes about 30,000 woonwagenbewoners
  (caravan dwellers/Travellers, mostly not of Romani descent). Dutch estimates for Roma and Sinti proper are
  6,000-20,000, so the map already covers them. There is no Traveller leaf to put the rest in. I left it as is.
- **IRL**: map Roma 22,227 + Irish Travellers 37,342 = 59,569, against CoE 37,500 (Travellers and Roma). Census
  2022 counted 32,949 Travellers and, for the first time, 16,059 Roma. The map is a little above both counts. It is
  not undercounted; no rows.
- **CHE**: map 46,125, against CoE 30,000 (which includes non-Romani Yenish). It is an overcount from Balkan
  migrant mixes (MKD 12,000, SRB 8,300, ROU 4,700, XKX 3,800). The general fix in section 4 would bring it down.
- **NOR**: map 2,765. I could not check the CoE average for Norway (Wikipedia: 4,000-10,000 Romani/Tater plus about
  700 Rom). Taters are of Romani descent but have no leaf of their own. I did not add rows.
- **GEO, ARM** (Lom/Bosha, small Roma groups): no citable figure found. The CAHROM thematic report on Georgia
  (2017) is on rm.coe.int, which is blocked. No rows.
- **LUX** (CoE 300), **ISL, MLT, AND, LIE, MCO, SMR** (no CoE estimate): fewer than 3 dots each, so no rows.

## 4. Overcounts: DEU and AUT

**Cause.** Migrants take their origin's built mix (`pipeline/origin.py`), and the origins' Roma shares are now CoE
levels: BGR 11.2%, MKD 10.9%, ROU 9.7%, SRB 8.9%, SVK 8.2%, HUN 7.8%. Migrants enter through the citizenship and
birthplace adapters and the second-generation overlay. The only existing override is (DEU, ROU), with Roma 2.6%.
Roma of migrant origin, by origin (people × origin Roma share; people = the larger of UN DESA 2024 stock and
`second_generation.csv`):

| | DEU now | DEU with overrides | AUT now | AUT with overrides |
|---|---:|---:|---:|---:|
| BGR | 42,660 | 15,627 | 4,750 | 1,740 |
| SRB | 32,893 | 7,285 | 20,077 | 4,446 |
| MKD | 25,873 | 5,991 | 5,405 | 1,252 |
| HUN | 19,818 | 5,552 | 9,174 | 2,570 |
| ROU | 29,187 (existing override) | 29,187 | 17,693 | 5,395 |
| SVK | 0 | 0 | 4,736 | 711 |
| TUR | 47,272 (96,748 if the TUR rows are adopted) | 47,139 | 4,637 (9,490) | 4,624 |
| BIH, CZE, HRV | 4,734 (21,513 if the new rows are adopted) | 4,351 | 1,477 (6,684) | 1,407 |
| XKX, GRC, ESP, other | about 29,000 | unchanged | about 1,800 | unchanged |
| **Total of migrant origin** | **232,080** | **144,776** | **69,779** | **23,975** |
| + German Sinti row | 60,000 | 60,000 | – | – |
| **Map Roma** | **295,270** | **about 205,000** | **72,042** | **35,000 (floor row)** |

**Recommendation: write the overrides** in `taxonomy/proposed/roma_overrides.csv`. For each listed
(destination, origin) pair, the Roma share of migrants is the origin's **census** self-identification share (cited
per row: BGR 4.09%, ROU 2.99%, MKD 2.53%, HUN 2.19%, SRB 1.98%, SVK 1.23%, HRV 0.46%, BIH 0.36%, CZE 0.21%; TUR keeps
its current 1.53%, KONDA-based). The other groups keep the origin's map proportions (`data/stats/<origin>.json`,
leaves of at least 0.2%), rescaled to sum to 1. Pairs: DEU × (BGR, SRB, HUN, MKD, SVK, TUR, BIH, CZE, HRV) and
AUT × (ROU, BGR, SRB, HUN, MKD, SVK, TUR, BIH, CZE, HRV). (DEU, ROU) already exists and is left alone.

Why the census share:

- The CoE averages estimate Roma living in the origin country, including those who do not declare themselves Roma.
  They say nothing about who emigrated.
- No source gives the Roma share of Romanian, Bulgarian or Serbian migrants in Germany or Austria. The census share
  is the citable floor. It matches the method of the existing (DEU, ROU) override, which was built when ROU had its
  census share.
- The result is plausible. DEU comes to about 205,000, inside the Minority Rights Group range of 170,000-300,000
  and above the CoE 105,000, which predates EU free movement for ROU/BGR (2014) and the Western Balkan asylum years.
  AUT falls to about 24,000 of migrant origin, and the new AUT floor row lifts it back to the CoE 35,000 by
  placing autochthonous Burgenland Roma, Sinti and Lovara plus Vienna.

If the overrides are adopted, AUT's dots move: about 36,000 fewer migrant Roma spread with Balkan migrants, and
35,000 placed by the floor row.

**Alternative (accept), for DEU only:** 295,000 is at the top of the MRG range (170-300k). Accepting it is
defensible for DEU, but not for AUT (72,000 is double the CoE figure and above every estimate I found, which is
40-50,000 at most). The DEU,TUR override is needed in any case if the TUR rows are adopted (section 5).

**Caveats.** These overrides freeze the origins' current non-Roma mixes, including their refugee components: TUR's
mix carries 2.4% Syrians (`mena.syrian`) and CZE's carries 4.5% Ukrainians. A Turkey-born or Czech-born migrant in
Germany should not carry those. This problem already exists in today's `origin_mix`; the lead may want to drop
those groups from these pairs.

## 5. Side effects of the new rows on other countries' migrants (important)

Raising an origin's Roma share raises the Roma among its emigrants everywhere without an override. First-generation
stock only (UN DESA 2024); the second-generation overlay multiplies this in DEU, AUT and other countries:

| Origin raised | Share change | Extra Roma abroad | Main destinations |
|---|---:|---:|---|
| TUR | +1.6 pp | 50,000 | DEU 24,000 (before 2nd gen), FRA 4,200, NLD 3,500, USA 2,800, AUT 2,600, GBR 2,300 |
| UKR | +0.65 pp | 37,000 | RUS 21,000, USA 3,300, BLR, ROU, ISR, MDA (EU destinations have UKR overrides) |
| RUS | +0.43 pp | 34,000 | UKR 19,000, KAZ 3,200, USA 2,600 |
| MDA | +3.6 pp | 31,000 | ITA 7,700, RUS 5,900, UKR 5,500, ROU 2,900 |
| ALB | +3.9 pp | 29,000 | ITA 21,000, MKD 2,700, FRA 2,100 (GRC has an override) |
| BIH | +1.5 pp | 14,000 | DEU 4,700, AUT 2,700, SVN 2,000 |
| CZE | +2.1 pp | 12,000 | DEU 7,100, SVK 2,000 |
| GBR, ARG, GRC, BRA, BLR, HRV, MNE | | 2,000-12,000 each | mostly spread thin |

In total, about 260,000 extra Roma would appear in destination countries (first generation), mostly where they are
not documented: Albanians in Italy and Ukrainians/Russians in each other's countries. The same mechanism already
puts about 103,000 Roma among Romanians in Italy, 67,000 in Spain, 70,000 in the UK and 44,000 in Switzerland.

**Recommended general fix (code, lead's call; not done here):** in `pipeline/origin.py`, take the Romani leaves of an
origin's mix from the origin's census/self-identification layer, i.e. before `overlay:minorities`. Equivalently,
scale them down by census ÷ cited for origins whose Roma come from a CoE row. Then one rule covers every
destination, and the per-pair overrides in `roma_overrides.csv` become unnecessary. Until then, adopt the TUR, UKR,
MDA, ALB and RUS rows only together with that fix or with overrides for the main destinations above.

## 6. Americas (low confidence; conservative end)

| Country | Leaf | Map | Cited | Source | Placement |
|---|---|---:|---:|---|---|
| BRA | gitano (Calon) | 0 | 350,000 | Conservative end: ~500,000 ("more than half a million", Fiocruz/ICICT "Saúde dos Povos Ciganos"; UN Special Rapporteur on minority issues, Brazil mission 2016), against the government (SEPPIR 2013) figure of 800,000. No census count; IBGE MUNIC 2011 found camps in 291 municipalities of 21 states. Calon 70% / Rom and Sinti 30% is a judgement | 19 states by judgement: Bahia, Minas Gerais 14% each, Goiás, São Paulo 8% … Paraíba (Sousa) 6% |
| BRA | roma (Rom, Sinti) | 0 | 150,000 | same | São Paulo 40%, Rio de Janeiro 20%, Minas Gerais 8% … (10 states) |
| ARG | roma (Rrom, Ludar) | 319 | 210,000 | ~300,000 community estimate (La Nación, 8 Apr 2023; unattributed). No census question. Rrom/Ludar 70%, Caló 30% by judgement | Greater Buenos Aires ~65%, Córdoba, Santa Fe, Mendoza … (12 provinces) |
| ARG | gitano (Caló) | 954 | 90,000 | same | CABA 30%, Buenos Aires 40% … (8) |
| MEX | roma | 0 | 15,850 | INEGI 2000, as reported by Inter Press Service (2010) | 14 cities by judgement (Mexico City 35%) |
| USA | roma | 3,997 | 16,258 | 2020 Census DHC-A detailed group "Roma" (official). The community figure of ~1,000,000 is not used | 22 metros by judgement (Los Angeles, New York, Chicago, Texas, Pacific Northwest …) |
| CAN | roma | 502 | 6,545 | Statistics Canada, Census 2021 ethnic origin "Roma" (single + multiple) | Toronto 50%, Montreal 15%, Vancouver 10%, Hamilton 7% … (9 metros); medium |

Reported only (no rows):

- **COL**: map 2,825. The 2018 census counted 2,649 Rrom (the 2005 census, 4,858). PROROM's community estimate is
  8,000. The map already matches the census.
- **CHL**: map 572. There is no census question and I found no citable estimate.
- **URY, VEN, ECU, PER**: small (about 400-1,700 on the map, or community figures near 1,000). Left as is.

The ARG figure is one unattributed community number, and BRA is half a government estimate that is widely called
inflated. Both are large (5,000 and 3,000 dots). If the owner wants to be strict about "citable", drop the ARG rows
and keep BRA.

## Summary

- 433 rows give 23 European/Caucasus/Turkey/Russia countries and 5 American countries a cited Roma total, placed by
  census regional distributions where published: CZE, UKR, MDA, POL, RUS, LVA, HRV, BIH (canton totals), MNE
  (approximate). Elsewhere placement is by judgement on known communities: Konik, Tuzla/Sarajevo/Zenica, Međimurje,
  Prekmurje, Małopolska, Otaci/Soroca, Transcarpathia, Ústí/Ostrava, Thrace/İstanbul/İzmir, Hatay. The map's
  Roma in Europe, Turkey, Russia and the Caucasus rise by about 3.0 million, more than two thirds of it in TUR
  (+1.3M Roma, +110k Dom) and RUS (+615k). The Americas add about 0.8 million, mostly BRA (500k) and ARG (300k).
- The countries that already had rows are consistent with the rule; SVK and PRT keep newer official figures.
- DEU and AUT are high because migrants take CoE-level origin shares. Proposed fix: 19 overrides using the origin
  census share (DEU ~295k → ~205k, inside the 170-300k range; AUT 72k → 35k via the new floor row).
- Before building, decide the general origin-share rule (section 5). Otherwise the new TUR/UKR/MDA/ALB/RUS totals
  add about 260,000 undocumented Roma among their emigrants abroad.
- Not verified online (CoE site blocked): MDA, BLR, ALB, MNE, POL, TUR, RUS and GBR averages, which come from the
  owner's table. The EC quotes AUT 25,000 and NLD 37,500. TUR (0.5-5M) and MDA (14k-200k) have very wide CoE ranges;
  TUR's notes used 1.5% on purpose. Those two are the owner's call.
