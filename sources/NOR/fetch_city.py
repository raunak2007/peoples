"""Download grunnkrets polygons for the bydel split of Bergen, Trondheim and Stavanger (run by hand; not part of the build).

    python3 sources/NOR/fetch_city.py

Kartverket WFS https://wfs.geonorge.no/skwms1/wfs.grunnkretser, feature type app:Grunnkrets, filtered by
kommunenummer; written to data/raw/nor/fine/grunnkretser_<kommune>_2026.geojson (EPSG:4326). The bydel table
(SSB 11366, citizenship by bydel) was downloaded for the city-detail audit:
data/raw/nor/fine/ssb11366_bydel_statsborgerskap_latest.csv; the bydel - grunnkrets key is the KLASS
correspondence table already in data/raw/nor/city/klass_bydel_grunnkrets_2026.json.
"""
from __future__ import annotations

import io
from pathlib import Path

import geopandas as gpd
import requests

ROOT = Path(__file__).resolve().parents[2]
FINE = ROOT / "data" / "raw" / "nor" / "fine"
WFS = "https://wfs.geonorge.no/skwms1/wfs.grunnkretser"
KOMMUNER = {"4601": "Bergen", "5001": "Trondheim", "1103": "Stavanger"}


def fetch(kommune: str) -> None:
    flt = ('<Filter xmlns="http://www.opengis.net/fes/2.0"><PropertyIsEqualTo><ValueReference>kommunenummer</ValueReference>'
           f'<Literal>{kommune}</Literal></PropertyIsEqualTo></Filter>')
    r = requests.get(WFS, params={"service": "WFS", "version": "2.0.0", "request": "GetFeature", "typeNames": "app:Grunnkrets",
                                  "srsName": "urn:ogc:def:crs:EPSG::25832", "FILTER": flt}, timeout=600)
    r.raise_for_status()
    g = gpd.read_file(io.BytesIO(r.content))
    g = g[["grunnkretsnummer", "grunnkretsnavn", "kommunenummer", "geometry"]].set_crs(25832, allow_override=True)
    FINE.mkdir(parents=True, exist_ok=True)
    g.to_crs(4326).to_file(FINE / f"grunnkretser_{kommune}_2026.geojson", driver="GeoJSON")
    print(KOMMUNER[kommune], len(g))


if __name__ == "__main__":
    for k in KOMMUNER:
        fetch(k)
