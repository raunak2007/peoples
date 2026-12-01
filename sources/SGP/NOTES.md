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


## Audit 5 (1 Dec 2026): crosswalk change

`Indians|OtherIndians` (105,925 residents) was `sas.indian_unspecified`, which India's whole mix
resolved into Hindi, Tamil, Malayali, Punjabi (already counted by the census) and Adivasi leaves. It is
now split over India's other scheduled languages by their 2011 census speakers (Bengali 97.2M, Marathi
83.0M, Telugu 81.1M, Gujarati 55.5M, Urdu 50.8M, Kannada 43.7M, Odia 37.5M, Sindhi 2.8M, Konkani 2.3M;
Census of India 2011, Statement 4). Low confidence: Singapore's Sindhi and Gujarati communities are
probably larger than this. Non-residents are still drawn with the resident mix (adapter code; request
in taxonomy/proposed/east_se_asia_pacific_notes.md).
