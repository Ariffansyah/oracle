import pandas as pd
import pandas.core.groupby.generic as generic
import pandas.api.types as ptypes


def test_recast_datetimelike_result_converts_object_dtype():
    # Create a DataFrame with an object dtype column containing datetime objects
    dates = [pd.Timestamp('2021-01-01'), pd.Timestamp('2021-01-02')]
    df = pd.DataFrame({
        'date_obj': dates,          # initially object dtype because we pass Python objects
        'value': [1, 2],            # int dtype
    })
    # Ensure the dtype of 'date_obj' is object before the call
    assert ptypes.is_object_dtype(df.dtypes['date_obj'])

    result = generic._recast_datetimelike_result(df)

    # The function should return a copy, not the original object
    assert result is not df
    # The numeric column should remain unchanged
    pd.testing.assert_series_equal(result['value'], df['value'])
    # The datetime column should have been converted to a proper datetime64 dtype
    assert not ptypes.is_object_dtype(result.dtypes['date_obj'])
    assert ptypes.is_datetime64_any_dtype(result.dtypes['date_obj'])
    # Values should be equal to the original timestamps
    pd.testing.assert_series_equal(result['date_obj'], pd.Series(dates))


def test_recast_datetimelike_result_no_object_dtype():
    # DataFrame with only non‑object dtypes (int and float)
    df = pd.DataFrame({
        'a': [1, 2, 3],
        'b': [0.1, 0.2, 0.3],
    })
    # Verify there are no object dtypes
    assert not any(ptypes.is_object_dtype(dt) for dt in df.dtypes)

    result = generic._recast_datetimelike_result(df)

    # The function should return a copy with identical data and dtypes
    assert result is not df
    pd.testing.assert_frame_equal(result, df)
    assert all(result.dtypes == df.dtypes)
