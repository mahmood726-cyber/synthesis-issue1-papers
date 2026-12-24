"""Statistics helpers, on values worked by hand. Does not import or run the extractor."""
from score import cluster_interval, mcnemar_exact, prop, wilson


def test_wilson():
    lo, hi = wilson(50, 100)
    assert abs(lo - 0.40383) < 1e-4 and abs(hi - 0.59617) < 1e-4
    assert wilson(0, 0) == [None, None] and prop(0, 0)["p"] is None


def test_mcnemar():
    assert mcnemar_exact(0, 0) == 1.0
    assert abs(mcnemar_exact(1, 9) - 2 * 11 / 1024) < 1e-12
    assert mcnemar_exact(5, 5) == 1.0


def test_cluster_interval_constant():
    assert cluster_interval([("a", 1), ("a", 1), ("b", 1)], draws=200) == [1.0, 1.0]
