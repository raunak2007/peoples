# Croatia (HRV) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2021 (DZS). Croatian census counts all residents, so Bosnia-born Croats no longer appear as Bosniaks/Serbs (UN stock is not added when targets exist). Non-ethnic answers (2.2%) -> `unk.no_response`.

Confidence: high.

## Sources

- DZS Croatia, Census 2021, population by ethnicity, as tabulated in Wikipedia '2021 Croatian census'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| eeu.croat | 82.15 | eeu.croat | 91.63 |
| eeu.serb | 8.01 | eeu.serb | 3.20 |
| eeu.bosniak | 5.70 | unk.no_response | 2.17 |
| nwe.german_people | 0.75 | eeu.bosniak | 0.62 |
| eeu.ukrainian | 0.55 | eeu.roma | 0.46 |
| eeu.roma | 0.47 | seu.albanian_people | 0.36 |

## Census adapter (city detail, 4 Dec 2026)

`adapter.py` replaces the Tier 4 model. `national_targets.csv` is no longer read (same census, now by
municipality); kept for reference.
- **Source:** DZS "Stanovništvo po gradovima/općinama" table 1: 22 ethnicities + Jews + six
  non-ethnic answers (other, regional, declared religion, not classified, not declared, unknown ->
  `unk.no_response`, as before), for 555 towns/municipalities and Zagreb's 17 city districts (the
  city itself has no row: its counts are the sum of its districts). Names matched to GISCO LAU 2024
  after normalising dashes and case; Otok, Privlaka, Sveta Nedelja (two each) by closest population.
- **Zagreb:** one counting unit; its 17 gradske četvrti (polygons: data.zagreb.hr "Gradske
  četvrti", RPJ_GC, EPSG:3765, 2025) place each group by its own census distribution with
  `refine_fine` after the overlays. Every other municipality is its own single fine unit (needed so
  that border cells of a neighbouring municipality do not carry only a Zagreb label). The Roma
  overlay's expected Zagreb additions (~2,900) are removed from the other groups' weights in
  proportion to census Roma (`anticipate_roma`).

### Verification (build 4 Dec 2026)
- Final totals vs the model build: Croats +1.5%, Serbs -4.8%, Bosniaks 0.0%, Roma 0.0% (overlay
  target 35,000), Italians +14%, Albanians +15%, Czechs +15%, Slovaks +14%, Slovenes -43%,
  Russians -31%, Macedonians -39%, Germans -88%, Austrians -90%. Each is now census x (1 + local
  non-answer share); the model's GREG homelands and non-answer spread had given Germans 25,500
  (census 3,034) and Slovenes 14,300 (census 10,315 before resolve). The second-generation overlay
  also stops applying the UN DESA stock as a floor (census adapter): 76,400 people added in the model
  build (Bosnia- and Serbia-born, already in the census), now 25,600 (Ukraine-born, post-census).
- Zagreb, D across 17 districts, counts after overlays (census): Serbs 0.18 (0.17), Bosniaks 0.19
  (0.19), Roma 0.54 (0.54), Albanians 0.13 (0.13), Macedonians 0.17 (0.16). Roma 3.7% in
  Peščenica-Žitnjak (census 1.7%; the overlay doubles Roma), 1.8% in Sesvete, 0.1% in the centre.
- Build 33 s (was 8 s), peak RSS about 1.4 GB.
