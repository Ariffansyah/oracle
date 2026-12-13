import pytest
import numpy as np
import pandas as pd


def test_astype_with_string_dtype():
    """Call ``Categorical.astype`` with an ExtensionDtype (StringDtype).
    Before the commit this path was handled by ``array(self, dtype=...)``;
    after the commit it falls back to ``np.array`` which raises a ``TypeError``.
    The test simply invokes the method – the recorded outcome (return value or
    exception) will be compared between the two versions.
    """
    cat = pd.Categorical(["a", "b", None])
    dtype = pd.StringDtype()
    # The call may return an array (pre‑commit) or raise TypeError (post‑commit).
    cat.astype(dtype)


def test_astype_with_categorical_dtype():
    """Call ``Categorical.astype`` with a CategoricalDtype.
    This branch existed before and after the change, ensuring the normal
    categorical conversion path is exercised.
    """
    cat = pd.Categorical(["x", "y", "z"])
    dtype = pd.CategoricalDtype()
    cat.astype(dtype)


def test_astype_integer_dtype_with_nan_raises():
    """Ensure the integer‑dtype‑with‑NaN check still raises ``ValueError``.
    This behaviour is unchanged by the commit but is part of the function
    body, so we record it as well.
    """
    cat = pd.Categorical([1, np.nan, 2])
    with pytest.raises(ValueError):
        cat.astype("int64")
