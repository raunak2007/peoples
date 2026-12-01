"""Aggregate the Censo 2020 cuestionario ampliado (census sample) person records by municipality.

Output (cached next to the raw zip): weighted persons by ENT, MUN, age group (0-2 / 3+), PERTE_INDIGENA,
AFRODES, HLENGUA, QDIALECT_INALI. Run once; the adapter reads the cache.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parent.parent.parent / "data" / "raw" / "mex"
ZIP = RAW / "Censo2020_CA_eum_csv.zip"
CACHE = RAW / "ca2020_personas_mun_agg.parquet"
COLS = ["ENT", "MUN", "FACTOR", "EDAD", "AFRODES", "HLENGUA", "QDIALECT_INALI", "PERTE_INDIGENA"]
KEYS = ["ENT", "MUN", "age3", "PERTE_INDIGENA", "AFRODES", "HLENGUA", "QDIALECT_INALI"]


def aggregate(force: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not force:
        return pd.read_parquet(CACHE)
    parts = []
    # The zip uses Deflate64, which Python's zipfile cannot read; stream it through unzip.
    proc = subprocess.Popen(["unzip", "-p", str(ZIP), "Personas00.CSV"], stdout=subprocess.PIPE)
    with proc.stdout as f:
        for ch in pd.read_csv(f, usecols=COLS, dtype=str, chunksize=1_000_000, encoding="latin1", keep_default_na=False):
            ch["FACTOR"] = ch.FACTOR.astype(float)
            ch["age3"] = (pd.to_numeric(ch.EDAD, errors="coerce").fillna(999) >= 3).astype(int)
            parts.append(ch.groupby(KEYS, as_index=False).FACTOR.sum())
    if proc.wait() != 0:
        raise RuntimeError("unzip failed")
    out = pd.concat(parts).groupby(KEYS, as_index=False).FACTOR.sum()
    out.to_parquet(CACHE, index=False)
    return out


if __name__ == "__main__":
    d = aggregate(force=True)
    print(len(d), d.FACTOR.sum())
