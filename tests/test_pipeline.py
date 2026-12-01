"""Pipeline tests on a synthetic 3 x 3 km country (brief section 9, "Automated tests")."""
import numpy as np
import pandas as pd
import geopandas as gpd
import pytest
import rasterio
from shapely.geometry import box

from pipeline import build, cells as C, paths, tile


@pytest.fixture()
def country(tmp_path, monkeypatch):
    raw = tmp_path / "raw" / "worldpop"; raw.mkdir(parents=True)
    rng = np.random.default_rng(1)
    a = (rng.random((30, 30)) * 20).astype("float32")
    a[rng.random((30, 30)) < 0.4] = -99999  # empty land
    t = rasterio.transform.from_origin(10.0, 50.0, 1 / 1200, 1 / 1200)
    with rasterio.open(raw / "zzz_pop_2025.tif", "w", driver="GTiff", height=30, width=30, count=1, dtype="float32",
                       crs="EPSG:4326", transform=t, nodata=-99999) as ds:
        ds.write(a, 1)
    for mod in (paths, C, build):
        monkeypatch.setattr(mod, "grid_path", lambda iso3: raw / f"{iso3.lower()}_pop_2025.tif", raising=False)
    monkeypatch.setattr(paths, "INTERIM", tmp_path / "interim")
    monkeypatch.setattr(build, "DOTS", tmp_path / "dots")
    monkeypatch.setattr(build, "STATS", tmp_path / "stats")
    monkeypatch.setattr(C, "interim", lambda iso3: (tmp_path / "interim" / iso3).mkdir(parents=True, exist_ok=True) or tmp_path / "interim" / iso3)
    monkeypatch.setattr(build, "interim", C.interim)
    w = 30 / 1200
    units = gpd.GeoDataFrame({"unit_id": ["A", "B"], "name": ["A", "B"], "admin_level": [1, 1], "source_pop": [5000, 5000],
                              "geometry": [box(10, 50 - w, 10 + w / 2, 50), box(10 + w / 2, 50 - w, 10 + w, 50)]}, crs=4326)
    leaves = build.leaf_table()
    lf = [g for g in leaves.index if leaves.at[g, "leaf"]][:3]
    counts = pd.DataFrame({"unit_id": ["A", "A", "B", "B"], "group_id": [lf[0], lf[1], lf[1], lf[2]],
                           "count": [3000.0, 1000.0, 2500.0, 2500.0], "basis": "self_id", "confidence": "high",
                           "source_id": "test", "year": 2020})
    return units, counts, a, tmp_path


def test_conservation_and_determinism(country):
    units, counts, a, tmp = country
    info1 = build.build_country("ZZZ", build.AdapterResult(counts=counts, units=units))
    d1 = (tmp / "dots" / "ZZZ.parquet").read_bytes()
    grid = a[a > 0].sum()
    assert abs(info1["counted_pop"] - grid) / grid < 1e-6           # counts sum to the grid
    assert abs(info1["n_dots"] - grid / 100) < 3 * np.sqrt(grid / 100) + 2
    build.build_country("ZZZ", build.AdapterResult(counts=counts, units=units))
    assert (tmp / "dots" / "ZZZ.parquet").read_bytes() == d1           # byte-identical rebuild


def test_dots_inside_their_units(country):
    units, counts, a, tmp = country
    build.build_country("ZZZ", build.AdapterResult(counts=counts, units=units))
    d = pd.read_parquet(tmp / "dots" / "ZZZ.parquet")
    leaves = build.leaf_table().reset_index().set_index("gid")
    gid_a_only = int(build.leaf_table().at[counts.group_id[0], "gid"])
    xa = d[d.gid == gid_a_only].lon
    assert len(xa) and (xa <= 10 + 30 / 1200 / 2 + 1e-4).all()       # group only in unit A stays in A
    w = 30 / 1200
    assert d.lon.between(10, 10 + w).all() and d.lat.between(50 - w, 50).all()


def test_thinning_is_group_blind_and_on_rate():
    u = np.random.default_rng(3).random(2_000_000)
    mz = tile.minzoom(u, thin=2.0, full=12)
    for z in (11, 9, 6):
        assert abs((mz <= z).mean() - 2.0 ** (z - 12)) < 0.002
    groups = np.random.default_rng(4).integers(0, 5, len(u))
    keep = mz <= 8
    share_all = np.bincount(groups, minlength=5) / len(u)
    share_kept = np.bincount(groups[keep], minlength=5) / keep.sum()
    assert np.abs(share_all - share_kept).max() < 0.01                 # brief section 11: within 1%
