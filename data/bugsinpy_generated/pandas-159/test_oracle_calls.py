import operator
import pandas as pd
import pandas.core.ops as ops
import pandas.testing as tm


def test_combine_frame_series_dispatch():
    """When ``ops.should_series_dispatch`` is true the method should delegate
    to ``ops.dispatch_to_series``. We monkey‑patch the two functions to force the
    dispatch path and verify that the returned value is exactly what the fake
    dispatcher returns.
    """
    df1 = pd.DataFrame([[1, 2], [3, 4]], columns=["a", "b"])
    df2 = pd.DataFrame([[5, 6], [7, 8]], columns=["a", "b"])

    # Save originals so we can restore them after the test.
    original_should = ops.should_series_dispatch
    original_dispatch = ops.dispatch_to_series
    try:
        # Force the dispatch branch.
        ops.should_series_dispatch = lambda this, other, func: True
        sentinel = "DISPATCHED"

        def fake_dispatch(this, other, _arith_op):
            # The real dispatcher would call ``_arith_op`` on each column series.
            # For the purpose of the test we just return a sentinel value.
            return sentinel

        ops.dispatch_to_series = fake_dispatch

        result = df1._combine_frame(df2, operator.add)
        assert result == sentinel
    finally:
        # Restore the original functions to avoid side effects on other tests.
        ops.should_series_dispatch = original_should
        ops.dispatch_to_series = original_dispatch


def test_combine_frame_direct():
    """When ``ops.should_series_dispatch`` is false the method should perform the
    arithmetic directly on the underlying ``numpy`` arrays. This exercises the
    code path that previously contained the ``np.errstate`` block and the call to
    ``dispatch_fill_zeros`` which were removed in the commit.
    """
    df1 = pd.DataFrame([[1, 2], [3, 4]], columns=["a", "b"])
    df2 = pd.DataFrame([[5, 6], [7, 8]], columns=["a", "b"])

    # Use the default ``should_series_dispatch`` implementation (which returns
    # ``False`` for these aligned numeric DataFrames), so the direct branch is
    # taken.
    result = df1._combine_frame(df2, operator.add)
    expected = pd.DataFrame([[6, 8], [10, 12]], columns=["a", "b"])
    tm.assert_frame_equal(result, expected)
