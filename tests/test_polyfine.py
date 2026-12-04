import numpy as np
import pandas as pd

from pipeline import polyfine as PF


def test_weights_fold_and_copy():
    counts = pd.DataFrame({"unit_id": ["A", "A", "B"], "group_id": ["g1", "g2", "g1"], "count": [100.0, 50.0, 10.0],
                           "fcat": ["X", "Y|X", "X"]})
    fine = pd.DataFrame({"fine_id": ["a1", "a2", "a2", "b1"], "parent_id": ["A", "A", "A", "B"],
                         "fcat": ["X", "X", "_T", "_T"], "count": [3.0, 1.0, 5.0, 4.0]})
    sub_of = pd.Series([1, 2, 3], index=["a1", "a2", "b1"])
    own = np.array([0, 1, 1, 3])                   # a2 owns no cell: folded into a1
    fc, info = PF.weights(counts, fine, own, sub_of, quantum=None)
    w = fc.set_index(["sub", "group_id"])["count"]
    assert abs(w[(1, "g1")] - 100.0) < 1e-9        # 75 + 25 folded
    assert abs(w[(1, "g2")] - 50.0) < 1e-9         # Y missing in A -> X
    assert abs(w[(3, "g1")] - 10.0) < 1e-9         # no X in B -> _T
    fc2 = PF.copy_pattern(fc, "g1", ["g9"], drop_src=True)
    assert "g1" not in set(fc2.group_id) and abs(fc2[fc2.group_id == "g9"]["count"].sum() - 110e-6) < 1e-9
