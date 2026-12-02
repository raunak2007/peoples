# Regrouping audit: same people under one parent

Proposal of 2 Dec 2026, written against `taxonomy/groups.yaml` as it stood that afternoon (2,624 nodes, 2,426 leaves,
including the merged `final2_*` leaves) and populations from `site/meta.json`. Nothing in the repo was edited apart from
the three `regroup_*` files.

- `regroup_new_nodes.csv`: **65 new intermediate nodes**. 63 are L3 nodes under an existing L2; 2 are new L2s under `mix`.
  None has another new node as its parent, so the file order is already a valid dependency order.
- `regroup_moves.csv`: **301 rows**.
  - 281 rows change a leaf's parent. 256 leaves go from L3 to L4 under a new node, and 25 stay at L3 under another L2.
  - 57 rows rename a node: 37 of them also move the node, and 20 only rename it.
- No leaf id or gid changes, and no leaf becomes a parent.

## How to apply

- **Levels.** Each leaf that moves under a new L3 node becomes **L4**. Its `level` field must be recomputed. Its gid
  stays valid, because L3 and L4 share the range 1000–65535.
- **New L3 nodes.** They can go through `pipeline/taxonomy_merge.py` as staged nodes (level 3, parent = the existing L2).
- **The two new L2s** (`mix.pacific`, `mix.caribbean`) need gids in the L2 range (101–999). The merge tool only stages
  L3 and L4 nodes, so these two must be added by hand. They are part of the `mix` family, so `macro.yaml` does not change.
- **Prefixes.** Every new id uses the prefix of its family's L1, as `taxonomy_merge` requires. For example, the Afro-Colombian and
  Maroon nodes are `waf.*`, although their leaves keep their old `afd.*` ids.
- **Rebuild.** Dots carry only leaf gids, so a relabel and re-tiling are enough. Only two leaves change colour family or
  top-level group (see "Cross-family moves").

## Main changes

The groupings below are ordered by top-level group. The number of children is in brackets.

**European**
- **German** (3): German (renamed *German (Germany and diaspora)*), Pennsylvania Dutch, Mennonite (Low German).
- **French Canadian, Acadian and Cajun** (5): French Canadian, Québécois, Franco-Ontarian, Acadian, Cajun.
- **Finnish** (3): Finnish, Kven, Tornedalian.
- **White Latin American** (21): every *White <nationality>* leaf, plus *White Hispanic, origin not stated (US)*.
  - The leaves stay under Iberian and keep their nationality labels (D-041).
  - Iberian drops from 31 children to 11.
- **Russian** (3): Russian, Cossack, Pomor.
- **Rusyn and Lemko** (2).
- **Komi** (2): Komi-Zyrian (renamed from *Komi*), Komi-Permyak.
- **Bosniak and Muslim (nationality)** (2).
- **Romani** (4): Roma, Gitano, Sinti, Romanichal.
  - These sit inside the L2 *Romani, Dom and Lom peoples*.
  - Dom, Lom, Ashkali and Balkan Egyptians stay beside them in that L2.
- **Ashkenazi Jews**: not moved (owner rule).

**Middle Eastern and North African**
- **Syrian** (4), modelled on the existing Lebanese node:
  - *Syrian, Sunni or not stated*, renamed from *Syrian*;
  - Alawite (Syria);
  - Syrian Christian;
  - Ismaili (Syria).

**Iranian, Anatolian and Caucasian**
- **Turkish** (3): Turkish, Turkish Cypriot, Meskhetian Turk.
- **Iraqi and Syrian Turkmen** (2).
- **Lur** (2): Lur, Bakhtiari.
- **Circassian (Adyghe)** (5): Circassian (diaspora), Kabardian, Adyghe, Cherkess, Shapsug.
- **Karachay-Balkar** (2).
- **Chechen** (2): Chechen, Kist.
- **Georgian** (3): Georgian, Mingrelian, Svan. Laz stay outside.

**South Asian**
- **Tamil** (4), the owner's example:
  - Tamil, renamed *Tamil (India and diaspora)*;
  - Sri Lankan Tamil;
  - Malaiyaha Tamil;
  - Malbar (Tamil Réunionnais).
