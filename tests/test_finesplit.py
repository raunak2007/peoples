"""pipeline.finesplit: coarse counts distributed by a fine table (city_detail audit, approach B)."""
import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import box

from pipeline import finesplit as F


def _data():
    counts = pd.DataFrame({
        "unit_id": ["U", "U", "U", "U", "V"],
        "group_id": ["it", "mar", "rou", "sen", "it"],
        "count": [900.0, 60.0, 30.0, 10.0, 500.0],
        "fcat": ["IT", "CIT_MAR|NEU", "EU", "CIT_SEN|NEU", "IT"],
    })
    fine = pd.DataFrame({
        "fine_id": ["s1", "s1", "s1", "s1", "s2", "s2", "s2", "s2", "s3", "s3", "s3"],
        "parent_id": ["U"] * 11,
        "fcat": ["_T", "IT", "NEU", "CIT_MAR", "_T", "IT", "NEU", "CIT_MAR", "_T", "IT", "EU"],
        "count": [100, 90, 10, 10, 200, 150, 50, 0, 300, 290, 10],
    })
    return counts, fine


def test_exact_split_keeps_unit_totals():
    counts, fine = _data()
    out = F.disaggregate(counts, fine)
    F.check_invariant(counts, out, ["group_id"])
    mar = out[out.group_id == "mar"].set_index("unit_id")["count"]
    assert mar.to_dict() == {"s1": 60.0}                     # all Moroccans where CIT_MAR has people
    sen = out[out.group_id == "sen"].set_index("unit_id")["count"]
    assert np.isclose(sen["s1"], 10 * 10 / 60) and np.isclose(sen["s2"], 10 * 50 / 60)   # CIT_SEN absent -> NEU
    rou = out[out.group_id == "rou"].set_index("unit_id")["count"]
    assert rou.to_dict() == {"s3": 30.0}
    it = out[out.group_id == "it"].set_index("unit_id")["count"]
    assert np.isclose(it["s2"], 900 * 150 / 530)
    v = out[out.parent_id == "V"]
    assert v["unit_id"].tolist() == ["V"] and v["count"].sum() == 500   # no fine data: passes through


def test_fallback_to_total():
    counts = pd.DataFrame({"unit_id": ["U"], "group_id": ["x"], "count": [40.0], "fcat": ["NOPE"]})
    _, fine = _data()
    out = F.disaggregate(counts, fine)
    assert set(out.fcat_used) == {"_T"}
    assert np.isclose(out.set_index("unit_id")["count"]["s3"], 40 * 300 / 600)


def test_quantum_chunks_keep_totals_and_follow_weights():
    counts = pd.DataFrame({"unit_id": ["U"], "group_id": ["x"], "count": [10_000.0], "fcat": ["IT"]})
    fine = pd.DataFrame({"fine_id": [f"s{i}" for i in range(500)], "parent_id": "U", "fcat": "IT",
                         "count": np.r_[np.full(250, 1.0), np.full(250, 3.0)]})
    out = F.disaggregate(counts, fine, quantum=5)
    assert np.isclose(out["count"].sum(), 10_000.0)
    assert len(out) <= 500
    hi = out[out.unit_id.str[1:].astype(int) >= 250]["count"].sum()
    assert 0.7 < hi / 10_000 < 0.8                        # expected 0.75
    assert out.equals(F.disaggregate(counts, fine, quantum=5))  # deterministic


def test_replace_units_clips_and_keeps_rest():
    units = gpd.GeoDataFrame({"unit_id": ["U", "V"], "name": ["U", "V"], "admin_level": [2, 2], "source_pop": [1, 1]},
                             geometry=[box(0, 0, 2, 2), box(2, 0, 4, 2)], crs=4326)
    fine = gpd.GeoDataFrame({"fine_id": ["a", "b"], "parent_id": ["U", "U"], "name": ["a", "b"], "source_pop": [1, 1]},
                            geometry=[box(0, 0, 1, 2.5), box(1, 0, 1.5, 2)], crs=4326)
    assert F.assign_parent(fine, units).tolist() == ["U", "U"]
    out = F.replace_units(units, fine)
    assert set(out.unit_id) == {"V", "a", "b", "U~rest"}
    assert out.set_index("unit_id").loc["a"].geometry.bounds[3] == 2      # clipped to the parent
    assert set(out.rescale_group) == {"U", "V"}


def test_origin_group():
    assert F.origin_group("ROU", "eu27_2020") == "1"
    assert F.origin_group("MAR", "eu27_2020") == "0"
    assert F.origin_group("SWE", "ssb_world_region") == "G11"
    assert F.origin_group("TUR", "dst_western") == "0"
    assert F.origin_group("XXX", "eu27_2020") is None
