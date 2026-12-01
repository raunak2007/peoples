"""Dark basemap from Natural Earth 1:10m (public domain) as PMTiles.

Layers: land, lakes, countries (polygons with iso3, for clicks and the quality overlay),
boundaries (land borders), disputed (disputed boundary lines, drawn dashed), places.

    python -m pipeline.basemap      # data/tiles/basemap.pmtiles
"""
from __future__ import annotations

import subprocess
import zipfile

import geopandas as gpd

from .paths import RAW, TILES

NE = RAW / "ne"


def _read(name: str) -> gpd.GeoDataFrame:
    d = NE / name
    if not d.exists():
        with zipfile.ZipFile(NE / f"{name}.zip") as z:
            z.extractall(d)
    return gpd.read_file(next(d.glob("*.shp")))


def iso3_of(df: gpd.GeoDataFrame) -> gpd.GeoSeries:
    # ADM0_A3 is the stable code; ISO_A3 is -99 for a few (France, Norway, Kosovo…).
    iso = df["ISO_A3"].where(df["ISO_A3"] != "-99", df["ADM0_A3"])
    return iso.replace({"SDS": "SSD", "KOS": "XKX", "SAH": "ESH", "PSX": "PSE"})


def build() -> None:
    out = TILES / "basemap"
    out.mkdir(parents=True, exist_ok=True)
    land = _read("ne_10m_land")[["geometry"]]
    land.to_file(out / "land.geojson", driver="GeoJSON")
    lakes = _read("ne_10m_lakes")
    lakes[lakes["scalerank"] <= 6][["geometry"]].to_file(out / "lakes.geojson", driver="GeoJSON")
    c = _read("ne_10m_admin_0_countries")
    c = gpd.GeoDataFrame({"iso3": iso3_of(c), "name": c["NAME"], "geometry": c.geometry}, crs=c.crs)
    c.to_file(out / "countries.geojson", driver="GeoJSON")
    b = _read("ne_10m_admin_0_boundary_lines_land")
    b[["geometry"]].to_file(out / "boundaries.geojson", driver="GeoJSON")
    d = _read("ne_10m_admin_0_boundary_lines_disputed_areas")
    d[["geometry"]].to_file(out / "disputed.geojson", driver="GeoJSON")
    p = _read("ne_10m_populated_places_simple")
    p = gpd.GeoDataFrame({"name": p["name"], "rank": p["scalerank"], "pop": p["pop_max"],
                          "capital": p["adm0cap"].astype(int), "geometry": p.geometry}, crs=p.crs)
    p.to_file(out / "places.geojson", driver="GeoJSON")
    layers = []
    for name, minz in [("land", 0), ("lakes", 2), ("countries", 0), ("boundaries", 0), ("disputed", 2), ("places", 2)]:
        layers += ["-L", f'{{"file":"{out / (name + ".geojson")}","layer":"{name}","minzoom":{minz}}}']
    cmd = ["tippecanoe", "-o", str(TILES / "basemap.pmtiles"), "-Z0", "-z8", "-r1", "--force", "--quiet",
           "--no-tile-size-limit", "--detect-shared-borders", "-n", "Natural Earth basemap", *layers]
    subprocess.run(cmd, check=True)
    # Place labels: keep larger places at low zoom.
    print(TILES / "basemap.pmtiles")


if __name__ == "__main__":
    build()