- **Bengali** (3): Bengali, Sylheti, Chittagonian.
- **Odia** (2): Odia, Sambalpuri.
- **Rajasthani** (6): *Rajasthani, dialect not stated*, Marwari, Mewari, Bagri, Harauti, Dhundhari.
- **Nepali (Khas)** (2): Nepali, Doteli.
- **Bhil** (3): Bhil, Bhilala, Patelia.

**Southeast Asian**
- **Javanese** (3): Javanese (which already holds the Javanese of Suriname), Osing, Tengger.
- **Visayan (Bisaya)** (15): *Bisaya, group not stated*, Cebuano, Hiligaynon, Waray, Boholano and ten other Visayan peoples.
- **Malay** (4): Malay, Bangka Malay, Belitung Malay, Tamiang Malay.
- **Batak peoples** (7).
- **Chin** (3): Chin, Bawm, Khumi.
- **Rakhine and Marma (Arakanese)** (2).
- **Lao and Isan** (2).

**African**
- West and Central African:
  - **Yoruba** (2): Yoruba, Ana-Ifè.
  - **Ga-Dangme** (2).
  - **Gbe (Ewe, Fon, Adja and related)** (8).
  - **Senufo** (2): Senufo, Minyanka.
  - **Malinke (Maninka and Mandinka)** (3): Maninka, Mandinka, Koyaka.
  - **Fula and Toucouleur** (2).
- Bantu:
  - **Banyarwanda** (3): Banyarwanda, Bafumbira, Banyamulenge.
  - **Nande and Konzo** (2).
  - **Chewa and Nyanja** (3): Chewa, Nyanja, Mang'anja.
  - **Nyakyusa-Ngonde** (2).
  - **Mambwe-Lungu** (2).
  - **Kongo** (4): Kongo, Yombe, Vili, Beembe.
  - **Beti-Pahuin (Fang, Beti, Bulu)** (3).
  - **Luba** (3): Luba-Kasai, Luba-Katanga, Lulua.
  - **Tetela-Kusu** (2).
  - **Ovambo** (9): Ovambo and the eight communities of Namibia's 2023 census. `africa_notes.md` had already suggested this.
  - **Kavango** (4).
  - **Herero** (3): Herero, Himba, Kuvale.
- Nilotic and Saharan:
  - **Lugbara and Aringa** (2).
  - **Lendu and Ngiti** (2).
  - **Me'en and Bodi** (2).
  - **Maa-speaking (Maasai and related)** (4): Maasai, Samburu, Arusha, Il Chamus.
- Horn of Africa:
  - **Tigrayan and Tigrinya** (2). The leaves are renamed *Tigrayan (Ethiopia)* and *Tigrinya (Eritrea)*.
- Afro-descendants of the Americas (under `waf`):
  - **Afro-Colombian** (3): Afro-Colombian, Raizal, Palenquero.
  - **Maroon (Suriname and French Guiana)** (6): the five Maroon nations and *Maroon, nation not stated*.

**Indigenous American**
- **Maya** (31): Guatemala's 22 Maya communities, Mexico's Mayan-language peoples and *Maya, people not specified*.
  Mesoamerican drops from 68 children to 38.
- **Nahua** (3): Nahua (Mexico), Nahua-Pipil, Nahoa-Nicarao.
- **Tepehuán** (2): O'dam and O'dami. Both are renamed with Southern or Northern Tepehuán, because their names were nearly identical.
- **Emberá** (2): Emberá, Emberá Chamí.
- **Anishinaabe** (6): Ojibwe, Saulteaux, Oji-Cree, Algonquin, Potawatomi, Odawa.
- **O'odham** (2): Akimel and Tohono O'odham.
- **Pueblo** (2): Pueblo, Hopi.
- **Inuit** (2): Inuit (Canada and Greenland), Iñupiat. Yup'ik and Sugpiaq stay outside.
- **Quechua and Kichwa**: the existing L3 `ind.kichwa` is renamed.
  - It takes in Quechua (renamed *Quechua (Peru, Bolivia and other)*) and Inga, as L4 siblings of the Kichwa pueblos.
  - This is a workaround: a new *Quechua* L3 above Kichwa would put the pueblos at level 5, and levels stop at 4.

