"""Re-fetch the INE Chile Censo 2024 Redatam tables the adapter reads (not part of the build).

    python3 sources/CHL/fetch.py            # writes data/raw/chl/fine/redatam_*.csv.gz

Redatam WebServer (https://redatam.ine.gob.cl/redbin/RpWebStats.exe/, base CENSO_2024): frequencies
(ITEM=FREQPOB) and crosstabs (ITEM=CRUCPOB) with an area break by COMUNA, parsed from the HTML output.
The block base, its dictionary and the 2024 cartography are plain downloads from
https://storage.googleapis.com/bktdescargascenso2024/ (see source.yaml; the cartography was reduced to
data/raw/chl/fine/carto2024/carto2024_R<nn>.parquet: Manzanas, Entidades and Comunal layers, 1 m).
"""
from __future__ import annotations

import csv
import gzip
import html
import re
import subprocess
import urllib.parse
from pathlib import Path

ENGINE = "https://redatam.ine.gob.cl/redbin/RpWebStats.exe/"
OUT = Path(__file__).resolve().parents[2] / "data" / "raw" / "chl" / "fine"
FREQ = {"comuna_P25_LUG_NACIMIENTO_REC": "PERSONA.P25_LUG_NACIMIENTO_REC", "comuna_P27_NACIONALIDAD_ESP": "PERSONA.P27_NACIONALIDAD_ESP",
        "comuna_P28_PUEBLO_PERT": "PERSONA.P28_PUEBLO_PERT", "comuna_P29_AFRODESCENDENCIA_REC": "PERSONA.P29_AFRODESCENDENCIA_REC",
        "p25esp": "PERSONA.P25_LUG_NACIMIENTO_ESP"}
CROSS = {  # name: (row, column, area break, universe)
    "x_p28_p25rec_comuna": ("PERSONA.P28_PUEBLO_PERT", "PERSONA.P25_LUG_NACIMIENTO_REC", "COMUNA", ""),
    "x_p29_p28_chileborn_comuna": ("PERSONA.P29_AFRODESCENDENCIA_REC", "PERSONA.P28_AUTOID_PUEBLO", "COMUNA",
                                   "PERSONA.P25_LUG_NACIMIENTO_REC = 1"),
    "x_p25esp_p28_nat": ("PERSONA.P25_LUG_NACIMIENTO_ESP", "PERSONA.P28_PUEBLO_PERT", "", ""),
    "x_p28_p29_nat": ("PERSONA.P28_AUTOID_PUEBLO", "PERSONA.P29_AFRODESCENDENCIA_REC", "", ""),
    "x_p29_p25_nat": ("PERSONA.P29_AFRODESCENDENCIA", "PERSONA.P25_LUG_NACIMIENTO_REC", "", ""),
}


def _get(url: str, data: dict | None = None) -> str:
    a = ["curl", "-s", "-m", "1500", url] + (["--data", urllib.parse.urlencode(data)] if data else [])
    return subprocess.run(a, capture_output=True, check=True).stdout.decode("utf-8", "replace")


def _table(action: str, form: dict) -> list[list[str]]:
    base = {"MAIN": "WebServerMain.inl", "BASE": "CENSO_2024", "LANG": "esp", "CODIGO": "XXUSUARIOXX", "MODE": "RUN",
            "SELECTION": "ALL", "FORMAT": "HTML", "PERCENT": "OFF", "CONTROL": "", "WEIGHT": "", "FILTER": "", "UNIVERSE": ""}
    page = _get(ENGINE + action + "?", {**base, **form})
    t = _get(html.unescape(re.search(r'src="([^"]*Text\?LFN=[^"]*)"', page).group(1)).replace("\\", "%5C"))
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S | re.I):
        c = [html.unescape(re.sub(r"<[^>]*>", "", x)).replace("\xa0", " ").strip()
             for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S | re.I)]
        if any(c):
            rows.append([x for x in c if x])
    return rows


def _num(v: str) -> int:
    return 0 if v.strip() == "-" else int(v.replace(" ", ""))


def frequency(var: str) -> list[tuple]:
    out, code, name, seen = [], None, None, set()
    for c in _table("Frequency", {"ITEM": "FREQPOB", "ROW": var, "AREABREAK": "COMUNA"}):
        if c[0].startswith("RESUMEN"):
            break
        m = re.match(r"AREA # (\S+)", c[0])
        if m:
            code, name = m.group(1), (c[1] if len(c) > 1 else "")
            continue
        if code and len(c) >= 2 and re.fullmatch(r"[\d ]+", c[1]) and c[0] != "Total" and (code, c[0]) not in seen:
            seen.add((code, c[0]))
            out.append((code, name, c[0].rstrip(" :"), _num(c[1])))
    return out


def crosstab(row: str, col: str, area: str, universe: str) -> list[tuple]:
    out, code, name, hdr = [], "", "", None
    for c in _table("CrossTab", {"ITEM": "CRUCPOB", "ROW": row, "COLUMN": col, "AREABREAK": area, "UNIVERSE": universe}):
        if c[0].startswith("RESUMEN") and area:
            break
        m = re.match(r"AREA # (\S+)", c[0])
        if m:
            code, name, hdr = m.group(1), (c[1] if len(c) > 1 else ""), None
            continue
        if c[-1] == "Total" and len(c) > 2 and not re.fullmatch(r"[\d ]+", c[1]):
            hdr = c[:-1]
            continue
        if hdr and len(c) == len(hdr) + 2 and re.fullmatch(r"[\d \-]+", c[1]) and c[0] != "Total":
            out.extend((code, name, c[0].rstrip(" :"), h, _num(v)) for h, v in zip(hdr, c[1:-1]))
    return out


def _write(name: str, header: list[str], rows: list[tuple]) -> None:
    with gzip.open(OUT / f"redatam_{name}.csv.gz", "wt", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, var in FREQ.items():
        _write(name, ["area_code", "area_name", "category", "count"], frequency(var))
    for name, args in CROSS.items():
        _write(name, ["area_code", "area_name", "row", "col", "count"], crosstab(*args))
