"""Filesystem layout (brief section 9). `data/` is never committed."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RAW = DATA / "raw"
INTERIM = DATA / "interim"
DOTS = DATA / "dots"
TILES = DATA / "tiles"
STATS = DATA / "stats"
SOURCES = ROOT / "sources"


def grid_path(iso3: str) -> Path:
    """WorldPop Global2 R2025A 2025 constrained 100 m grid for a country."""
    return RAW / "worldpop" / f"{iso3.lower()}_pop_2025.tif"


def interim(iso3: str) -> Path:
    p = INTERIM / iso3.upper()
    p.mkdir(parents=True, exist_ok=True)
    return p


def raw(*parts: str) -> Path:
    p = RAW.joinpath(*parts)
    p.parent.mkdir(parents=True, exist_ok=True)
    return p