**Mestizo and mixed**
- Two new L2s for named mixed communities that sat in *not further specified*:
  - **Pacific mixed communities** (10): Demi, Part-European (Fiji), Part Tongan and the others. Their notes said they
    were "pending an L2 for mixed Pacific peoples".
  - **Caribbean mixed** (7): Dougla, Caymanian and the per-country *Mixed* leaves.
- Latin American mestizo/pardo is untouched, as the owner rule requires.

**Misplaced leaves (moves without a new node)**
- Five Malayic-speaking South Sumatran groups move from *Sumatran* to *Malayic*: Ogan, Rawas, Enim, Lembak and Serawai.
  Their alt names are "… Malay", and Palembang, Kerinci and Minangkabau already sit in Malayic.
- `afd.other` and `afd.unspecified` (Afro-descendant residuals of the Americas) move from *African American and Black Canadian*
  to `waf.nfs`. They came from the old afd "not further specified" level and cover more than African Americans.
- `aun.pacific_islander_unspecified` moves to *Polynesian*. See the next section.

**Renames only**
- Leaves that had the same name as their multi-child parent:
  - Greek, Albanian, Hungarian, Armenian and Oromo: renamed to the pattern "(… and diaspora)".
  - Egyptian → *Egyptian (Muslim or not stated)*.
  - Not stated → *No response*.
- Parent nodes:
  - L2 *Other Adivasi* → *Bhil and other Adivasi*. It had a leaf of the same name.
  - L2 *Munda* → *Munda-speaking peoples*. It had a leaf of the same name.
  - L2 *Other Cushitic* → *Sidama, Beja and other Cushitic*. The old name read like a leaf.
- Confusing names:
  - *Majhi* → *Majhi (Nepal and Bihar)*.
  - *Māori* → *Māori (New Zealand)*.
  - *Huizhou (Hui Chinese)* → *Huizhou*.
  - *Wu* → *Wu (other than Shanghainese)*.
  - Bassa, Basa and Basaa now carry their country.
  - *Mexican (mostly mestizo)* → *Mestizo (Mexico)*.
  - *White, Northern Ireland* → *White Northern Irish (identity not split)*.

## Cross-family moves

**Included, and flagged:**

1. **`sas.malbar` (Malbar, Tamil Réunionnais)** moves from *Indo-Aryan South Asian → Indo-Caribbean and indentured
   diaspora* to the new **Tamil** node under *Dravidian*.
   - The top-level group stays the same (South Asian), but the dot colour changes from the Indo-Aryan family to the Dravidian family.
   - `africa_notes.md` already proposed this.
2. **`aun.pacific_islander_unspecified` (Pacific Islander, unspecified, 131,775)** changes top-level group, from
   **Southeast Asian to Pacific**.
   - It sat in *Austronesian, not further specified*, so the legend showed unspecified Pacific Islanders under Southeast Asian.
     That is clearly wrong.
   - It moves to *Polynesian*, which macro.yaml already lists under Pacific. The family (Austronesian) and its colour do not change.
   - Its note says most are Polynesian or Micronesian.
   - Alternatives are `pma.nfs`, which changes the colour, or a new Pacific-level "not further specified" node, which needs a
     `macro.yaml` edit.

**Flagged, not included:**

- **Dom and Lom** sit in the European top-level group (`eeu.romani`), but the Dom live in the Middle East and the Lom in
  Armenia and the Caucasus. Both are marked CONTESTED in the data. They are left with the Romani peoples, but MENA (Dom) and
  Iranian/Caucasian (Lom) are arguable homes.
- **Indo-Caribbean, South African Indian and Indo-Mauritian** (sas) have large Tamil and Telugu shares, especially in South
  Africa and Mauritius. They stay as mixed-origin indentured diasporas; only Malbar is clearly Tamil.
