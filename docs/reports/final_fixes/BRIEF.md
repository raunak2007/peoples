# Final fixes: placement, regional identities, remaining migrant mixes

Repo /home/user/worlddots (World Ancestry Dots: 1 dot = 100 people by ethnic group). Read
docs/known_issues.md, DECISIONS.md (D-038..D-043), docs/reports/final_check.md, and the deferred
rows (action = deferred) in docs/reports/audit_5/*_resolution.csv plus taxonomy/proposed/*_notes.md.
Current map values: docs/compositions.csv and data/stats/<ISO3>.json ("people": leaf -> people).
Group ids: taxonomy/groups.yaml (a leaf = an id no node names as parent; use leaves only).
Region names: geoBoundaries gbOpen ADM1 `shapeName`, exactly (files are cached in data/raw/adm1/,
data/raw/<iso3>/ or data/raw/displacement/; otherwise fetch
https://www.geoboundaries.org/api/current/gbOpen/<ISO3>/ADM1/ with a normal User-Agent and read gjDownloadURL).
Do not edit code; do not run builds. Write only the files your task names.

## Overlay formats (UTF-8 CSV with header)

convert: `iso3,place_type,place_name,lon,lat,radius_km,from_group,to_mix,share_of_from,source,url,year,confidence,note`
 - Inside the place, `share_of_from` (0–1) of `from_group`'s people become `to_mix`
   (`leaf:weight|leaf:weight`, weights normalised). `from_group` `*` = everyone in the place
   (the place then has exactly the cited mix). place_type `admin1` (place_name = ADM1 shapeName; several names
   separated by |) or `point` (lon, lat, radius_km). Unit totals don't change.
 - Use for regional identities and whole-region compositions, e.g. Okinawa: from eas.japanese
   share 0.9 to eas.ryukyuan; Catalonia: from seu.spanish share x to seu.catalan; Guangdong: from
   eas.han.unspecified share 0.55 to eas.han.cantonese etc.; Azad Kashmir: from * share 1.0 to the
   region's cited mix.
relocate: `iso3,group_id,place_type,place_name,lon,lat,radius_km,share_of_group_in_place,donors,source,url,year,confidence,note`
 - The group's national total is kept; `share_of_group_in_place` of it is moved into each place,
   swapped with `donors` there (`leaf|leaf`, or empty = everyone else). Shares need not sum to 1.
 - Use where a group is spread nationwide but lives in specific regions (Druze in As-Suwayda,
   Alawites in Latakia/Tartus, Betawi in Jakarta, Rakhine in Rakhine State …).

Cite every row (census/statistics office > peer-reviewed/major surveys > community estimates;
no Joshua Project/Ethnologue population figures; Wikipedia only where it cites a census).
Prefer conservative figures; mark confidence. Report rows you could not source.
