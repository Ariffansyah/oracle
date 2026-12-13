import pandas as pd
import numpy as np
import pytest
from pandas.core.groupby.grouper import _get_grouper


def test_get_grouper_column_name_validation_path():
    # DataFrame with a simple column; the key is a column label.
    df = pd.DataFrame({"col": [1, 2, 3], "other": [4, 5, 6]})
    # Call the internal _get_grouper with a column name.
    # This should trigger the branch where obj._check_label_or_level_ambiguity is called
    # without the axis argument (as per the commit).
    grouper, exclusions, returned_obj = _get_grouper(df, key="col", axis=0, validate=True)
    # The function should return a BaseGrouper instance, the column name in exclusions,
    # and the original object.
    assert isinstance(grouper, type(df._get_axis(0))) or hasattr(grouper, "groupings")
    assert "col" in exclusions
    assert returned_obj is df


def test_get_grouper_level_reference_path():
    # DataFrame with a named index; the key is the index name, which is a level reference.
    df = pd.DataFrame({"value": [10, 20, 30]})
    df.index.name = "idx"
    # Using the index name as the grouper key should trigger the _is_level_reference branch.
    grouper, exclusions, returned_obj = _get_grouper(df, key="idx", axis=0, validate=True)
    # No exclusions should be added because the key refers to a level, not a column.
    assert exclusions == []
    # The returned object should be the original DataFrame.
    assert returned_obj is df
    # The grouper should still be a BaseGrouper (or compatible) instance.
    assert hasattr(grouper, "groupings")