- **`mix.mulatto_hti` (Mulatto, Haiti)** and **`mix.aruban`** sit under *Latin American mestizo and pardo*. Haiti and Aruba are
  not Hispanic, so *Caribbean mixed* fits as well. This is within the same family, but the owner treats Latin American
  mestizo as its own category, so I left it for the owner.
- **`eas.taiwanese` (Taiwanese, unspecified, 329k)** is mostly Han Taiwanese. It could become an L4 under Han
  (same family). It is a national-identity answer, so it stays at *East Asian, not further specified*.
- **Yoeme (Yaqui)** is under *First Nations and Native American*, but its close relatives, the **Yoreme (Mayo)**, are under
  *Mesoamerican*. Both are in the same family; moving Yoeme is optional.
- Left as they are: Brahui (with Baloch), Hazara (Mongolic), Chakma (Tibeto-Burman), Bhil and the other Indo-Aryan-speaking
  Adivasi (Dravidian and Adivasi), and Sri Lankan Moor (Dravidian). All are already marked CONTESTED with reasons; regrouping
  does not need them to move.

## Checklist items with no change, and why

- **Punjabi.** There is one leaf for India, Pakistan and the diaspora, and religion does not split it. Pahari-Pothwari
  (Mirpuri) is counted as Punjabi in Pakistan's census, but its 5.9M are mostly Azad Kashmir and the UK, where people identify as
  Kashmiri or Pahari. I did not nest it under Punjabi; that is a possible follow-up.
- **Kurd, Baloch, Pashtun, Uyghur, Korean, Hausa, Somali.** Each is already one leaf that covers all countries
  (Kurmanji, Sorani, Feyli, Chaoxianzu, Koryo-saram … are alt names).
  - Yazidi, Zaza and Shabak are already siblings under *Kurdish and related*. The Yazidi note says "not a Kurdish sub-group".
  - Yugur ("Yellow Uyghur") is a different people.
  - Benadiri and Somali Bantu are distinct from Somalis.
- **Mongol.** `tms.mongol` already holds Mongolia's yastan as L4s. Buryat and Kalmyk could join it as L4s, but in Russia
  they are separate nations, and the Mongolic L2 already groups them. I left them as they are.
- **Berbers.** The Amazigh L2 already groups them. Arab-speaking Haratin and Bidhan rightly stay in Maghrebi Arab.
- **Arabs by country.** Each country is one leaf under four regional Arab L2s. A single "Arab" parent over all of them would
  need the L2s to drop to L3, which levels and gid ranges do not allow. The only change is the Syrian node.
- **Jews.** No change: Ashkenazi under European, the others under MENA. Bukharan, Mountain and Georgian Jews could sit under
  Mizrahi, but I left them as they are.
- **Greeks and Cypriots.** Greek Cypriots are already under Greek, and Turkish Cypriots now go under Turkish.
  *Cypriot, unspecified* stays in *Southern European, not further specified*, because it spans both families.
- **Han sub-groups.** The Han sub-groups are already L4s, so the eight Mandarin leaves cannot get a "Mandarin" parent, and Hokkien,
  Hokchia and Foochow cannot get a "Min" parent, without a fifth level. Instead, Wu and Huizhou are renamed.
- **Chinese diaspora.** Peranakan, Chinese Malaysians and other diaspora answers map into the Han sub-group leaves
  (Hokkien, Cantonese …). There are no separate diaspora leaves to group.
- **Indians abroad.** These are already one L2 (*Indo-Caribbean and indentured diaspora*); only Malbar leaves it.
- **Polynesians.** Samoan, Tongan, Māori and Hawaiian are already siblings in *Polynesian*. The only changes are the Māori rename
  and the new *Pacific mixed* L2 for the "Part-X" communities.

## Calls I was unsure about

Each of the following is a separate block of rows and can be dropped on its own.

- **Self-identification sensitivity.** Each case below is a parent above two peoples who identify separately. Each keeps its own leaf:
  - **Lao and Isan**: Isan self-identify as Thai Isan.
  - **Tigrayan and Tigrinya**: their leaves say they are separate by self-identification.
  - **Batak peoples**: many Karo and Mandailing reject the Batak label, hence the plural name.
    Fallback: leave Karo and Mandailing outside the node.
  - **Senufo** with Minyanka.
  - **Bosniak** with Muslim (nationality).
