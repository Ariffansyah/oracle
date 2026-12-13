import numpy as np
from lib.matplotlib import transforms

def test_nonsingular_int8_overflow():
    # Values that cause overflow in np.int8 arithmetic.
    vmin = np.int8(-128)
    vmax = np.int8(127)
    # Call the function; the result will be recorded.
    _ = transforms.nonsingular(vmin, vmax)

def test_nonsingular_swapped_increasing_false():
    # vmax < vmin triggers swapping; increasing=False should swap back at end.
    vmin = 5
    vmax = 3
    _ = transforms.nonsingular(vmin, vmax, increasing=False)

def test_nonsingular_nonfinite():
    # Non-finite inputs should return -expander, expander.
    vmin = np.nan
    vmax = 1.0
    _ = transforms.nonsingular(vmin, vmax)

def test_nonsingular_zero_interval():
    # Both endpoints zero should trigger expansion to +/-expander.
    vmin = 0.0
    vmax = 0.0
    _ = transforms.nonsingular(vmin, vmax)

def test_nonsingular_small_interval():
    # Very small interval relative to maxabsvalue triggers tiny expansion.
    vmin = 1e-16
    vmax = 2e-16
    _ = transforms.nonsingular(vmin, vmax)
