"""Build every country: adapter where sources/<ISO3>/adapter.py exists, else the Tier 4 model.

    python -m pipeline.world build [ISO3 ...] [--jobs 3] [--model-only] [--skip-existing]
    python -m pipeline.world tiles [ISO3 ...]    # per-country PMTiles, then join

Large grids are built one at a time; small ones in parallel processes.
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed

import pyarrow.parquet as pq

from .paths import DOTS, RAW, SOURCES, STATS, TILES

log = logging.getLogger("dots")
BIG_BYTES = 250_000_000   # grids larger than this build alone


def countries() -> list[str]:
    return sorted(p.name.split("_")[0].upper() for p in (RAW / "worldpop").glob("*_pop_2025.tif"))


def has_adapter(iso3: str) -> bool:
    return (SOURCES / iso3 / "adapter.py").exists()


def build_one(iso3: str, model_only: bool = False, from_stage: bool = False) -> tuple[str, dict | str]:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    from .build import build_country, has_stage, resume_country
    from .model_tier4 import model_country
    try:
        if from_stage and has_stage(iso3):
            info = resume_country(iso3)
        elif has_adapter(iso3) and not model_only:
            info = build_country(iso3)
        else:
            info = build_country(iso3, model_country(iso3))
        return iso3, info
    except Exception:
        return iso3, traceback.format_exc()


def build_all(isos: list[str], jobs: int, model_only: bool, skip_existing: bool, from_stage: bool = False) -> dict:
    todo = [i for i in isos if not (skip_existing and (DOTS / f"{i}.parquet").exists())]
    size = {i: (RAW / "worldpop" / f"{i.lower()}_pop_2025.tif").stat().st_size for i in todo}
    big = sorted([i for i in todo if size[i] > BIG_BYTES], key=lambda i: -size[i])
    small = [i for i in todo if size[i] <= BIG_BYTES]
    results = {}
    t0 = time.time()
    with ProcessPoolExecutor(jobs) as ex:
        futs = {ex.submit(build_one, i, model_only, from_stage): i for i in small}
        for f in as_completed(futs):
            iso, r = f.result(); results[iso] = r
            print(f"[{time.time()-t0:6.0f}s] {iso}: {'ERROR' if isinstance(r, str) else r.get('n_dots')}", flush=True)
    # Big grids build one at a time. Callers that may overlap with other builds wrap the whole
    # command in `flock /tmp/worlddots-build.lock` (docs/ADAPTERS.md); no inner lock here, which
    # would deadlock under that outer flock.
    for i in big:
        iso, r = build_one(i, model_only, from_stage); results[iso] = r
        print(f"[{time.time()-t0:6.0f}s] {iso}: {'ERROR' if isinstance(r, str) else r.get('n_dots')}", flush=True)
    errs = {k: v for k, v in results.items() if isinstance(v, str)}
    (STATS.parent / "build_errors.json").write_text(json.dumps(errs, indent=1))
    print(f"done {len(results)} countries, {len(errs)} errors")
    return results


def tiles(isos: list[str], jobs: int) -> None:
    """Tile countries whose dots are newer than their tiles, then join all country tiles."""
    from .tile import join, tile_country
    def stale(i: str) -> bool:
        t = TILES / "countries" / f"{i}.pmtiles"
        if pq.ParquetFile(DOTS / f"{i}.parquet").metadata.num_rows == 0:
            return False
        return not t.exists() or t.stat().st_mtime < (DOTS / f"{i}.parquet").stat().st_mtime
    isos = sorted((i for i in isos if stale(i)), key=lambda i: -(DOTS / f"{i}.parquet").stat().st_size)
    print(f"tiling {len(isos)} countries", flush=True)
    with ProcessPoolExecutor(jobs) as ex:
        for iso, f in zip(isos, ex.map(tile_country, isos)):
            print(f, flush=True)
    print(join())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "tiles"])
    ap.add_argument("iso3", nargs="*")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--model-only", action="store_true")
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--from-stage", action="store_true", help="reuse saved stage-5 counts where present (resolve, overlays and dots only)")
    ap.add_argument("--exclude", default="", help="comma-separated ISO3 codes to leave alone")
    a = ap.parse_args(argv)
    isos = [i.upper() for i in a.iso3] or countries()
    ex = {x.strip().upper() for x in a.exclude.split(",") if x.strip()}
    isos = [i for i in isos if i not in ex]
    if a.cmd == "build":
        build_all(isos, a.jobs, a.model_only, a.skip_existing, a.from_stage)
    else:
        isos = [i for i in isos if (DOTS / f"{i}.parquet").exists()]
        tiles(isos, a.jobs)
    return 0


if __name__ == "__main__":
    sys.exit(main())
