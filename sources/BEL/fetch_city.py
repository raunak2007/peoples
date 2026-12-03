"""Download the Belgian city-detail tables into data/raw/bel/city/ (run by hand; not part of the build).

    python3 sources/BEL/fetch_city.py [flanders|brussels|sectors|antwerp|all]

Statbel's own files (statbel.fgov.be, data.gov.be) answer scripts with a captcha, so the same Statbel
register data are taken from official regional portals:

- flanders: Provincies in Cijfers (provincies.incijfers.be, an ABF "Swing" viewer). The viewer's
  JSON API builds a table from a permalink-style request (POST viewer/api/workspace/<ws>/presentationfromurl
  with {"var": ..., "geolevel": ...}); cube variables get one dimension level selected
  (dimension/selectall or dimension/toggle). Tables larger than about 90,000 cells are refused, so
  the 50 largest birth nationalities are fetched by sector in batches of 8.
- brussels: IBSA, 1.3 Population - nationalites (xlsx) and Monitoring des quartiers sector series
  (geodata.perspective.brussels/api/geodata/mdq/dataset/<id>, polygons ref/S).
- sectors: Statbel statistical sectors from the Flemish geo service (OGC API Features, all of Belgium).
- antwerp: Stad in Cijfers (stadincijfers.antwerpen.be) cube basecube2 by buurt x herkomst country
  (validation only).

monitoringdesquartiers.brussels and stadincijfers.antwerpen.be send an incomplete TLS chain; add the
issuer's intermediate (GEANT TLS RSA 1, http://crt.harica.gr/HARICA-GEANT-TLS-R1.cer, PEM) to a copy of
the CA bundle and point REQUESTS_CA_BUNDLE at it. Verification stays on.
"""
from __future__ import annotations

import csv
import gzip
import io
import json
import re
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
CITY = ROOT / "data" / "raw" / "bel" / "city"
UA = "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"
GNAT14 = ("v1111a_tot_bevolking,v1117a_belg_geb,v1117a_ned_geb,v1117a_fra_geb,v1117a_zeu_geb,v1117a_nwe_geb,v1117a_oeu_geb,"
          "v1117a_one_geb,v1117a_rij_geb,v1117a_mag_geb,v1117a_tur_geb,v1117a_afr_geb,v1117a_azi_geb,v1117a_cza_geb,v1117a_onb_geb")
HERK14 = ("v1101_t,v1111a_tot_bevolking,v1116a_bel_herk,v1116a_ned_herk,v1116a_fra_herk,v1116a_zeu_herk,v1116a_nwe_herk,"
          "v1116a_oeu_herk,v1116a_one_herk,v1116a_rij_herk,v1116a_mag_herk,v1116a_tur_herk,v1116a_afr_herk,v1116a_azi_herk,"
          "v1116a_cza_herk,v1116a_onb_herk")
MDQ = "https://geodata.perspective.brussels/api/geodata/mdq/"
MDQ_S2025 = [65584, 65587, 65590, 65593, 65596, 65599, 65602, 65605, 65608, 65613]
IBSA_XLSX = "https://ibsa.brussels/sites/default/files/documents/1.3_population_nationalites_20260826.xlsx"
SECTORS_API = "https://geo.api.vlaanderen.be/StatistischeSectoren/ogc/features/v1/collections/StatSec/items"


class Swing:
    """Anonymous workspace of a Swing viewer 7 site."""

    def __init__(self, host: str):
        self.s = requests.Session()
        self.s.headers["User-Agent"] = UA
        r = self.s.get(f"https://{host}/viewer", timeout=60)
        r.raise_for_status()
        self.ws = re.search(r'workspaceId = "([^"]+)"', r.text).group(1)
        self.api = f"https://{host}/viewer/api/workspace/{self.ws}/"
        self.h = {"Content-Type": "application/json", "X-Page-Type": "Index", "__RequestVerificationToken": ""}

    def get(self, path):
        r = self.s.get(self.api + path, headers=self.h, timeout=180)
        r.raise_for_status()
        return r.json()

    def post(self, path, body):
        r = self.s.post(self.api + path, headers=self.h, data=json.dumps(body), timeout=180)
        r.raise_for_status()
        return r.json()

    def table(self, var: str, geolevel: str, dim: tuple[str, str] | None = None, members: list[str] | None = None):
        """Rows [geo name, geo code, value...] and the column names, most recent period."""
        pid = self.post("presentationfromurl", {"entries": {"var": var, "geolevel": geolevel}})["presentationID"]
        if dim:
            body = {"dimensionCode": dim[0], "levelCode": dim[1], "memberCodes": members or []}
            res = self.post(f"presentation/{pid}/dimension/{'toggle' if members else 'selectall'}", body)
            if res.get("warning"):
                raise RuntimeError(res["warning"])
        p = self.get(f"presentation/{pid}")
        t = p["table"]
        cols = [c["text"] for c in t["columnHeaderRows"][-1]["cells"]]
        items = self.get(f"presentation/{pid}/geo/items?geoLevelCode={geolevel}&geoTo=false")["geoItems"]
        code = {}
        for i in items:
            code.setdefault(i["name"], []).append(i["externalCode"])
        rows = []
        for row in t["rows"]:
            c = row["cells"]
            nm = c[0].get("text")
            cc = code.get(nm, [""])
            rows.append([nm, cc[0] if len(cc) == 1 else ""] + [x.get("text") for x in c[1:]])
        return p["title"], cols, rows

    def members(self, var: str, level: str) -> dict[str, str]:
        pid = self.post("presentationfromurl", {"entries": {"var": var, "geolevel": "gemeente"}})["presentationID"]
        out = {}

        def walk(n):
            if n.get("type") == "dimmember" and n.get("parentCode") == level:
                out[n["name"]] = n["externalCode"]
            for k in n.get("children") or []:
                walk(k)
        walk(self.get(f"presentation/{pid}/dimension"))
        return out


