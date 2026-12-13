import pytest
import pandas as pd
from pandas.io.formats.excel import ExcelCell, CSSToExcelConverter, ExcelFormatter


def test_excelcell_initialization():
    cell = ExcelCell(row=1, col=2, val="test", style="s", mergestart=(0, 0), mergeend=(1, 1))
    assert cell.row == 1
    assert cell.col == 2
    assert cell.val == "test"
    assert cell.style == "s"
    assert cell.mergestart == (0, 0)
    assert cell.mergeend == (1, 1)


def test_css_to_excel_converter_without_inherited():
    conv = CSSToExcelConverter()
    # When no inherited CSS is supplied, the attribute should stay None
    assert conv.inherited is None


def test_css_to_excel_converter_with_inherited():
    # Provide a simple CSS string; compute_css should be called without error
    css = "font-weight: bold;"
    conv = CSSToExcelConverter(inherited=css)
    # The inherited attribute should be the result of compute_css, which is
    # expected to be a non‑empty string (or at least not the original input).
    # We only assert that it is truthy and not the raw input to ensure the
    # method was executed.
    assert conv.inherited
    assert conv.inherited != css


def test_excelformatter_without_cols():
    df = pd.DataFrame({"A": [1, 2], "B": [3, 4]})
    fmt = ExcelFormatter(df)
    # The formatter should keep the original DataFrame reference when no
    # column selection is provided.
    pd.testing.assert_frame_equal(fmt.df, df)
    assert list(fmt.columns) == ["A", "B"]


def test_excelformatter_with_all_columns_present():
    df = pd.DataFrame({"A": [1, 2], "B": [3, 4]})
    # cols matches the DataFrame columns exactly – no exception expected.
    fmt = ExcelFormatter(df, cols=["A", "B"])
    pd.testing.assert_frame_equal(fmt.df, df)
    assert list(fmt.columns) == ["A", "B"]


def test_excelformatter_with_missing_columns_raises_keyerror():
    df = pd.DataFrame({"A": [1, 2]})
    # Provide a column list that has no overlap – triggers the first KeyError.
    with pytest.raises(KeyError) as excinfo:
        ExcelFormatter(df, cols=["X", "Y"])
    assert "passes columns are not ALL present dataframe" in str(excinfo.value)


def test_excelformatter_with_partial_columns_raises_keyerror():
    df = pd.DataFrame({"A": [1, 2]})
    # Provide a column list that partially overlaps – triggers the second KeyError.
    with pytest.raises(KeyError) as excinfo:
        ExcelFormatter(df, cols=["A", "B"])
    assert "Not all names specified in 'columns' are found" in str(excinfo.value)
