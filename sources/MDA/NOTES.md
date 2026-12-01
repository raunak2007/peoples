# Moldova (MDA) notes
- Census 2024 (not 2014): table 5.6 has every raion/municipality and settlement; the adapter
  reads the 35 first-level rows (Raionul / Mun. / UTA), each checked to sum to its total;
  together 2,409,207 = Total row.
- Moldovans (76.7%) and Romanians (8.0%) kept separate (brief section 5).
- Transnistria and Bender: polygons kept without counts; the pipeline assigns the national mix
  (pop_given_national_mix ~398,000). This overstates Moldovans there. Better: PMR 2015 census
  shares as a cited second source (not fetched).
- Verification (build 2026-12-01): Moldovans 77.6% (census 76.7%), Romanians 7.5% (8.0%),
  Ukrainians 5.05% (5.13%), Gagauz 4.2% (4.0%), Russians 3.0% (3.4%). The ~0.9 pp shifts come
  from the national-mix fallback in Transnistria/Bender (16% of the 2025 grid).
