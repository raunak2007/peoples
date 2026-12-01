"""Stage 8: dots -> PMTiles (brief section 8; DECISIONS D-012).

Each dot gets a seeded random `minzoom` so that every zoom below FULL_ZOOM keeps a fixed,
group-blind random fraction 1/THIN of the dots of the zoom above. Each country is tiled on its
own (so one country rebuild does not re-tile the world) and the countries are joined with
tile-join.

    python -m pipeline.tile country GBR      # data/tiles/countries/GBR.pmtiles
    python -m pipeline.tile join             # data/tiles/dots.pmtiles from every country file
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

from .build import _seed, _u01
from .paths import DOTS, TILES

FULL_ZOOM = 12
THIN = 2.0  # D-012: 2.5 looked too sparse at mid zoom; tile sizes stay well inside limits
LAYER = "dots"
CHUNK = 2_000_000


def minzoom(u: np.ndarray, thin: float = THIN, full: int = FULL_ZOOM) -> np.ndarray:
    """Smallest zoom z at which a dot with uniform draw u is kept: u < thin**(z - full)."""
    z = np.ceil(full + np.log(np.maximum(u, 1e-300)) / math.log(thin))
    return np.clip(z, 0, full).astype(np.int8)


def write_geojsonseq(iso3: str, out: Path) -> int:
    pf = pq.ParquetFile(DOTS / f"{iso3}.parquet")
    key = np.uint64(_seed("minzoom", iso3) & 0xFFFFFFFFFFFF)
    n = 0
    with out.open("w") as f:
        for batch in pf.iter_batches(batch_size=CHUNK, columns=["lon", "lat", "gid", "l1"]):
            lon = batch.column("lon").to_numpy(); lat = batch.column("lat").to_numpy()
            gid = batch.column("gid").to_numpy(); l1 = batch.column("l1").to_numpy()
            idx = np.arange(n, n + len(lon), dtype=np.uint64)
            mz = minzoom(_u01(idx ^ key))
            lines = [
                f'{{"type":"Feature","tippecanoe":{{"minzoom":{m}}},"properties":{{"gid":{g},"l1":{l}}},'
                f'"geometry":{{"type":"Point","coordinates":[{x:.5f},{y:.5f}]}}}}\n'
                for m, g, l, x, y in zip(mz.tolist(), gid.tolist(), l1.tolist(), lon.tolist(), lat.tolist())
            ]
            f.writelines(lines)
            n += len(lon)
    return n


def tile_country(iso3: str, keep_json: bool = False) -> Path:
    iso3 = iso3.upper()
    d = TILES / "countries"
    d.mkdir(parents=True, exist_ok=True)
    gj = d / f"{iso3}.geojsonl"
    out = d / f"{iso3}.pmtiles"
    if write_geojsonseq(iso3, gj) == 0:      # e.g. Pitcairn: too few people for one dot
        gj.unlink()
        return None
    cmd = ["tippecanoe", "-o", str(out), "-l", LAYER, "-Z0", f"-z{FULL_ZOOM}", "-r1",
           "-y", "gid", "-y", "l1", "-T", "gid:int", "-T", "l1:int",
           "-M", "1500000", "-O", "250000", "-m", "12", "--no-tile-stats", "-P", "--force", "--quiet",
           "-n", f"dots {iso3}", str(gj)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"tippecanoe failed for {iso3} (exit {r.returncode}): {r.stderr[-2000:]}")
    if not keep_json:
        gj.unlink()
    return out


def join(out: Path | None = None) -> Path:
    files = sorted((TILES / "countries").glob("*.pmtiles"))
    out = out or TILES / "dots.pmtiles"
    cmd = ["tile-join", "-o", str(out), "--force", "--no-tile-size-limit", "--no-tile-stats", "-n", "World ethnicity dots",
           *map(str, files)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"tile-join failed (exit {r.returncode}): {r.stderr[-2000:]}")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("country"); c.add_argument("iso3", nargs="+")
    sub.add_parser("join")
    a = ap.parse_args(argv)
    if a.cmd == "country":
        for iso in a.iso3:
            print(tile_country(iso))
    else:
        print(join())
    return 0


if __name__ == "__main__":
    sys.exit(main())
