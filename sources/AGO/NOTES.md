# Angola (AGO) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the CIA-based targets of audit 3 (audit 5, 1 Dec 2026). Shares sum to 1 and
do not list `unk.foreign_unspecified`, so no UN DESA migrants are added (the census counts everyone).

## What changed (audit 5)

- **Source:** the 2024 census (INE, Resultados Definitivos, Nov 2025) asked mother tongue for the first time
  (population aged 2+, 34,492,888). There is no ethnic question, so ethnic shares are African mother tongues
  scaled to 97% of the population: Portuguese mother-tongue speakers (45.5%) are spread pro rata over the
  African-language groups (an approximation: they are concentrated in Luanda and other cities).
- Language -> group: Umbundu -> Ovimbundu; Kimbundu -> Mbundu; Cokwe -> Chokwe; Kikongo and Lingala -> Kongo;
  Ifyoti (Fiote, Cabinda) -> Yombe/Vili (75/25, approximate); Olunyaneka + Muhumbi -> Nyaneka-Humbe (was 0 on
  the map); Oxikwanyama -> Ovambo; Nganguela -> Ngangela; Luvale -> Luvale; Khoisan -> San; 'other languages'
  (0.6%) -> Kuvale/Lunda/Herero (50/30/20, judgement).
- Ngangela falls from 11.2% to 3.7% (the CIA 'other 22%' had been handed mostly to Ngangela); Chokwe rises to
  12.4%, Nyaneka-Humbe appears at 8.9%, Ovambo 5.2%.
- Mestiço 2% and European (Portuguese) 1% are kept from the CIA (undated). Audit 5 suggested Portuguese ~0.4%
  (100-150k residents) but no count was found to verify it: deferred.

## Cross-check: Afrobarometer (adult citizens, household within-country weights)

Computed from the merged data sets (R9 2022 Q84A, R10 2024 Q83A; 1,200 respondents each), raw shares with
non-response included: Ovimbundu 29.6 / 27.9, Bakongo 17.7 / 17.9, Mbundu 12.5 / 12.9 (+ 'Luanda' 2.4 and
'Malanjinho' 0.7 in R9), Chokwe 8.3 / 10.0, Nyaneka-Humbe 5.3 / 6.2, Kwanyama 3.8 / 2.1, Ngangela 3.8 / 1.3,
Mucubal 0.9 / 0.5; 'national identity only', 'don't know' and refusals 12.7 / 20.7. Renormalised to answers,
Kongo is 21-23% against 14.7% here (Kongo + Yombe + Vili); the census is preferred (brief), range noted.

Confidence: medium (census language, not ethnicity).

## Sources

- INE Angola, RGPH 2024, Resultados Definitivos (Nov 2025), mother tongue table:
  https://www.ine.gov.ao/publicacoes/detalhes/NDc0MTE= (as reproduced on Wikipedia 'Languages of Angola',
  which cites it).
- Afrobarometer merged data, rounds 9 and 10: https://www.afrobarometer.org/data/merged-data/
- CIA World Factbook, Angola (mestiço, European).

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| bnt.ovimbundu | 37.00 | bnt.ovimbundu | 30.65 |
| bnt.mbundu | 25.00 | bnt.mbundu | 19.43 |
| bnt.kongo | 13.00 | bnt.kongo | 12.70 |
| bnt.ngangela | 11.18 | bnt.chokwe | 12.37 |
| bnt.chokwe | 4.40 | bnt.nyaneka | 8.91 |
| bnt.lunda | 2.94 | bnt.ovambo | 5.23 |
| mix.mestico_ago | 2.00 | bnt.ngangela | 3.65 |
| bnt.ovambo | 1.86 | mix.mestico_ago | 2.00 |
| seu.portuguese | 1.00 | bnt.yombe | 1.53 |
| bnt.yombe | 0.98 | seu.portuguese | 1.00 |
