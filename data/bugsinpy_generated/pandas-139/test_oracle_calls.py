import pandas as pd
from pandas.core.groupby.grouper import Grouping


def _make_grouping(observed: bool) -> Grouping:
    """Create a Grouping instance that exercises the categorical branch.

    Parameters
    ----------
    observed: bool
        Passed to the Grouping constructor to trigger the observed code path.
    """
    # Simple index matching the length of the categorical data
    idx = pd.Index([0, 1, 2])

    # Categorical data – this will make ``is_categorical_dtype(self.grouper)`` True
    cat = pd.Categorical(["a", "b", "a"], categories=["a", "b"], ordered=False)

    # Instantiate the Grouping. ``name`` is left as ``None`` so that the
    # ``name=self.name`` argument that used to be passed to ``CategoricalIndex``
    # is exercised (the diff removed it).
    grp = Grouping(
        index=idx,
        grouper=cat,
        obj=None,
        name=None,
        level=None,
        sort=True,
        observed=observed,
        in_axis=False,
    )

    # Access the attributes that are created in the changed block so that the
    # code is executed during the test run.
    _ = grp._group_index
    _ = grp._labels
    return grp


def test_grouping_categorical_observed_false():
    """Exercise the categorical branch with ``observed=False``.
    The test simply constructs the object; any exception will be recorded by
    the test harness.
    """
    _make_grouping(observed=False)


def test_grouping_categorical_observed_true():
    """Exercise the categorical branch with ``observed=True``.
    This follows the alternative path that computes ``codes`` differently.
    """
    _make_grouping(observed=True)
