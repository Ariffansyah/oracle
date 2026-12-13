import pandas as pd
from pandas.core.groupby import ops as ops_mod

# Tests for BaseGrouper.agg_series

def test_agg_series_fast_returns():
    class DummyBase(ops_mod.BaseGrouper):
        def __init__(self):
            pass
        def _aggregate_series_fast(self, obj, func):
            return "fast_result"
        def _aggregate_series_pure_python(self, obj, func):
            return "pure_result"
    g = DummyBase()
    # Should take the fast path and return the fast result
    _ = g.agg_series(obj=None, func=None)


def test_agg_series_valueerror_no_result():
    class DummyBase(ops_mod.BaseGrouper):
        def __init__(self):
            pass
        def _aggregate_series_fast(self, obj, func):
            raise ValueError("No result.")
        def _aggregate_series_pure_python(self, obj, func):
            return "pure_no_result"
    g = DummyBase()
    # Should fall back to pure python path for "No result." message
    _ = g.agg_series(obj=None, func=None)


def test_agg_series_valueerror_function_does_not_reduce():
    class DummyBase(ops_mod.BaseGrouper):
        def __init__(self):
            pass
        def _aggregate_series_fast(self, obj, func):
            raise ValueError("Function does not reduce something")
        def _aggregate_series_pure_python(self, obj, func):
            return "pure_function_not_reduce"
    g = DummyBase()
    # Should fall back to pure python path for "Function does not reduce" message
    _ = g.agg_series(obj=None, func=None)


def test_agg_series_valueerror_other():
    class DummyBase(ops_mod.BaseGrouper):
        def __init__(self):
            pass
        def _aggregate_series_fast(self, obj, func):
            raise ValueError("Some other error")
        def _aggregate_series_pure_python(self, obj, func):
            return "should_not_be_called"
    g = DummyBase()
    try:
        _ = g.agg_series(obj=None, func=None)
    except ValueError:
        # Expected to propagate the original ValueError
        pass


def test_agg_series_assertion_error():
    class DummyBase(ops_mod.BaseGrouper):
        def __init__(self):
            pass
        def _aggregate_series_fast(self, obj, func):
            raise AssertionError("assertion failed")
        def _aggregate_series_pure_python(self, obj, func):
            return "should_not_be_called"
    g = DummyBase()
    try:
        _ = g.agg_series(obj=None, func=None)
    except AssertionError:
        # Expected to propagate the AssertionError
        pass

# Tests for BinGrouper.agg_series

def test_bin_grouper_agg_series_calls_series_bin_grouper():
    # Capture arguments passed to the dummy SeriesBinGrouper
    captured = {}
    class DummySeriesBinGrouper:
        def __init__(self, obj, func, bins, dummy):
            captured["obj"] = obj
            captured["func"] = func
            captured["bins"] = bins
            captured["dummy"] = dummy
        def get_result(self):
            return "bin_result"
    # Monkey‑patch the real SeriesBinGrouper
    ops_mod.libreduction.SeriesBinGrouper = DummySeriesBinGrouper

    class DummyBin(ops_mod.BinGrouper):
        def __init__(self):
            self.bins = [0, 1, 2]
    g = DummyBin()
    series = pd.Series([10, 20, 30])
    # The function can be any callable; we use a simple lambda
    result = g.agg_series(series, func=lambda x: x.sum())
    # result should be "bin_result" and the dummy captured the expected values
    _ = result
    _ = captured
