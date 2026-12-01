"""Recompute each dot's L1 from its group gid after a taxonomy restructure (e.g. D-031).

Dots store `gid` (the leaf) and `l1` (its family, for colouring). When leaves move to another
family, only `l1` changes, and no country needs rebuilding.

    python -m pipeline.relabel            # rewrites data/dots/*.parquet where any l1 changed
"""
from __future__ import annotations

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from .build import leaf_table
from .paths import DOTS


def main() -> None:
    leaves = leaf_table()
    lut = np.zeros(65536, dtype=np.uint8)
    lut[leaves["gid"].to_numpy()] = leaves["l1_gid"].to_numpy()
    changed = 0
    for f in sorted(DOTS.glob("*.parquet")):
        t = pq.read_table(f)
        if not t.num_rows:
            continue
        gid = t.column("gid").to_numpy()
        new = lut[gid]
        if (new == 0).any():
            raise ValueError(f"{f.stem}: dots with gids missing from the taxonomy")
        if np.array_equal(new, t.column("l1").to_numpy()):
            continue
        t = t.set_column(t.schema.get_field_index("l1"), "l1", pa.array(new, type=pa.uint8()))
        pq.write_table(t, f, compression="zstd")
        changed += 1
        print(f.stem, int((new != pq.read_table(f, columns=["l1"]).column("l1").to_numpy()).sum()), flush=True)
    print(f"{changed} countries relabelled")


if __name__ == "__main__":
    main()
