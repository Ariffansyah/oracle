import pandas as pd
import numpy as np


def test_corr_pearson():
    # Simple numeric DataFrame, triggers ensure_float64 for pearson
    df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
    result = df.corr(method="pearson")
    # result is recorded by the test harness
    _ = result


def test_corr_spearman():
    # Simple numeric DataFrame, triggers ensure_float64 for spearman
    df = pd.DataFrame({"x": [10, 20, 30, 40], "y": [40, 30, 20, 10]})
    result = df.corr(method="spearman")
    _ = result


def test_corr_kendall():
    # Kendall path, also uses ensure_float64 and transposes the matrix
    df = pd.DataFrame({"p": [1, 2, np.nan, 4], "q": [4, np.nan, 2, 1]})
    result = df.corr(method="kendall")
    _ = result


def test_corr_callable():
    # Callable correlation function, also goes through ensure_float64 path
    def simple_corr(a, b):
        # return a simple statistic, e.g., mean of element‑wise product
        return np.mean(a * b)

    df = pd.DataFrame({"m": [1, 2, 3], "n": [3, 2, 1]})
    result = df.corr(method=simple_corr)
    _ = result


def test_cov_all_notna_no_min():
    # No NaNs, min_periods is None – uses np.cov branch
    df = pd.DataFrame({"u": [1, 2, 3, 4], "v": [4, 3, 2, 1]})
    result = df.cov()
    _ = result


def test_cov_all_notna_min_gt_len():
    # No NaNs, but min_periods larger than number of rows – triggers nan‑filled matrix
    df = pd.DataFrame({"s": [1, 2], "t": [3, 4]})
    result = df.cov(min_periods=10)
    _ = result


def test_cov_with_nan():
    # Contains NaNs, forces the libalgos.nancorr path with ensure_float64
    df = pd.DataFrame({"a": [1, np.nan, 3, 4], "b": [np.nan, 2, 3, 4]})
    result = df.cov()
    _ = result
