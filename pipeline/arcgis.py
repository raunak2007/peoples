"""Page through an ArcGIS REST FeatureServer layer into a GeoDataFrame (or DataFrame)."""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import geopandas as gpd
import pandas as pd


def _get(url: str, tries: int = 5) -> bytes:
    for t in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                return r.read()
        except Exception:
            if t == tries - 1:
                raise
            time.sleep(5 * (t + 1))


def fetch_layer(base: str, out_fields: str, page: int = 2000, geometry: bool = True,
                max_offset: float | None = None, precision: int = 6, workers: int = 4):
    n = json.loads(_get(f"{base}/query?where=1%3D1&returnCountOnly=true&f=json"))["count"]

    def one(off: int):
        q = {"where": "1=1", "outFields": out_fields, "resultOffset": off, "resultRecordCount": page,
             "orderByFields": "FID" if "FID" in out_fields or geometry else "", "f": "geojson" if geometry else "json",
             "returnGeometry": str(geometry).lower(), "outSR": 4326, "geometryPrecision": precision}
        if max_offset:
            q["maxAllowableOffset"] = max_offset
        q = {k: v for k, v in q.items() if v != ""}
        body = _get(f"{base}/query?" + urllib.parse.urlencode(q))
        if geometry:
            return gpd.GeoDataFrame.from_features(json.loads(body)["features"], crs=4326)
        return pd.DataFrame([f["attributes"] for f in json.loads(body)["features"]])

    with ThreadPoolExecutor(workers) as ex:
        parts = list(ex.map(one, range(0, n, page)))
    df = pd.concat(parts, ignore_index=True)
    if len(df) != n:
        raise RuntimeError(f"{base}: expected {n} records, got {len(df)}")
    return df
