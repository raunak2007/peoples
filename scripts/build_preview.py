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


def main(out: Path) -> None:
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
    for i, s in enumerate(range(0, len(lon), CHUNK_DOTS)):
        e = min(len(lon), s + CHUNK_DOTS)
        n = e - s
        buf = np.empty(n * 11, dtype=np.uint8)                     # [xy f32 x2n][gid u16 xn][l1 u8 xn]
        xy = np.empty(n * 2, dtype=np.float32); xy[0::2] = lon[s:e]; xy[1::2] = lat[s:e]
        buf[: n * 8] = xy.view(np.uint8); buf[n * 8: n * 10] = gid[s:e].view(np.uint8); buf[n * 10:] = l1[s:e]
        name = f"dots_{i}.txt"
        import base64
        (out / name).write_bytes(base64.b64encode(buf.tobytes()))
        chunks.append({"file": name, "n": int(e - s)})
    # basemap: simplified land and country borders
    base = DATA / "tiles" / "basemap"
    land = gpd.read_file(base / "land.geojson"); land["geometry"] = land.geometry.simplify(0.03)
    land.to_file(out / "land.geojson", driver="GeoJSON", COORDINATE_PRECISION=3)
    b = gpd.read_file(base / "boundaries.geojson"); b["geometry"] = b.geometry.simplify(0.03)
    b.to_file(out / "borders.geojson", driver="GeoJSON", COORDINATE_PRECISION=3)
    groups = json.loads((DATA / "web" / "groups.json").read_text())
    countries = json.loads((DATA / "web" / "countries.json").read_text())
    l1tot = {n["g"]: n["c"] for n in groups["nodes"] if n["lv"] == 1}
    tiers = {iso: {"n": c["name"], "t": c["tier"], "e": c["estimated"]} for iso, c in countries.items()}
    nodes = [{"g": x["g"], "n": x["n"], "p": x["p"], "lv": x["lv"], "c": x["c"], "h": x.get("h"), "e": x.get("e"), "l": x["l"]}
             for x in groups["nodes"] if x["c"] > 0]
    meta = {"sample": SAMPLE, "nodes": nodes, "people_per_dot": 100 * SAMPLE, "chunks": chunks, "total": int(len(lon)),
            "l1": [{**l, "people": l1tot.get(l["gid"], 0)} for l in groups["l1"]],
            "tiers": tiers}
    (out / "meta.json").write_text(json.dumps(meta, separators=(",", ":"), ensure_ascii=False))
    print(len(lon), "preview dots in", len(chunks), "chunks ->", out)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
