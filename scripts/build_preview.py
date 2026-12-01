"""Build a lightweight, self-contained preview of the world map (no tile server needed).

A group-blind random sample of 1 in SAMPLE dots (the same hash the tiler uses for thinning),
written as binary chunks, plus a simplified Natural Earth basemap and the legend data.

    python3 scripts/build_preview.py OUT_DIR
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pipeline.build import _seed, _u01  # noqa: E402
from pipeline.paths import DATA, DOTS  # noqa: E402

SAMPLE = 20                 # 1 preview dot = 20 map dots = ~2,000 people
CHUNK_DOTS = 1_000_000      # 11 MB raw (lon f32, lat f32, gid u16, l1 u8), 14.7 MB as base64 text


def main(out: Path, chunks_on: bool = True) -> None:
    out.mkdir(parents=True, exist_ok=True)
    lons, lats, l1s, gids = [], [], [], []
    for f in sorted(DOTS.glob("*.parquet")):
        t = pq.read_table(f, columns=["lon", "lat", "l1", "gid"])
        n = t.num_rows
        if not n:
            continue
        iso = f.stem
        key = np.uint64(_seed("minzoom", iso) & 0xFFFFFFFFFFFF)
        keep = _u01(np.arange(n, dtype=np.uint64) ^ key) < 1 / SAMPLE
        lons.append(t.column("lon").to_numpy()[keep]); lats.append(t.column("lat").to_numpy()[keep])
        l1s.append(t.column("l1").to_numpy()[keep]); gids.append(t.column("gid").to_numpy()[keep])
    lon = np.concatenate(lons).astype(np.float32); lat = np.concatenate(lats).astype(np.float32); l1 = np.concatenate(l1s).astype(np.uint8); gid = np.concatenate(gids).astype(np.uint16)
    perm = np.random.default_rng(7).permutation(len(lon))   # interleave countries so draw order is fair
    lon, lat, l1, gid = lon[perm], lat[perm], l1[perm], gid[perm]
    chunks = []
    for i, s in enumerate(range(0, len(lon) if chunks_on else 0, CHUNK_DOTS)):
        e = min(len(lon), s + CHUNK_DOTS)
        n = e - s
        buf = np.empty(n * 11, dtype=np.uint8)                     # [xy f32 x2n][gid u16 xn][l1 u8 xn]
        xy = np.empty(n * 2, dtype=np.float32); xy[0::2] = lon[s:e]; xy[1::2] = lat[s:e]
        buf[: n * 8] = xy.view(np.uint8); buf[n * 8: n * 10] = gid[s:e].view(np.uint8); buf[n * 10:] = l1[s:e]
        name = f"dots_{i}.txt"
        import base64
        (out / name).write_bytes(base64.b64encode(buf.tobytes()))
        chunks.append({"file": name, "n": int(e - s)})
    # basemap: Natural Earth, tiled (scripts/preview_basemap.py)
    if not (out / "base" / "places.json").exists():
        import subprocess
        subprocess.run([sys.executable, str(ROOT / "scripts" / "preview_basemap.py"), str(out)], check=True)
    groups = json.loads((DATA / "web" / "groups.json").read_text())
    countries = json.loads((DATA / "web" / "countries.json").read_text())
    l1tot = {n["g"]: n["c"] for n in groups["nodes"] if n["lv"] == 1}
    tiers = {iso: {"n": c["name"], "t": c["tier"], "e": c["estimated"]} for iso, c in countries.items()}
    nodes = [{"g": x["g"], "n": x["n"], "p": x["p"], "lv": x["lv"], "c": x["c"], "h": x.get("h"), "e": x.get("e"), "l": x["l"], **({"a": x["a"][:6]} if x.get("a") else {})}
             for x in groups["nodes"] if x["c"] > 0]
    meta = {"sample": SAMPLE, "nodes": nodes, "people_per_dot": 100 * SAMPLE, "chunks": chunks, "total": int(len(lon)),
            "l1": [{**l, "people": l1tot.get(l["gid"], 0)} for l in groups["l1"]],
            "tiers": tiers}
    write_sources(out, countries)
    (out / "meta.json").write_text(json.dumps(meta, separators=(",", ":"), ensure_ascii=False))
    print(len(lon), "preview dots in", len(chunks), "chunks ->", out)


GLOBAL_SOURCES = [
    {"name": "Population grid", "title": "WorldPop Global2 R2025A, constrained 100 m population counts, 2025",
     "publisher": "WorldPop, University of Southampton", "licence": "CC BY 4.0", "url": "https://www.worldpop.org",
     "use": "Where people live. Every dot sits in a populated 100 m cell, and every country total matches this grid."},
    {"name": "Homeland map", "title": "GREG: Geo-Referencing of Ethnic Groups (Weidmann, Rød and Cederman 2010), digitised from the Soviet Atlas Narodov Mira (1964)",
     "publisher": "ETH Zürich, International Conflict Research", "licence": "No licence stated; academic use", "url": "https://icr.ethz.ch/data/greg/",
     "use": "Where each group lived in the 1960s, for countries without local counts."},
    {"name": "National group sizes", "title": "Ethnic Power Relations (EPR) Core Dataset 2021",
     "publisher": "ETH Zürich, International Conflict Research", "licence": "CC BY-NC-SA 4.0", "url": "https://icr.ethz.ch/data/epr/",
     "use": "National shares of politically relevant groups where no census is used."},
    {"name": "Migrants", "title": "International Migrant Stock 2024 (destination by origin)",
     "publisher": "United Nations, Department of Economic and Social Affairs, Population Division", "licence": "UN terms of use (attribution)",
     "url": "https://www.un.org/development/desa/pd/content/international-migrant-stock",
     "use": "Immigrants in countries whose national shares leave them out, and the mix of 'foreign, origin not stated' answers."},
    {"name": "Surveys (Africa)", "title": "Demographic and Health Surveys, 24 countries (1994-2025): women's and men's recodes, GPS cluster files",
     "publisher": "The DHS Program, ICF (funded by USAID)", "licence": "DHS terms of use: only aggregated results are shown; no microdata is redistributed",
     "url": "https://dhsprogram.com", "use": "Ethnic shares by district or region where no census is published."},
    {"name": "Boundaries", "title": "geoBoundaries gbOpen (ADM1, ADM2)", "publisher": "William & Mary geoLab", "licence": "Open licences per country (see geoboundaries.org)",
     "url": "https://www.geoboundaries.org", "use": "District units for the survey-based countries."},
    {"name": "Jewish population", "title": "Sergio DellaPergola, World Jewish Population, 2024 (American Jewish Year Book 2024, Springer 2025); subgroup splits from Pew Research Center 2021 and 2016, Israel CBS 2024, national surveys",
     "publisher": "Springer / Berman Jewish DataBank; Pew Research Center", "licence": "Published figures, cited", "url": "https://www.jewishdatabank.org",
     "use": "Every country's Jewish total and its Ashkenazi, Sephardi and Mizrahi split; city shares from Sheskin and Dashefsky 2024 (US) and national censuses (UK, Canada, Australia, Brazil)."},
    {"name": "White Latin Americans", "title": "AmericasBarometer 2026 (question ETID), Latinobarómetro 2024, and censuses that ask race (Brazil 2022, Cuba 2012, Uruguay 2011, Ecuador 2022, Peru 2017, Venezuela 2011)",
     "publisher": "LAPOP Lab, Vanderbilt University; Corporación Latinobarómetro; national statistics offices", "licence": "Summary figures only, cited",
     "url": "https://www.vanderbilt.edu/lapop/", "use": "Self-identified white share in countries whose census lumps white with mestizo or does not ask."},
    {"name": "Street map (website)", "title": "OpenFreeMap vector tiles (OpenMapTiles schema)", "publisher": "OpenFreeMap; map data © OpenStreetMap contributors",
     "licence": "Data ODbL; tiles free to use with attribution", "url": "https://openfreemap.org", "use": "Streets, neighbourhoods and place names under the dots on the website."},
    {"name": "Israel and Palestine (neighbourhoods)", "title": "Israel CBS Census 2022 by statistical area and 2025 localities; OCHA/PCBS Palestinian communities; Site Management Cluster/IOM Gaza displacement sites (Aug 2026); UNRWA Yellow Line (May 2026)",
     "publisher": "Israel Central Bureau of Statistics; OCHA oPt; PCBS; IOM; UNRWA; Peace Now", "licence": "CBS attribution; OCHA/HDX CC BY-IGO; other layers used as inputs only",
     "url": "https://www.cbs.gov.il", "use": "Who lives in each Israeli neighbourhood, settlement and Palestinian community, and where Gaza's population is in 2026."},
    {"name": "War displacement and refugees", "title": "UN humanitarian population baselines, IOM Displacement Tracking Matrix, UNHCR settlement and mid-2026 refugee statistics, Eurostat temporary protection",
     "publisher": "OCHA, IOM, UNHCR, Eurostat, national statistics offices", "licence": "Summary figures, cited", "url": "https://data.unhcr.org",
     "use": "2026 regional populations in Ukraine, Sudan, Syria, Lebanon, Haiti, Yemen, South Sudan and Myanmar; 248 refugee and displacement camps; refugee numbers by host country."},
    {"name": "Minorities and descent communities", "title": "Framework Convention state reports, Council of Europe Roma estimates, national language censuses (ASTAT South Tyrol, CBS Netherlands), Sámi parliament rolls, community and foreign-ministry estimates",
     "publisher": "Various (see taxonomy/overlays/minorities_SOURCES.md)", "licence": "Summary figures, cited", "url": "https://github.com/tjaffee99/peoples/blob/main/taxonomy/overlays/minorities_SOURCES.md",
     "use": "National minorities that censuses fold into the majority, and descent communities no census counts."},
    {"name": "Basemap", "title": "Natural Earth 1:10m (land, lakes, borders, states and provinces, roads, populated places)",
     "publisher": "Natural Earth", "licence": "Public domain", "url": "https://www.naturalearthdata.com", "use": "The map under the dots."},
]


def write_sources(out: Path, countries: dict) -> None:
    rows = []
    for iso, c in countries.items():
        rows.append({"iso": iso, "name": c["name"], "tier": c["tier"], "tl": c.get("tier_label", ""), "title": c.get("title", ""),
                     "pub": c.get("publisher", ""), "year": c.get("year"), "url": c.get("url", ""), "lic": c.get("licence", ""),
                     "probs": c.get("problems", []), "stale": c.get("stale", False), "people": c.get("people", 0)})
    rows.sort(key=lambda r: r["name"])
    (out / "sources.json").write_text(json.dumps({"global": GLOBAL_SOURCES, "countries": rows}, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main(Path(sys.argv[1]), "--no-chunks" not in sys.argv)
