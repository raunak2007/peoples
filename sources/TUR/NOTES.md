# Turkey (TUR) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

No census since 1965. KONDA survey of citizens (2013 report: Turks 74.5, Kurds 17.7, others 7.8); Zazas = 10% of Kurds; Arab 1.2% (KONDA 2007 mother tongue 1.38%, 2006 0.7% ethnic); Roma 1.5% (Council of Europe range 0.5-5M, very uncertain); Laz and Circassian 0.3% each; the rest of 'others' (4.5%) is `unk.no_response`. Syrians under temporary protection (~2.2M, 2.5%) are added as `mena.syrian` from the DGMM registry: this is a separate refugee group, a deviation from the 'census groups only' rule, chosen because `unk.foreign_unspecified` would bring back the UN-stock mixes of Bulgaria- and Germany-born Turkish returnees as Bulgarians and Germans (audit S2). Other foreigners (~1M residence permits: Iraqis, Afghans, Iranians, Russians) are omitted.

Confidence: medium.

## Sources

- KONDA survey (as reported by Hurriyet Daily News, Apr 2013, https://hurriyetdailynews.com/134-million-kurds-in-turkey-report-says-45200): Turks 74.5%, Kurds 17.7%, others 7.8% (KONDA 2006: Turks 76%, Kurds 15.7%)
- Syrians under temporary protection ~2.2M (DGMM registry, cited in Wikipedia 'Demographics of Turkey' with TurkStat 2026 population 86.5M): 2.5% of residents
- Council of Europe Roma estimates for Turkey 0.5-5M (avg 2.75M)
- KONDA 2007: 1.38% Arabic mother tongue
- Audit 3 item 6 estimate (Laz ~0.3%), from KONDA 'others'
- Audit 3 item 6 estimate (Circassian ~0.3%), from KONDA 'others'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| iac.turkish | 69.19 | iac.turkish | 72.64 |
| iac.kurd | 15.02 | iac.kurd | 15.53 |
| mena.arab_tur | 5.45 | unk.no_response | 4.39 |
| mena.syrian | 3.41 | mena.syrian | 2.50 |
| iac.zaza | 1.99 | iac.zaza | 1.73 |
| eeu.roma | 0.63 | eeu.roma | 1.46 |
