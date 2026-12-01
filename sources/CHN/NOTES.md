# China (CHN) notes

## Source
- NBS online *China Population Census Yearbook 2020*, table 1-4 (`A0104.xls`, 59 columns of
  sex x nationality): 31 provinces x (Han + 55 minorities + 未定族称人口 + 入籍). Fetched
  directly from stats.gov.cn (index page `lefte.htm` lists all 464 tables).
- Check in the adapter: each province's groups sum to its printed total. National sum
  1,409,778,724 (the census headline 1,411,778,724 adds ~2 M active-duty military not
  assigned to provinces).
- County data with 56 groups exist only in print provincial yearbooks (verification notes), so
  units are provinces and placement inside each province is modelled with GREG homelands
  (`model_regions`, D-020).
- The yearbook also has urban/town/rural splits (A0104a/b/c). Not used: no matching boundaries.

## Boundaries
geoBoundaries CHN ADM1 is traced from a Wikimedia SVG (max 393 vertices per province) and is
off by kilometres along province borders (in a test, dozens of counties straddled two of its
provinces 50/50). Instead the adapter dissolves geoBoundaries CHN **ADM3** (2,864
county-level polygons, OSM) by the Natural Earth 10m admin-1 province each county overlaps
most. Remaining low-overlap counties are coastal/island ones and two south Tibetan counties
whose OSM polygons extend over the Line of Actual Control; all are assigned to the right
province. Counties in Hong Kong/Macau/Taiwan are dropped.

## Crosswalk choices
- Han -> `eas.han.unspecified` (sub-groups not counted, brief section 5).
- Hani -> `tbu.hani.unspecified`, Dai -> `msea.dai.unspecified`, Mongol -> `tms.mongol.unspecified`,
  Tatar -> `tms.tatar.unspecified`: the official category spans several L4s with no split.
- 塔吉克族 (Tajik of China: Sarikoli/Wakhi) -> `iac.pamiri` (alt name "Tajik (China)").
- 京族 Jing -> `msea.viet`; 高山族 Gaoshan -> `aun.formosan_unspecified`; 景颇族 Jingpo -> `tbu.kachin`.
- 未定族称人口 (836,488 undetermined) -> `eas.unrecognised_chn`.
- 入籍 (16,595 naturalised foreigners) -> `unk.foreign_unspecified` (origin not tabulated).

## Build memory
The first build was OOM-killed at 9.4 GB RSS (160.6 M populated cells; `model_regions` keeps a
float64 copy of all cell coordinates while `fill_unlabelled` makes two more). `run()`
temporarily swaps `Cells.xy` for a float32 version (about 1 m precision; the coordinates
are only used for the bounding box and the nearest-labelled-cell fill) for the duration of
the `model_regions` call. A pipeline-level fix (float32 coordinates, or not holding `x, y`
across the function) would make this unnecessary.
