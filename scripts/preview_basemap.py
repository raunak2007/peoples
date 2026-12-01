"""Self-contained Natural Earth basemap for the preview page (artifacts cannot load outside tiles).

    python3 scripts/preview_basemap.py OUT_DIR

OUT_DIR/base/low.json        world at small scale (land, borders, lakes), drawn below zoom 3.5
OUT_DIR/base/<x>_<y>.json    1:10m detail clipped to the 64 zoom-3 web-mercator tiles
                             (land, lakes, country borders, state/province lines, main roads)
OUT_DIR/base/places.json     populated places: [name, lon, lat, scalerank, population, capital]
Natural Earth is public domain.
"""
from __future__ import annotations

import json
import math
import sys
import zipfile
from pathlib import Path

import geopandas as gpd
from shapely.geometry import box, mapping

ROOT = Path(__file__).resolve().parent.parent
NE = ROOT / "data" / "raw" / "ne"
Z = 3


def read(name: str) -> gpd.GeoDataFrame:
    d = NE / name
    if not d.exists():
        with zipfile.ZipFile(NE / f"{name}.zip") as z:
            z.extractall(d)
    return gpd.read_file(next(d.glob("*.shp")))


def rnd(o, nd):
    if isinstance(o, (list, tuple)):
        if o and isinstance(o[0], float):
            return [round(v, nd) for v in o]
        return [rnd(v, nd) for v in o]
    return o


def fc(gdf: gpd.GeoDataFrame, nd: int, props=()) -> dict:
    feats = []
    for row in gdf.itertuples():
        g = row.geometry
        if g is None or g.is_empty:
            continue
        m = mapping(g)
        m = {"type": m["type"], "coordinates": rnd(json.loads(json.dumps(m["coordinates"])), nd)}
        feats.append({"type": "Feature", "geometry": m, "properties": {p: getattr(row, p) for p in props}})
    return {"type": "FeatureCollection", "features": feats}


def lat_of(y: int) -> float:
    return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / 2 ** Z))))


def main(out: Path) -> None:
    out = out / "base"
    out.mkdir(parents=True, exist_ok=True)
    land = read("ne_10m_land")[["geometry"]]
    lakes = read("ne_10m_lakes")
    borders = read("ne_10m_admin_0_boundary_lines_land")[["geometry"]]
    adm1 = read("ne_10m_admin_1_states_provinces_lines")[["geometry"]]
    roads = read("ne_10m_roads")
    roads = roads[(roads["type"].isin(["Major Highway", "Secondary Highway"])) & (roads["scalerank"] <= 7)]
    roads = gpd.GeoDataFrame({"major": (roads["type"] == "Major Highway").astype(int).to_numpy()}, geometry=roads.geometry.to_numpy(), crs=roads.crs)
    # low zoom
    low = {"land": fc(land.assign(geometry=land.simplify(0.04)), 2),
           "borders": fc(borders.assign(geometry=borders.simplify(0.04)), 2),
           "lakes": fc(lakes[lakes.scalerank <= 2][["geometry"]].assign(geometry=lambda d: d.simplify(0.04)), 2)}
    (out / "low.json").write_text(json.dumps(low, separators=(",", ":")))
    tiles = []
    lk = lakes[lakes.scalerank <= 8][["geometry"]]
    for x in range(2 ** Z):
        for y in range(2 ** Z):
            w, e = x / 2 ** Z * 360 - 180, (x + 1) / 2 ** Z * 360 - 180
            n, s = lat_of(y), lat_of(y + 1)
            b = box(w, max(s, -85.06), e, min(n, 85.06))
            t = {}
            for name, g, tol, props in [("land", land, 0.004, ()), ("lakes", lk, 0.004, ()), ("borders", borders, 0.002, ()),
                                        ("adm1", adm1, 0.004, ()), ("roads", roads, 0.004, ("major",))]:
                c = g.clip(b)
                c = c[~c.geometry.is_empty]
                if len(c):
                    c = c.assign(geometry=c.simplify(tol))
                    t[name] = fc(c, 3, props)
            if t.get("land"):
                (out / f"{x}_{y}.json").write_text(json.dumps(t, separators=(",", ":")))
                tiles.append(f"{x}_{y}")
    p = read("ne_10m_populated_places_simple")
    places = [[r["name"], round(r.geometry.x, 3), round(r.geometry.y, 3), int(r["scalerank"]), int(max(r["pop_max"], 0)), int(r["adm0cap"])]
              for _, r in p.iterrows()]
    places.sort(key=lambda r: (r[3], -r[4]))
    (out / "places.json").write_text(json.dumps({"tiles": tiles, "places": places}, ensure_ascii=False, separators=(",", ":")))
    print(len(tiles), "tiles,", len(places), "places ->", out)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
