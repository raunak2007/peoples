"""Usage: python3 scripts/make_country_groups.py taxonomy/country_groups.csv

Write taxonomy/country_groups.csv: every ISO 3166 country (+ XKX) with the groupings that
fine-level tables use (UN M49 region, EU27 membership and accession year, EFTA, Europe, DST
western/non-western, SSB world region, BFS STATPOP group, ex-Yugoslavia)."""
import csv
import sys

import pycountry

M49 = {
    ("Africa", "Northern Africa"): "DZA EGY LBY MAR SDN TUN ESH",
    ("Africa", "Eastern Africa"): "IOT BDI COM DJI ERI ETH ATF KEN MDG MWI MUS MYT MOZ REU RWA SYC SOM SSD UGA TZA ZMB ZWE",
    ("Africa", "Middle Africa"): "AGO CMR CAF TCD COG COD GNQ GAB STP",
    ("Africa", "Southern Africa"): "BWA SWZ LSO NAM ZAF",
    ("Africa", "Western Africa"): "BEN BFA CPV CIV GMB GHA GIN GNB LBR MLI MRT NER NGA SHN SEN SLE TGO",
    ("Americas", "Caribbean"): "AIA ATG ABW BHS BRB BES VGB CYM CUB CUW DMA DOM GRD GLP HTI JAM MTQ MSR PRI BLM KNA LCA MAF VCT SXM TTO TCA VIR",
    ("Americas", "Central America"): "BLZ CRI SLV GTM HND MEX NIC PAN",
    ("Americas", "South America"): "ARG BOL BVT BRA CHL COL ECU FLK GUF GUY PRY PER SGS SUR URY VEN",
    ("Americas", "Northern America"): "BMU CAN GRL SPM USA",
    ("Asia", "Central Asia"): "KAZ KGZ TJK TKM UZB",
    ("Asia", "Eastern Asia"): "CHN HKG MAC PRK JPN MNG KOR TWN",
    ("Asia", "South-eastern Asia"): "BRN KHM IDN LAO MYS MMR PHL SGP THA TLS VNM",
    ("Asia", "Southern Asia"): "AFG BGD BTN IND IRN MDV NPL PAK LKA",
    ("Asia", "Western Asia"): "ARM AZE BHR CYP GEO IRQ ISR JOR KWT LBN OMN QAT SAU PSE SYR TUR ARE YEM",
    ("Europe", "Eastern Europe"): "BLR BGR CZE HUN POL MDA ROU RUS SVK UKR",
    ("Europe", "Northern Europe"): "ALA DNK EST FRO FIN GGY ISL IRL IMN JEY LVA LTU NOR SJM SWE GBR",
    ("Europe", "Southern Europe"): "ALB AND BIH HRV GIB GRC VAT ITA MLT MNE MKD PRT SMR SRB SVN ESP XKX",
    ("Europe", "Western Europe"): "AUT BEL FRA DEU LIE LUX MCO NLD CHE",
    ("Oceania", "Australia and New Zealand"): "AUS CXR CCK HMD NZL NFK",
    ("Oceania", "Melanesia"): "FJI NCL PNG SLB VUT",
    ("Oceania", "Micronesia"): "GUM KIR MHL FSM NRU MNP PLW UMI",
    ("Oceania", "Polynesia"): "ASM COK PYF NIU PCN WSM TKL TON TUV WLF",
    ("Antarctica", "Antarctica"): "ATA",
}
EU_JOIN = {**{c: 1958 for c in "BEL FRA DEU ITA LUX NLD".split()}, **{c: 1973 for c in "DNK IRL".split()},
           "GRC": 1981, "ESP": 1986, "PRT": 1986, **{c: 1995 for c in "AUT FIN SWE".split()},
           **{c: 2004 for c in "CYP CZE EST HUN LVA LTU MLT POL SVK SVN".split()}, "BGR": 2007, "ROU": 2007, "HRV": 2013}
EFTA = set("ISL LIE NOR CHE".split())
# Statistics Denmark: "vestlige lande" = EU, Andorra, Australia, Canada, Iceland, Liechtenstein, Monaco,
# New Zealand, Norway, San Marino, Switzerland, UK, USA, Vatican.
DST_WESTERN = set(EU_JOIN) | set("AND AUS CAN ISL LIE MCO NZL NOR SMR CHE GBR USA VAT".split())
EX_YU = set("BIH HRV MKD MNE SRB SVN XKX".split())
# Europe for national statistics: M49 Europe plus Cyprus and Turkey (SSB, BFS and Statistik Austria
# count both as European); the Caucasus stays in Asia.
EUROPE_EXTRA = {"CYP", "TUR"}
NORDIC = set("DNK FIN ISL SWE FRO GRL ALA SJM".split())


def ssb(iso, cont, europe):
    if iso in NORDIC:
        return "G11"
    if iso in EU_JOIN and EU_JOIN[iso] >= 2004:
        return "G13"
    if (iso in EU_JOIN) or iso in EFTA or iso in {"GBR", "AND", "MCO", "SMR", "VAT", "GIB", "IMN", "JEY", "GGY"}:
        return "G12"
    if iso in ("USA", "CAN", "SPM", "BMU"):
        return "G14"
    if iso in ("AUS", "NZL"):
        return "G15"
    if europe:
        return "G21"
    return {"Africa": "G22", "Asia": "G23", "Americas": "G24", "Oceania": "G25", "Antarctica": "G26"}[cont]


def main(out):
    reg = {}
    for (cont, sub), s in M49.items():
        for c in s.split():
            assert c not in reg, c
            reg[c] = (cont, sub)
    names = {c.alpha_3: getattr(c, "common_name", c.name) for c in pycountry.countries}
    names["XKX"] = "Kosovo"
    missing = sorted(set(names) - set(reg))
    assert not missing, missing
    rows = []
    for iso in sorted(names):
        cont, sub = reg[iso]
        europe = cont == "Europe" or iso in EUROPE_EXTRA
        eu = iso in EU_JOIN
        if eu or iso in EFTA:
            st = "eu_efta"
        elif europe:
            st = "europe_other"
        else:
            st = "non_europe"
        rows.append(dict(iso3=iso, name=names[iso], continent=cont, un_region=sub, europe=int(europe),
                         eu27_2020=int(eu), eu_join=EU_JOIN.get(iso, ""), efta=int(iso in EFTA),
                         dst_western=int(iso in DST_WESTERN), ssb_world_region=ssb(iso, cont, europe),
                         statpop_group=st, ex_yugoslavia=int(iso in EX_YU)))
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows")


if __name__ == "__main__":
    main(sys.argv[1])
