"""Build the milestone-0 review page: python docs/review/build_review.py OUT.html docs/review/template.html"""
import csv, json, re, sys
from pathlib import Path
import yaml

REPO = Path(__file__).resolve().parents[2]
OUT = Path(sys.argv[1])

groups = yaml.safe_load((REPO / "taxonomy/groups.yaml").read_text())
colours = yaml.safe_load((REPO / "taxonomy/colours.yaml").read_text())

l1 = []
for g in groups:
    if g["level"] == 1:
        c = colours["l1"][g["id"]]
        l1.append(dict(id=g["id"], gid=g["gid"], name=g["name"], hex=c["hex"], family=c["family"],
                       note=g["notes"], l2=[]))
idx = {x["id"]: x for x in l1}
for g in groups:
    if g["level"] == 2:
        notes = g["notes"]
        m = re.match(r"Examples: (.*?)\.(?: (.*))?$", notes, re.S)
        examples, rest = (m.group(1), (m.group(2) or "")) if m else ("", notes)
        contested = ""
        if "CONTESTED" in rest:
            contested = rest
        idx[g["parent"]]["l2"].append(dict(id=g["id"], name=g["name"], ex=examples,
                                          note=rest if not contested else "", contested=contested,
                                          tags=g.get("tags") or []))

rows = list(csv.DictReader(open(REPO / "docs/verification/countries.csv", newline="")))
# Short, hand-checked summaries matching docs/MILESTONE_0.md table.
SHORT = {
 "IND": ("Census mother tongue + Scheduled Tribe tables", 2011, "Sub-district (language), district (tribes)", "✓"),
 "CHN": ("Census yearbook online; provincial yearbooks in print", 2020, "Province online; county only in print", "✓ province"),
 "USA": ("2020 Detailed DHC-A; ACS ancestry", 2020, "Tract", "✓"),
 "IDN": ("SP2010 10% sample via IPUMS", 2010, "Regency", "✗ BPS · IPUMS licence"),
 "PAK": ("2023 census mother tongue", 2023, "Tehsil (no AJK, GB)", "✓"),
 "NGA": ("DHS 2023-24, 307 ethnic codes + GPS", "2023-24", "Modelled to LGA", "✓ licence"),
 "BRA": ("2022 census by sector: colour/race, indigenous, quilombola", 2022, "Census sector", "✓"),
 "BGD": ("2022 census district reports", 2022, "Upazila (unverified)", "✗ all BBS hosts"),
 "RUS": ("2021 census + ~85 regional volumes", 2021, "Region; municipal in part", "✗ Rosstat TLS"),
 "ETH": ("2007 census regional reports", 2007, "Zone; woreda via IPUMS", "✓ mirror"),
 "MEX": ("2020 census by AGEB; Intercensal 2025", "2020/25", "AGEB / municipality", "✓"),
 "JPN": ("Foreign residents by nationality", 2025, "Municipality", "✓"),
 "EGY": ("2017 census nationality (ERF) + modelled minorities", 2017, "Governorate", "✗ CAPMAS portal"),
 "PHL": ("2020 census ethnicity; IPUMS 2010", 2020, "Province; municipality via IPUMS", "✗ PSA · IPUMS licence"),
 "COD": ("DHS 2013-14 (9 clusters), SIDE, Murdock", "2013-14", "Modelled to territoire", "✓ licence"),
 "VNM": ("2019 census, 54 groups", 2019, "Province; district via IPUMS", "intermittent"),
 "IRN": ("Atlas of the Languages of Iran; estimates", "2010-15", "Province", "✗ Iranian hosts"),
 "TUR": ("1965 census, KONDA, TDHS, Mutlu", "1965-2018", "Province (old) / 12 regions", "partial"),
 "DEU": ("Zensus 2022 grid: citizenship, birthplace", 2022, "100 m grid / Gemeinde", "✓ grid"),
 "THA": ("2000 census household language", 2000, "Province", "✗ NSO"),
 "TZA": ("Afrobarometer by region only", 2022, "Region at best", "✓"),
 "GBR": ("Census 2021/2022 ethnic group", 2021, "Output Area; NI Data Zone", "✓ Nomis API"),
 "FRA": ("RP 2022 IRIS totals + coarse origin mix", 2022, "IRIS totals; mix at 50k+ areas", "✓"),
 "ZAF": ("2011 small-area population group + language", 2011, "Small Area Layer", "✓ DataFirst"),
 "ITA": ("ISTAT citizenship / birthplace by comune", 2025, "Comune", "✓"),
 "KEN": ("2019 census national totals; DHS 2022", 2019, "National; modelled to county", "✗ KNBS TLS"),
 "MMR": ("GAD township reports (PDF)", 2019, "Township", "✓ mirror"),
 "COL": ("CNPV 2018 ethnic self-recognition", 2018, "Municipality", "✓"),
 "KOR": ("MOIS foreign residents incl. naturalised", 2025, "Si-gun-gu", "✗ Korean hosts"),
 "SDN": ("No ethnic data; Afrobarometer", "—", "State at best", "✗ CBS"),
 "UGA": ("IPUMS 2014 10% sample", 2014, "Sub-county via IPUMS", "IPUMS licence"),
 "CAN": ("2021 Census Profile, ethnic origin", 2021, "Dissemination area", "✗ StatCan · mirror"),
}
TIER = {"IND":"3","CHN":"2*","USA":"1","IDN":"2b","PAK":"3","NGA":"4","BRA":"1","BGD":"2","RUS":"2","ETH":"2","MEX":"2",
        "JPN":"3","EGY":"3","PHL":"2","COD":"4","VNM":"2b","IRN":"4","TUR":"4","DEU":"3","THA":"4","TZA":"4","GBR":"1",
        "FRA":"3","ZAF":"1","ITA":"3","KEN":"4","MMR":"2","COL":"2","KOR":"3","SDN":"4","UGA":"2b","CAN":"1"}
BRIEF = {"IND":"3","CHN":"2","USA":"1","IDN":"2","PAK":"3","NGA":"4","BRA":"1","BGD":"2","RUS":"2","ETH":"2","MEX":"3",
         "JPN":"3","EGY":"—","PHL":"2","COD":"4","VNM":"2","IRN":"4","TUR":"4","DEU":"3","THA":"—","TZA":"—","GBR":"1",
         "FRA":"3","ZAF":"1","ITA":"3","KEN":"2–4","MMR":"—","COL":"—","KOR":"—","SDN":"—","UGA":"—","CAN":"1"}
countries = []
for r in rows:
    s = SHORT[r["iso3"]]
    countries.append(dict(rank=int(r["rank"]), iso3=r["iso3"], name=r["country"], pop=int(r["pop_2025_m"]),
                          brief=BRIEF[r["iso3"]], tier=TIER[r["iso3"]], src=s[0], year=str(s[1]), unit=s[2], fetch=s[3]))

data = dict(l1=l1, countries=countries, neighbours=colours["neighbours"])
html = Path(sys.argv[2]).read_text().replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False))
OUT.write_text(html)
print(OUT, len(html))
