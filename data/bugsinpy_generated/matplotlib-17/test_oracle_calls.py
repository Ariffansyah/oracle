import numpy as np
from lib.matplotlib.transforms import nonsingular

def test_nonsingular_int_overflow():
    vmin = np.int64(np.iinfo(np.int64).min)
    vmax = np.int64(0)
    _ = nonsingular(vmin, vmax)

def test_nonsingular_normal_ints():
    vmin = np.int32(-5)
    vmax = np.int32(10)
    _ = nonsingular(vmin, vmax)

def test_nonsingular_swapped_not_increasing():
    _ = nonsingular(5, -5, increasing=False)
