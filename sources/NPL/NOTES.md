# Nepal (NPL) — notes

**Since 4 Dec 2026 an adapter** (`adapter.py`, Tier 2a) replaces the national-targets model:
castes/ethnicities and mother tongues are counted for each of the 753 local levels (palikas) of the
2021 census instead of national shares over GREG homelands.

## Sources

- **NSO census results API** (`censusapi.cbs.gov.np/api/v1/population/{caste,mother-tongue}`, the
  data behind censusresults.nsonepal.gov.np): for every district and every local level, the ten
  largest castes/ethnicities and the ten largest mother tongues with exact counts (by sex). Saved as
  `data/raw/npl/fine/nphc2021_api_caste_mt_religion_local.jsonl.gz` (2,490 answers). Names of the
  local levels: the site's JS bundle (`nphc2021_locations.json`).
- **Nepal Statistical Year Book 2023** (NSO), Table 1.5 (142 castes/ethnicities + foreigner, others,
  not stated, by province) and Table 1.6 (124 mother tongues by province), parsed from the PDF's
  text (`data/raw/npl/yb/`). The same tables that `national_targets.csv` cites; their Nepal column
  sums to 29,164,578.
- **Boundaries**: geoBoundaries NPL ADM3 (Open Knowledge Nepal 2020, CC BY 4.0), 777 polygons.

## The 0.8% gap (investigated)

The local levels sum to 28,925,480, the districts (and Nepal) to 29,164,578: 239,098 fewer. Every
district is short (Kathmandu −47,032 or 2.3%, Kaski −10,517, Chitwan −8,582, Lalitpur −8,356; Manang
−13%, Mustang −22%), and the gap is 83% men (197,756 men, 41,342 women). That is the institutional
population (army and police barracks, hostels, monasteries, prisons), which the NSO counts in the
district but in no local level. The adapter keeps it as one more row of each district's IPF (its
composition is the district's pool) and then spreads it over the district's palikas by population;
the grid rescales each unit anyway.

## Completing the top-10 lists

The ten largest categories cover 87.6% of the people of a palika on average (castes). For each
dimension (caste, mother tongue):

1. **District.** Categories in the district's top 10 are exact. Every other category gets at least
   what the district's palikas list in their own top 10; the district's remaining people are shared
   over the categories outside its top 10 by IPF, with the province table minus the districts' known
   counts as column margins.
2. **Palika.** For each category, the district count minus what the palikas list is the pool; pools go
   to the palikas' remainders (and the institutional row) by IPF, a category only to palikas that do
   not list it. The IPF ends on the columns: national category totals match Table 1.5 within 1%
   (except "Others": +67%, local answers have more than the year book), and a palika's total is off by
   0.6% in the median (2.1% at p95), where its remainder could not be filled by the allowed categories.

## Mapping (`crosswalk.csv`, as in `national_targets.csv`)

- Ethnic groups → their leaf (Rai sub-groups → `tbu.rai`, Ranatharu → `dsa.tharu`, Pun → Magar,
  Pahari and Phree → Newar, Bhote → `tbu.bhutia`, high-Himalayan groups → `tbu.other_tibetic`,
  Ghale/Hayu/Kusunda/Bankariya/Nurang → `tbu.other_himalayan`, Meche → Bodo, Koche → Koch, …).
- **Hill castes and hill Dalits** (Kshetri, Brahman-Hill, Thakuri, Sanyasi, Bishwokarma, Pariyar,
  Mijar, Gaine, Badi): `sas.doteli` up to the palika's Doteli-cluster speakers (Doteli, Baitadeli,
  Achhami, Bajhangi, Bajureli, Darchuleli, Dadeldhuri), the rest `sas.nepali`.
- **Madhesi pool** (60 categories incl. Musalman, Yadav, Teli, Tarai Brahman …; 7,746,301): split by
  the palika's own Tarai mother tongues (Maithili, Bhojpuri, Bajjika, Avadhi, Urdu + Musalman,
  Magahi, Hindi, Angika); 15 people fell back to the district mix.
- Foreigner → `unk.foreign_unspecified` (resolved by the UN DESA stock with the NPL overrides);
  Others and Not stated → `unk.no_response`.

**New leaves: none needed.** Every census category maps to an existing leaf or to one of the two
pools above. The earlier rejections stand (Rana Tharu, Bantawa, Chamling, Kulung, Ghale, Khawas,
Pahari: below the 50,000 / 0.5% threshold or taxonomy choices), so no
`taxonomy/proposed/nepal_new_leaves.csv` was written.

## Units

753 API local levels → 777 polygons by name within the district: exact (after removing
Gaunpalika/Municipality/Metropolitan suffixes, including the census's spelling "Metropolitian"),
then `ALIAS` for 28 palikas renamed since 2020 or spelt too differently (Dalome → Lo Ghekar
Damodarkunda, Parbati Kunda → Aamachhodingmo, Belhi Chapena → Rajgadh, Duikholi → Pariwartan,
Sukidaha → Sunil Smriti, Suwarnabati → Gangadev, Kumakhmalika → Kumakh, Dhorchaur → Siddha Kumakh,
Mahakali → Dodhara Chandani, …; geoBoundaries' "Tarakeshwor" is Kathmandu's, Nuwakot's is
"Tarkeshwar"), then difflib ≥ 0.7 among the polygons near the district's unambiguous matches
(checked by hand). Saipal (Bajhang) has no polygon (Bungal's includes it) and is merged with Bungal.
Parks, reserves, the second parts of two split palikas and Pandav Gupha join the nearest claimed
polygon. 752 units, rescale group = district.

## Checks (build 4 Dec 2026)

- National totals against the previous (national targets) build: all ethnic leaves within ±1.5%
  (grid distribution between districts) except Thakali −4.6% and `tbu.other_tibetic` −2.7%; the
  language-split leaves move with the local languages: Urdu +5.3%, Magahi +1.7%, Hindi +37% (Madhesi
  castes in hill towns, where Hindi is the main Tarai language spoken), Angika −33% (eastern Tarai
  Madhesi castes speak mostly Maithili). Tibetan −74% (16.8k → 4.4k): see source.yaml.
- Kathmandu valley, Newar share of the palika: Bhaktapur 73.4%, Lalitpur 36.7%, Madhyapur Thimi
  31.6%, Kirtipur 30.8%, Kathmandu 24.5%, Kageshwori Manahara 8.7%; Tamang: Shankharapur 35.5%,
  Gokarneshwor 29.0%, Dakshinkali 27.3%.
- Elsewhere: Khumbu Pasanglhamu 58% Sherpa; Birgunj 83% Bhojpuri; Janakpurdham 84% Maithili;
  Dhangadhi 34% Tharu, 25% Doteli; Pokhara 15% Gurung.
- Dissimilarity across palikas: Doteli 0.93, Limbu 0.84, Maithili 0.82, Sherpa 0.78, Tharu 0.71,
  Tamang 0.66, Newar 0.59, Magar 0.55 (0 before inside each homeland polygon).
- The Kathmandu-valley relocation overlays now move 18k Tamang only (437k Nepali, 218k Tamang, 37k
  Gurung … before): the census already puts them there.

## History: national targets (Audit 5, 1 Dec 2026)

`national_targets.csv` (still the model fallback) gives the same mapping nationally: Year Book 2023
Tables 1.5 and 1.6, ethnic groups to their leaf, hill castes to Nepali minus the Doteli cluster, the
Madhesi pool split by national Tarai mother tongues, Foreigner from the UN DESA stock.
