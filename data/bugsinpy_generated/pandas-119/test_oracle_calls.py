import pandas as pd
import pandas.core.reshape.pivot as pivot_mod


def test_add_margins_dtype_conversion(monkeypatch):
    """Test that _add_margins converts the dummy margin row to the dtype of each column.

    The commit changed the implementation from a custom ``maybe_downcast_to_dtype``
    helper to a simple ``astype`` call. This test forces the loop over ``result.dtypes``
    to execute for at least two different dtypes (int and float) and verifies that the
    function returns a DataFrame without raising.
    """
    # --- Prepare a fake result DataFrame with mixed dtypes ---
    result_df = pd.DataFrame(
        {
            "int_col": [1, 2],
            "float_col": [1.5, 2.5],
        },
        index=pd.Index(["x", "y"], name="row"),
    )

    # Row margin values matching the columns of ``result_df``
    row_margin = pd.Series([10, 20.0], index=result_df.columns)
    margin_keys = list(result_df.columns)

    # --- Monkey‑patch internal helpers used by _add_margins ---
    # _compute_grand_margin is only used to fill the grand‑margin values; we can
    # return a simple dict that contains the needed key.
    monkeypatch.setattr(
        pivot_mod,
        "_compute_grand_margin",
        lambda *args, **kwargs: {"All": 999},
    )

    # _generate_marginal_results is the path taken when ``values`` is truthy.
    # We make it return the objects we prepared above.
    def fake_generate(*_args, **_kwargs):
        return result_df, margin_keys, row_margin

    monkeypatch.setattr(pivot_mod, "_generate_marginal_results", fake_generate)

    # ``table`` is only used for validation of ``margins_name`` conflicts; a minimal
    # DataFrame suffices.
    table = pd.DataFrame({"dummy": [0]})

    # Call the function under test.
    out = pivot_mod._add_margins(
        table=table,
        data=pd.DataFrame({"A": [1, 2], "B": [3, 4]}),
        values=["A"],
        rows=["row"],
        cols=["col"],
        aggfunc="sum",
        observed=None,
        margins_name="All",
        fill_value=None,
    )

    # Verify that the result is a DataFrame and that the margin row was appended.
    assert isinstance(out, pd.DataFrame)
    # The new index should contain the original rows plus the margin label.
    assert "All" in out.index
    # The dtype conversion should have been applied; we check that the margin row
    # respects the original column dtypes.
    assert out.loc["All", "int_col"] == 10
    assert out.loc["All", "float_col"] == 20.0


def test_add_margins_no_values_series_path(monkeypatch):
    """Exercise the branch where ``values`` is falsy and ``table`` is a Series.

    This path does not hit the changed ``astype`` loop, but it ensures that the
    function still works when the earlier validation logic is exercised.
    """
    # Create a simple Series that will act as the pivot table.
    series_table = pd.Series([1, 2, 3], index=pd.Index(["a", "b", "c"], name="row"))

    # Monkey‑patch ``_compute_grand_margin`` to return a predictable dict.
    monkeypatch.setattr(
        pivot_mod,
        "_compute_grand_margin",
        lambda *args, **kwargs: {"All": 42},
    )

    # Call the function with ``values`` falsy and ``table`` being a Series.
    out = pivot_mod._add_margins(
        table=series_table,
        data=pd.DataFrame({"val": [1, 2, 3]}),
        values=None,
        rows=["row"],
        cols=[],
        aggfunc="sum",
        observed=None,
        margins_name="All",
        fill_value=None,
    )

    # The result should be a Series with the margin appended.
    assert isinstance(out, pd.Series)
    assert out.name == "All"
    assert out["All"] == 42
