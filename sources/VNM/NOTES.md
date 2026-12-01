# Vietnam (VNM) notes

## Source
- GSO, *Completed Results of the 2019 Population and Housing Census* (842-page PDF), fetched
  from nso.gov.vn (first attempt reset, second worked).
- Table 2 (pp. ~43-400) gives 54 groups + foreigners + not determined, by urban/rural and sex,
  for the country, 6 regions and 63 provinces. `parse_table2.py` extracts it from
  `pdftotext -layout` text. Labels that wrap to their own line (region names, page breaks)
  are joined to the next numbers line. Checks: total = male + female = urban + rural on every
  row; groups sum to each province's total; provinces sum to the national 96,208,984.
- Only Table 1 (total population) goes to district; ethnic detail stops at province. The
  IPUMS 2019 sample (district) was not used (registration, no redistribution).

## Boundaries
- 63 pre-2025 provinces (merged to 34 on 1 July 2025; HDX's current COD already shows 34).
- geoBoundaries VNM ADM1 (Wikipedia 2008) is misaligned with the 2020 OCHA districts (e.g.
  Hiệp Hòa, Tứ Sơn and Văn Giang fall mostly in its Hà Nội). The adapter therefore dissolves
  geoBoundaries **ADM2** (708 districts, OCHA/Government of Viet Nam 2020) into provinces.
  A district's province is the one whose census Table 1 district list contains its name
  (diacritics folded); for names found in several provinces the overlap with ADM1 decides;
  unlisted names (mostly urban quận, whose Table 1 labels did not parse) take the ADM1
  province they overlap most. Counts are in `meta.district_assignment`.

## Crosswalk choices
- Kinh -> `msea.viet`; Thái -> `msea.tai_dam`; Hoa -> `eas.han.unspecified`; Ngái -> `eas.han.hakka`.
- Chamic peoples have leaves: Gia Rai -> `aun.jarai`, Ê Đê -> `aun.rade`, Chăm -> `aun.cham`,
  Raglay -> `aun.raglai`, Chu Ru -> `aun.churu`.
- Lô Lô -> `tbu.yi`; Hà Nhì -> `tbu.hani.hani`; Lự -> `msea.dai.tai_lue`; Pu Péo -> `msea.other`;
  Ơ Đu and Rơ Măm -> `msea.other_austroasiatic` (all named in those leaves' alt names).
- Foreigners (3,553) -> `unk.foreign_unspecified`; not determined (349) -> `unk.no_response`.
