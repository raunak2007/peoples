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
    full_detail(out)


FULL_BANDS = 8      # zoom 12+: every dot (1 = 100 people), in longitude bands of similar size


def full_detail(out: Path) -> None:
    """dots_full_<i>.pmtiles: all dots at zoom 12 (overzoomed beyond), one file per longitude band,
    each under GitHub's 100 MB file limit. Band edges are population quantiles of longitude."""
    lons = np.concatenate([pq.read_table(p, columns=["lon"]).column("lon").to_numpy() for p in sorted(DOTS.glob("*.parquet"))])
    edges = [-180.0] + [float(x) for x in np.quantile(lons, np.linspace(0, 1, FULL_BANDS + 1)[1:-1])] + [180.0]
    del lons
    (out / "full_bands.txt").write_text(" ".join(f"{e:.4f}" for e in edges))
    procs = []
    for i in range(FULL_BANDS):
        a, b = edges[i], edges[i + 1]
        gj = out / f"full_{i}.geojsonl"
        n = 0
        with gj.open("w") as f:
            for p in sorted(DOTS.glob("*.parquet")):
                t = pq.read_table(p, columns=["lon", "lat", "gid"])
                lon = t.column("lon").to_numpy()
                m = (lon >= a) & (lon < b)
                if not m.any():
                    continue
                lat = t.column("lat").to_numpy()[m]; gid = t.column("gid").to_numpy()[m]
                f.writelines(f'{{"type":"Feature","properties":{{"g":{g}}},"geometry":{{"type":"Point","coordinates":[{x:.5f},{y:.5f}]}}}}\n'
                             for g, x, y in zip(gid.tolist(), lon[m].tolist(), lat.tolist()))
                n += int(m.sum())
        cmd = ["tippecanoe", "-o", str(out / f"dots_full_{i}.pmtiles"), "-l", "dots", "-Z12", "-z12", "-r1", "-T", "g:int",
               "--no-tile-size-limit", "--no-feature-limit", "--no-tile-stats", "-P", "--force", "--quiet",
               "-n", f"World Ancestry Dots (full detail {i})", f"--clip-bounding-box={a:.5f},-85,{b:.5f},85", str(gj)]
        procs.append((subprocess.Popen(cmd), gj, i, n))
        if len(procs) >= 1:                       # one tippecanoe run at a time (disk); delete inputs as they finish
            pr, g2, j, n2 = procs.pop(0)
            if pr.wait() != 0:
                raise RuntimeError("tippecanoe failed")
            g2.unlink()
            _report(out, j, n2)
    for pr, g2, j, n2 in procs:
        if pr.wait() != 0:
            raise RuntimeError("tippecanoe failed")
        g2.unlink()
        _report(out, j, n2)


def _report(out: Path, i: int, n: int) -> None:
    f = out / f"dots_full_{i}.pmtiles"
    print(f"dots_full_{i}: {n:,} dots, {f.stat().st_size / 1e6:.1f} MB")
    if f.stat().st_size > 95e6:
        raise SystemExit(f"{f} is over GitHub's 100 MB file limit: raise FULL_BANDS")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(Path(a[0]), int(a[1]) if len(a) > 1 else 10, float(a[2]) if len(a) > 2 else 1.25)
