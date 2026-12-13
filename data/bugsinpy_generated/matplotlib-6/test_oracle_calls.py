import numpy as np
import matplotlib
from matplotlib import rcParams
from lib.matplotlib.axes._axes import Axes

# Ensure deterministic rcParams for the tests
rcParams['_internal.classic_mode'] = False
rcParams['scatter.edgecolors'] = 'face'

def _dummy_next_color():
    return 'b'

def test_parse_scatter_color_args_shape_1x4_mismatch_size():
    # c is a 2‑D array with a single row of RGBA values, size does NOT match xsize.
    c = np.array([[1.0, 0.0, 0.0, 1.0]])  # shape (1, 4)
    xsize = 5  # deliberately different from c.size (which is 4)
    kwargs = {}
    # Call the static method; the test harness will compare behaviour before/after commit.
    Axes._parse_scatter_color_args(c, None, kwargs, xsize, _dummy_next_color)

def test_parse_scatter_color_args_shape_1x3_mismatch_size():
    # c is a 2‑D array with a single row of RGB values, size does NOT match xsize.
    c = np.array([[0.0, 1.0, 0.0]])  # shape (1, 3)
    xsize = 4  # deliberately different from c.size (which is 3)
    kwargs = {}
    Axes._parse_scatter_color_args(c, None, kwargs, xsize, _dummy_next_color)
