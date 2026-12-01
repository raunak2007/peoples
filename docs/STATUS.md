# Status

1 December 2026. Milestones are those of brief section 10. Numbers come from
`docs/reports/validation.md` (regenerate with `python -m pipeline.validate`).

## Summary

The whole pipeline runs end to end. Every inhabited country has dots: 242 countries,
81.95 million dots, 8.19 billion people on the WorldPop 2025 grid. Counted people equal grid
people to within 0.02%, and dots × 100 equal counted people. The tiled map is one 0.96 GB PMTiles
file. The web app has every interface feature in section 8. Nothing has been published publicly,
because public release is the owner's decision (brief section 1).

| Source kind | Countries | Share of world population |
|---|---:|---:|
| Census or register adapter | 49 | 63.5% |
| Census national totals + model | 7 | 1.9% |
| Tier 4 world model only | 186 | 34.6% |

By tier: 1 = 9.5%, 2 = 27.0%, 3 = 27.0%, 4 = 36.5%.

## Milestones

| # | Milestone | State | Notes |
|---|---|---|---|
| 0 | Verify and scaffold | Done | `docs/MILESTONE_0.md`. The owner has not formally approved L1/L2, contested placements or the palette; the defaults are used. |
| 1 | One country end to end | Done (UK) | England, Wales, Scotland, Northern Ireland at OA / Data Zone. Group shares match the censuses; the legend, labels and source panel work in the browser. UK chosen over Canada (D-007). |
| 2 | Coarse world | Done | Tier 4 model (GREG homelands × EPR 2021 shares × grid, D-018) for every country; 2,100 L3 and 180 L4 groups seeded. L1 world totals pass a sanity check (East Asian 1.58 B, Indo-Aryan 1.51 B, …). |
| 3 | Ten largest countries | 8 of 10 | Adapters: India (sub-district mother tongue + Scheduled Tribes), China (province + homelands), USA (tract), Pakistan (tehsil), Brazil (census sector), Russia (federal subject), Mexico (municipality); Indonesia and Bangladesh stay modelled (IPUMS licence pending; BBS unreachable); Nigeria is modelled from EPR (DHS needs registration in the owner's name). |
| 4 | Remaining Tier 1 + IPUMS batch | Tier 1 done; IPUMS not started | UK, Canada, Australia, New Zealand, South Africa, Ireland, Singapore built. The generic IPUMS adapter waits for owner decision 2 (registration and terms). |
| 5 | Proxy countries | Done for 20 | Japan, 13 Western European countries, Gulf states (Saudi Arabia, Kuwait, Bahrain at region; Oman, Qatar, UAE as national totals), Taiwan, Israel, Malaysia. Korea and Greece blocked. Origin mixes come from each origin country's own build (`pipeline/origin.py`) with cited diaspora overrides (Nikkei, Indo-Dutch). |
| 6 | Interface | Done; owner review pending | Legend tree with counts and toggles, search (name, endonym, alt names), dot-ratio readout, source panel, quality overlay, drill-down recolouring by cluster or group, URL state, methodology page, mobile bottom sheet, place labels. |
| 7 | Long tail and release | Partly | 11 Eastern European countries, Ethiopia, Vietnam, Colombia and others added; Kenya, Uganda, Malawi and Sierra Leone get census national totals. Licence audit is in `SOURCES.md` and each `source.yaml`. **Public release not done: needs the owner.** |

## Checks (brief section 11)

- Conservation per unit, country and world: passes (one country was off by 0.5%, a bookkeeping issue fixed in the build).
- National shares: every adapter's group totals are within 1 percentage point of its source, except where a NOTES.md explains why: Canada's multiple responses, US European ancestries (between "alone" and "in combination"), Hungary and Poland double identities, Ethiopia's regional growth since 2007.
- Shares against EPR, for the owner's review: `docs/reports/validation.md` lists the pairs differing by more than 5 points.
- Tile integrity: tippecanoe fails the build on any oversized tile (D-012), and no build failed. Thinning keeps every L1's share within 0.61 points at z6/z8/z10 (limit 1).
- Draw order: dots are shuffled per country (D-017).
- Fixed viewpoints: 31 cities and 10 regions, `node scripts/viewpoints.mjs` → `data/viewpoints/<date>/`.
- Tests: `python -m pytest`, covering taxonomy, palette, crosswalk validation, conservation, byte-identical rebuilds, dots inside their units and group-blind thinning.

## Decisions waiting for the owner

These are unchanged from milestone 0 unless noted; defaults are in use.

1. ~~Licence~~: **decided: non-commercial**, CC BY-NC-SA 4.0 for the data (D-027). GREG and the national sources that state no licence still need confirmation before release.
2. ~~IPUMS registration~~: **done** (D-028, D-030). The DHS project request (24 African countries, survey + GPS) and the IPUMS International registration are submitted and **pending review**. When they are approved: download, aggregate to regions and build adapters. IPUMS would upgrade Indonesia, the Philippines, Vietnam (district), Ethiopia (woreda) and Uganda; DHS would upgrade Nigeria and other modelled African countries.
3. **China provincial yearbooks** (print purchase), for county-level placement instead of province plus homelands.
4. **Approve L1/L2/contested placements and the palette.** The taxonomy agents raised further cases: Haratin, Dogon, Siddi, Parsis, Mennonites, Pacific mixed peoples, eastern Brazil's peoples.
5. **Russia "not stated" (11%):** shown as Unknown (default).
6. **The 16 rule changes** in MILESTONE_0 section 4: the defaults are applied.
7. **Manual downloads or credentials** that would unlock blocked countries: Korea, Bangladesh, Peru, Ecuador, Guatemala, Bolivia, Serbia, Lithuania, Belarus, Azerbaijan, Albania, Uzbekistan, Greece, Statbel (Belgium communes), Stats NZ (API key), Nigeria (DHS registration).
8. **Hosting and release:** an object-storage bucket with range requests (e.g. Cloudflare R2) and a domain; then publish.

## Known weaknesses worth fixing next

- **Modelled countries (35% of people)** rest on a 1960s homeland map. Biggest gains by population × quality: Nigeria (DHS 2023-24 with 307 groups, needs registration), Indonesia and the Philippines (IPUMS), Bangladesh (BBS), Iran and Turkey (non-state estimates), Egypt, DR Congo.
- **Gulf states:** the UAE and Qatar publish no nationality split, so 85% of their dots are grey "not stated".
- **National-origin answers in diaspora censuses** ("Indian", "Nigerian", "African unspecified") stay as unspecified leaves (rule 8). Cited diaspora overrides could split them.
- **Leaves agents asked for** but not yet added: Mishar and Nagaibak Tatars, Andic/Tsezic peoples, Siddi, Poumai Naga, more US tribes over 2,000 people, Malaysian Bumiputera groups, Boyko/Hutsul.
- **Rebuild order:** proxy countries' crosswalks embed origin mixes, so regenerate them after origin countries change (`python3 sources/<ISO3>/adapter.py crosswalk`).