def _write(path: Path, header, rows, title=None, gz=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(header)
    w.writerows(rows)
    if title:
        w.writerow(["#title", title])
    data = buf.getvalue().encode("utf-8")
    path.write_bytes(gzip.compress(data) if gz else data)


def flanders():
    sw = Swing("provincies.incijfers.be")
    d = CITY / "flanders"
    def plain(var, level, path, gz=False):   # header = column names lower-cased without spaces (as the adapter reads)
        title, cols, rows = sw.table(var, level)
        _write(path, ["geo"] + [c.lower().replace(" ", "") for c in cols[1:]], [[r[0]] + r[2:] for r in rows], title, gz)
    plain(GNAT14, "statsec", d / "gnat14_statsec_2026.csv")
    plain(GNAT14, "gemeente", d / "gnat14_gemeente_2026.csv")
    title, cols, rows = sw.table("kubus1117_gnatdetail_zreg", "gemeente", ("nationaliteiten", "nationaliteiten_detail"))
    _write(d / "gnat_detail_gemeente_2026.csv", ["geo_code", cols[0]] + cols[1:], [[r[1], r[0]] + r[2:] for r in rows], title)
    # the 50 largest origins in Flanders (by the commune table), by sector, 8 at a time
    tot = {}
    for r in rows:
        for c, v in zip(cols[1:], r[2:]):
            v = (v or "").replace(".", "")
            if v.isdigit():
                tot[c] = tot.get(c, 0) + int(v)
    top = [c for c, _ in sorted(tot.items(), key=lambda x: -x[1]) if c not in ("België", "onbepaald")][:50]
    mem = sw.members("kubus1117_gnatdetail_zreg", "nationaliteiten_detail")
    long = []
    for i in range(0, len(top), 8):
        _, cs, rs = sw.table("kubus1117_gnatdetail_zreg", "statsec", ("nationaliteiten", "nationaliteiten_detail"),
                             [mem[c] for c in top[i:i + 8]])
        for r in rs:
            sec = r[1].replace("statsec_", "").upper()
            long.extend([sec, c, v] for c, v in zip(cs[1:], r[2:]) if v not in ("-", "", None))
    _write(d / "gnat_top50_statsec_2026.csv.gz", ["codsec", "country", "value"], long, gz=True)
    plain(HERK14, "statsec", d / "herkomst14_statsec_2026.csv.gz", gz=True)


def brussels():
    s = requests.Session()
    s.headers["User-Agent"] = UA
    d = CITY / "ibsa"
    (d / "mdq_S2025").mkdir(parents=True, exist_ok=True)
    r = s.get(IBSA_XLSX, timeout=120)
    r.raise_for_status()
    (d / IBSA_XLSX.rsplit("/", 1)[-1]).write_bytes(r.content)
    r = s.get(MDQ + "ref/S", timeout=120)
    r.raise_for_status()
    (d / "mdq_ref_S.geojson").write_bytes(r.content)
    for i in MDQ_S2025:
        j = s.get(MDQ + f"dataset/{i}", timeout=120).json()
        j["description"] = None                      # long HTML commentary, not data
        (d / "mdq_S2025" / f"{i}.json").write_text(json.dumps(j))


def sectors():
    import geopandas as gpd
    import pandas as pd
    s = requests.Session()
    s.headers["User-Agent"] = UA
    parts, start = [], 0
    while True:
        r = s.get(SECTORS_API, params={"f": "application/geo+json", "limit": 5000, "startIndex": start}, timeout=600)
        r.raise_for_status()
        g = gpd.read_file(io.BytesIO(r.content))
        if not len(g):
            break
        parts.append(g)
        start += len(g)
        if len(g) < 5000:
            break
    g = pd.concat(parts, ignore_index=True).drop_duplicates("CODSEC").to_crs(31370)
    g["geometry"] = g.geometry.simplify(3)
    g[["CODSEC", "NISCODE", "SEC", "SECNAAM", "VERSDATUM", "geometry"]].to_file(CITY / "statbel_sectors.gpkg", driver="GPKG")


def antwerp():
    sw = Swing("stadincijfers.antwerpen.be")
    title, cols, rows = sw.table("basecube2", "sector", ("etn_geo_3egen_omschr2", "etn_geo_3egen_omschr2"))
    long = [[r[0], c, v] for r in rows for c, v in zip(cols[1:], r[2:]) if v not in ("", None)]
    _write(CITY / "antwerpen" / "stadincijfers_basecube2_herkomst_buurt_2026.csv.gz", ["buurt", "herkomstnationaliteit", "value"], long, gz=True)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    for name, fn in (("sectors", sectors), ("flanders", flanders), ("brussels", brussels), ("antwerp", antwerp)):
        if what in (name, "all"):
            fn()
