import pytest
import pandas as pd
from pandas.core.indexes.accessors import (
    CombinedDatetimelikeProperties,
    DatetimeProperties,
    TimedeltaProperties,
    PeriodProperties,
)


def test_delegate_property_get_non_categorical():
    """Properties._delegate_property_get when the Series is not categorical.
    This exercises the branch where ``self.orig`` is ``None``.
    """
    # a simple datetime Series
    s = pd.Series(pd.date_range("2021-01-01", periods=3))
    # access a datetime property – this triggers _delegate_property_get internally
    result = s.dt.year
    # result should be a Series with the same index and the correct values
    assert isinstance(result, pd.Series)
    assert result.tolist() == [2021, 2021, 2021]
    assert result.name == s.name
    assert result.index.equals(s.index)


def test_delegate_property_get_categorical():
    """Properties._delegate_property_get when the Series is categorical.
    This exercises the newly added ``take_1d`` branch.
    """
    # create a categorical Series whose categories are datetime values
    s = pd.Series(pd.date_range("2021-01-01", periods=3)).astype("category")
    # ``s.dt`` will construct a ``Properties`` object with ``orig`` set
    result = s.dt.year
    assert isinstance(result, pd.Series)
    # the underlying values are the same as the non‑categorical case
    assert result.tolist() == [2021, 2021, 2021]
    # the index should be the original index (not the categorical codes)
    assert result.index.equals(s.index)


def test_combined_datetimelike_properties_non_categorical():
    """CombinedDatetimelikeProperties.__new__ with a plain datetime Series.
    Should return a ``DatetimeProperties`` instance.
    """
    s = pd.Series(pd.date_range("2022-01-01", periods=2))
    prop = CombinedDatetimelikeProperties(s)
    assert isinstance(prop, DatetimeProperties)


def test_combined_datetimelike_properties_categorical():
    """CombinedDatetimelikeProperties.__new__ with a categorical datetime Series.
    The categorical path (orig != None) should be exercised.
    """
    s = pd.Series(pd.date_range("2022-01-01", periods=2)).astype("category")
    prop = CombinedDatetimelikeProperties(s)
    assert isinstance(prop, DatetimeProperties)


def test_combined_datetimelike_properties_type_error():
    """Passing a non‑Series object should raise ``TypeError``.
    This hits the early ``isinstance`` guard.
    """
    with pytest.raises(TypeError):
        CombinedDatetimelikeProperties([1, 2, 3])


def test_combined_datetimelike_properties_attribute_error():
    """Passing a Series that is not datetimelike should raise ``AttributeError``.
    This exercises the final ``raise AttributeError`` branch.
    """
    s = pd.Series([1, 2, 3])  # integer Series, not datetimelike
    with pytest.raises(AttributeError):
        CombinedDatetimelikeProperties(s)
