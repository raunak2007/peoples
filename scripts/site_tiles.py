"""Dot tiles for the website: a group-blind 1-in-SAMPLE sample of the map's dots as PMTiles,
loaded tile by tile like the full map. GitHub Pages takes files under 100 MB, so there are three:

    OUT_DIR/dots_low.pmtiles    zooms 0-8, whole world
    OUT_DIR/dots_west.pmtiles   zooms 9-11, west of 30°E
    OUT_DIR/dots_east.pmtiles   zooms 9-11, east of 30°E

    python3 scripts/site_tiles.py OUT_DIR [SAMPLE] [THIN]

Each dot gets a seeded minzoom so that every zoom below FULL keeps 1/THIN of the dots of the
zoom above (same scheme as pipeline/tile.py, with a gentler THIN so the world view stays dense).
"""
from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pipeline.build import _seed, _u01  # noqa: E402
from pipeline.paths import DOTS  # noqa: E402

FULL = 11


SPLIT = [("dots_low", 0, 8, None), ("dots_west", 9, FULL, "-180,-85,30,85"), ("dots_east", 9, FULL, "30,-85,180,85")]


def main(out: Path, sample: int = 10, thin: float = 1.25) -> None:
    out.mkdir(parents=True, exist_ok=True)
    gj = out / "dots_sample.geojsonl"
    n_all = 0
    with gj.open("w") as f:
        for p in sorted(DOTS.glob("*.parquet")):
            t = pq.read_table(p, columns=["lon", "lat", "gid"])
            n = t.num_rows
            if not n:
                continue
            iso = p.stem
            idx = np.arange(n, dtype=np.uint64)
            keep = _u01(idx ^ np.uint64(_seed("minzoom", iso) & 0xFFFFFFFFFFFF)) < 1 / sample   # same draw as the preview
            u = _u01(idx ^ np.uint64(_seed("sitezoom", iso) & 0xFFFFFFFFFFFF))[keep]
            mz = np.clip(np.ceil(FULL + np.log(np.maximum(u, 1e-300)) / math.log(thin)), 0, FULL).astype(int)
            lon = t.column("lon").to_numpy()[keep]; lat = t.column("lat").to_numpy()[keep]; gid = t.column("gid").to_numpy()[keep]
            f.writelines(f'{{"type":"Feature","tippecanoe":{{"minzoom":{m}}},"properties":{{"g":{g}}},"geometry":{{"type":"Point","coordinates":[{x:.5f},{y:.5f}]}}}}\n'
                         for m, g, x, y in zip(mz.tolist(), gid.tolist(), lon.tolist(), lat.tolist()))
            n_all += int(keep.sum())
    procs = []
    for name, z0, z1, clip in SPLIT:
        cmd = ["tippecanoe", "-o", str(out / f"{name}.pmtiles"), "-l", "dots", f"-Z{z0}", f"-z{z1}", "-r1", "-T", "g:int",
               "--no-tile-size-limit", "--no-feature-limit", "--no-tile-stats", "-P", "--force", "--quiet",
               "-n", f"World Ancestry Dots ({name})", *([f"--clip-bounding-box={clip}"] if clip else []), str(gj)]
        procs.append(subprocess.Popen(cmd))
    for p in procs:
        if p.wait() != 0:
            raise RuntimeError("tippecanoe failed")
    gj.unlink()
    for name, *_ in SPLIT:
        f = out / f"{name}.pmtiles"
        print(f"{name}: {f.stat().st_size / 1e6:.1f} MB")
        if f.stat().st_size > 95e6:
            raise SystemExit(f"{f} is over GitHub's 100 MB file limit")
    print(f"{n_all:,} dots (1 in {sample}) -> {out}")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(Path(a[0]), int(a[1]) if len(a) > 1 else 10, float(a[2]) if len(a) > 2 else 1.25)