- **Clusters rather than one people.** These follow the precedent of the existing Akan, Naga, Kalenjin and Mijikenda nodes:
  - Gbe, Maa-speaking, Maya, Visayan, Anishinaabe, Beti-Pahuin.
  - **Maya** includes the **Teenek (Huastec)**. They speak a Mayan language but are not usually called Maya. Fallback: leave
    Teenek outside.
- **German node** includes **Low German Mennonites**, whose ancestry is partly Dutch and Frisian. Earlier crosswalks sent them
  to German.
- **White Latin American node.** The owner set the leaves' place and labels (D-041) but not an L3. The node keeps both; drop it if
  the owner wants the nationalities as direct children of Iberian.
- **Pairs I did not group** (all within one family; each is a possible follow-up):
  - Kuki and Thadou: Thadou reject the Kuki label (rule 9 in the leaf's note).
  - Gurage and Silte: separate since 2001.
  - Sundanese and Baduy: Baduy has 0 people.
  - Moravian, Silesian, Kashubian and the other regional identities: they stay siblings of their nation, as the owner set them up (D-044 and D-045).
  - Serb and Bunjevac; Romanian and Moldovan; Finland Swede and Swedish: all contested.
  - Sri Lankan Chetty and Bharatha with Tamil: Tamil-origin, but they lobbied for their own census categories.
  - Zhuang, Nùng and Tày; Tripuri and Jamatia; Chakma and Tanchangya; Shona and Ndau; Tsonga, Tswa and Ronga.
  - Ndebele (Zimbabwe) and Ndebele (South Africa): the same name, but different peoples.

## Not expressible in these CSVs

- **`seu.latin_american`** (*Latin American of European descent*) is an L2 with no children and 0 people, left over after D-041.
  It should go to `retired.yaml`.
- **`eeu.other`** has the alt name **"Finnish Kale"**, which is Roma. That alt name should move to `eeu.roma` or `eeu.gitano` (crosswalk/alt-name fix).
- **Stale notes** to update after the merge:
  - `mena.syrian` ("Religion does not split the leaf").
  - `ind.quechua` and `ind.kichwa` (each says the other is separate).
  - `aun.mandailing` and `aun.karo` ("kept as its own L3": now L4).
  - `bnt.ovambo`, `bnt.kavango`, `bnt.herero`, `waf.ewe` and `nsa.maasai` ("… have their own leaves"), and the Ovambo/Kavango
    alt names that duplicate the new leaves (as `africa_notes.md` already says).
- **Pending multiracial proposal.** When `mix.multiracial` lands (`multiracial_new_leaves.csv`), the four UK leaves should move
  under it: *Mixed White and Black Caribbean*, *Mixed White and Asian*, *Mixed White and Black African* and *Mixed, unspecified
  (United Kingdom)*. Until then they stay in `mix.nfs`.
- **Single-child L2s.** Seven L2s have exactly one child, the same as before this proposal: Sámi, Basque, Korean, Aboriginal Australian, Torres Strait Islander,
  Métis and Ashkenazi Jewish. The legend collapses them, so nothing needs to change.

## Validation

A script checked both CSVs against the live `groups.yaml`, `retired.yaml`, `macro.yaml` and `meta.json`. It stopped with no errors:

- Every id in the moves exists. Every parent is an existing node or a new node listed earlier. No new id exists already or reuses a retired id.
- There are no cycles, and every node reaches an L1.
- Every new node has at least 2 children. The smallest have 2; the largest, Maya, has 31.
- No original leaf becomes a parent.
- The deepest node is at level 4, and every gid stays in the range for its new level.
- Every new id carries its family's L1 prefix.
- Only `sas.malbar` changes family, and only `aun.pacific_islander_unspecified` changes top-level group.
- No siblings share a name, and no leaf has the same name as its multi-child parent.
- No existing parent drops to 0 or 1 children.
