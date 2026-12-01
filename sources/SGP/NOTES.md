# Singapore (SGP) — notes

**Source.** Census of Population 2020 (data.gov.sg): resident population by planning
area/subzone and ethnic group (Chinese, Malays, Indians, Others), plus national tables of
detailed groups for each (dialect groups for Chinese; Malay/Javanese/Boyanese; Tamil/Malayalee/
Hindi/Sikh; Filipino/Caucasian/Eurasian/Burmese/Arab/Thai/Others). Detailed groups are split per
subzone with national shares (two-level, D-011); the subzone sets the CMIO total.

**Mapping notes.** Sikh → `sas.punjabi` (brief section 5). Other Indians → `sas.indian_unspecified`.
Other Malays → `aun.other_malayic` (low). Caucasian → `nwe.european_unspecified`. Others → `unk.other_unspecified`.

**Non-residents.** The census covers residents only (4.04 M). The grid holds 5.85 M; the ~1.8 M
non-residents (work permit, domestic workers, pass holders) have no area or nationality data,
so each planning area's resident mix is scaled to the grid (rescale_group = planning area, ratio
p50 1.43). Worker dormitory subzones with no residents get no dots. This overstates Chinese and
understates South Asian and Southeast Asian workers.

**Check.** Hokkien 29.15 vs 29.19, Malay 9.24 vs 9.16, Tamil 4.91 vs 4.91 (build vs census). Subzone counts are rounded to 10.
