# South Korea (KOR)

Until Dec 2026 Korea was Tier 4 (homeland map: Korean, plus the UN DESA 2024 migrant stock spread over
urban cells by the second-generation overlay). Since uploads 1 (4 Dec 2026) it has an adapter on the
MOIS local foreign-resident survey 2024. See `docs/reports/city_detail/impl_uploads1.md`.

## Source

- MOIS 「지방자치단체 외국인주민 현황」 2024 (1 Nov 2024), KOSIS tables TX_11025_A001_A (status by
  시군구: 총인구; foreign residents = non-citizens (근로자, 결혼이민자, 유학생, 외국국적동포, 기타) +
  한국국적취득자 + 외국인주민자녀) and TX_11025_A002_A (non-citizens by 42 nationality categories).
  Owner uploads in `data/raw/kor/fine/`. KOSIS terms: free use with the source shown.
- Totals: population 51,805,547; foreign residents 2,583,626 (4.99%): non-citizens 2,042,744,
  naturalised 245,578, children 295,304.
- Boundaries: admdongkor ver20241231 행정동 (from SGIS, KOGL Type 1; corrections CC BY 4.0), dissolved
  to 시군구 / 일반구. SGIS uses 29 for Sejong, KOSIS 27 (remapped). The 35 MB geojson was deleted after
  dissolving; the cache `fine/geo/sgg_ver20241231.parquet` (1.7 MB) is what the adapter reads. To
  rebuild the cache, re-download the URL in `source.yaml` (sha256 there).

## Method (adapter.py)

- Units: 252, the finest row of each area (일반구 where they exist, else 시군구; Sejong one unit). Each
  시도 is a rescale group (D-014): the register's split inside the 시도 is kept (the 2025 grid has 44%
  fewer people than the register in Yeonsu-gu (Songdo) and 20% fewer in Siheung).
- Non-citizens: each nationality -> its ethnic mix via `pipeline.origin.origin_mix(ISO3, 'KOR')`,
  which applies the cited `taxonomy/diaspora_overrides.csv` KOR rows (Uzbek nationals 30.7% Korean,
  Kazakh 27%, Kyrgyz 24.9%, Russian 53.7%, US 45.5%, Canadian 55.8%, Chinese 70.6%). Fixed mappings:
  - 중국(한국계) (Joseonjok) -> `eas.korean_people`;
  - 러시아(한국계) (Koryo-saram) -> `eas.korean_people`;
  - 중국 -> `eas.han.unspecified` (the Korean-Chinese are already split out);
  - 러시아 -> Russia's own mix without its Korean share;
  - 대만 -> Taiwan's build (Hokkien, Hakka, mainlanders);
  - 기타 (unspecified) -> `unk.foreign_unspecified`.
- JUDGEMENT mixes for the regional 'other' categories (main nationalities in MOJ statistics outside
  the named ones):
  - Southeast Asia other: Singapore 0.6, Brunei 0.4.
  - South Asia other: India 0.85, Afghanistan 0.1, Bhutan 0.05.
  - Central Asia other: Tajikistan 0.6, Turkmenistan 0.4.
  - Asia other: Türkiye 0.3, Iran 0.15, Afghanistan 0.15, Yemen, Saudi Arabia, Syria, Jordan 0.1 each.
  - Europe other: Ukraine 0.2, Germany 0.15, France 0.15, Italy 0.08, Spain, Poland 0.06, Netherlands,
    Ireland, Belarus, Moldova, Romania, Sweden 0.05.
  - Oceania: Australia 0.8, New Zealand 0.2.
  - Latin America: Brazil 0.3, Mexico 0.2, Argentina, Peru, Colombia, Paraguay, Chile 0.1.
  - Africa: Nigeria 0.2, Egypt 0.15, South Africa, Ghana 0.1, Kenya 0.08, Uganda, Ethiopia 0.07, and
    Morocco, Cameroon, Senegal, Sudan, Tanzania.
- ASSUMPTION: naturalised citizens and foreign residents' children take the unit's own non-citizen
  ethnic mix (basis `modelled`, confidence low). Most children of marriage migrants have a Korean
  parent; they are shown by the foreign parent's origin.
- Korean = 총인구 - foreign residents (basis `residual`). KOSIS '*' (under 5) -> 2.
- The second-generation overlay no longer adds the UN DESA stock (adapter country). The Japanese
  minorities row (MOFA 44,500) still tops Japanese up by 14,755.

## Verification (build 4 Dec 2026)

- Dots 516,988; 252 units; grid / register ratio per 시도 group p5-p95 0.91-1.03; 10 units more than
  15% off (largest Yeonsu-gu 0.56, absorbed by the 시도 group).
- National, map (before): Korean 96.54% (97.93%); Han 313k (250k); Vietnamese 350k (248k); Khmer 82k
  (38k); Thai 79k (70k); Uzbek 67k (38k); Mongol 51k (39k); Bamar 46k (20k); Russian 37k (15k);
  Bengali 33k (0); Sinhalese 31k (13k); Nepali 31k (16k); Kazakh 29k (18k).
- Places (source foreign residents % of population; map non-Korean %; dots inside the polygon agree
  within 0.1 point):

| Place | Source foreign residents | Source 중국 | Source 중국(한국계) | Map non-Korean | Map detail |
|---|---|---|---|---|---|
| Guro-gu | 12.72 | 1.44 | 8.21 | 2.5 | Han 1.8 |
| Yeongdeungpo-gu | 12.55 | 1.39 | 8.35 | 2.6 | Han 1.7 |
| Geumcheon-gu | 12.9 | | | 2.6 | |
| Ansan Danwon-gu | 21.6 | 2.17 | 8.76 | 9.3 | Han 2.6, Uzbek 1.4, Russian 0.6 |
| Hwaseong-si | 8.14 | | | 6.2 | Viet 0.9 (source 0.78), Khmer 0.4 |
| Gimhae-si | 7.0 | | | 5.8 | Viet 1.2 (source 1.06), Uzbek 0.5 |

  The gap between foreign residents and non-Korean dots is the Joseonjok and Koryo-saram, shown as
  Korean (Ansan: also 1.84% Uzbek nationals, 31% of them Koryo-saram per the override).
