import numpy as np
import pytest
from lib.matplotlib import colors

def test_make_mapping_array_n_one():
    """Exercise the path where N == 1 after the commit.
    The old implementation had a special case; the new code runs the
    generic logic which may produce a different shape or raise.
    """
    N = 1
    data = [
        [0.0, 0.0, 1.0],
        [1.0, 1.0, 0.0],
    ]
    # The call itself is the recorded observation; no assertions.
    colors.makeMappingArray(N, data)

def test_make_mapping_array_normal():
    """Exercise the normal lookup‑table generation path (N > 1)."""
    N = 5
    data = [
        [0.0, 0.0, 0.2],
        [0.5, 0.5, 0.7],
        [1.0, 1.0, 0.9],
    ]
    colors.makeMappingArray(N, data)

def test_make_mapping_array_callable():
    """Exercise the branch where *data* is a callable.
    This part of the function was unchanged but is included to ensure the
    whole function is exercised.
    """
    N = 3
    func = lambda x: x ** 2
    colors.makeMappingArray(N, func)
