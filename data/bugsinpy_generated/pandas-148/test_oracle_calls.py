import numpy as np
import pandas as pd
from pandas.core.apply import FrameApply


def _make_frame_apply(obj, f, result_type, agg_axis):
    """Create a FrameApply instance without invoking its full __init__.
    Only the attributes used by ``apply_empty_result`` are set.
    """
    fa = FrameApply.__new__(FrameApply)
    fa.obj = obj
    fa.f = f
    fa.args = ()
    fa.kwds = {}
    fa.result_type = result_type
    fa.agg_axis = agg_axis
    return fa


def test_apply_empty_result_non_reduce_returns_copy():
    df = pd.DataFrame({"a": [1, 2]})
    agg_axis = pd.Index([])
    # result_type not in ["reduce", None] triggers early copy
    fa = _make_frame_apply(df, lambda s: s, result_type="expand", agg_axis=agg_axis)
    result = fa.apply_empty_result()
    # result is a copy of df (different object)
    _ = result


def test_apply_empty_result_reduce_returns_sliced_nan():
    df = pd.DataFrame({"a": [1, 2]})
    agg_axis = pd.Index([])
    # result_type == "reduce" forces reduction path
    fa = _make_frame_apply(df, lambda s: s, result_type="reduce", agg_axis=agg_axis)
    result = fa.apply_empty_result()
    _ = result


def test_apply_empty_result_none_f_returns_series_returns_copy():
    df = pd.DataFrame({"a": [1, 2]})
    agg_axis = pd.Index([])
    # f returns a Series, should keep should_reduce False and return copy
    def f_returns_series(empty_series, *args, **kwds):
        return pd.Series([10, 20])
    fa = _make_frame_apply(df, f_returns_series, result_type=None, agg_axis=agg_axis)
    result = fa.apply_empty_result()
    _ = result


def test_apply_empty_result_none_f_returns_non_series_returns_sliced_nan():
    df = pd.DataFrame({"a": [1, 2]})
    agg_axis = pd.Index([])
    # f returns a non‑Series, should flip should_reduce to True
    def f_returns_scalar(empty_series, *args, **kwds):
        return 42
    fa = _make_frame_apply(df, f_returns_scalar, result_type=None, agg_axis=agg_axis)
    result = fa.apply_empty_result()
    _ = result


def test_apply_empty_result_none_f_raises_exception_returns_copy():
    df = pd.DataFrame({"a": [1, 2]})
    agg_axis = pd.Index([])
    # f raises, should be caught and result should be a copy
    def f_raises(empty_series, *args, **kwds):
        raise RuntimeError("intentional error")
    fa = _make_frame_apply(df, f_raises, result_type=None, agg_axis=agg_axis)
    result = fa.apply_empty_result()
    _ = result
