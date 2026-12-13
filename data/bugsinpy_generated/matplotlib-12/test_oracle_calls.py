import numpy as np
import sys

# Ensure the project's matplotlib uses the Agg backend to avoid GUI requirements.
# The project lives under the "lib" package, so we import from there.
from lib.matplotlib import rcParams
rcParams["backend"] = "agg"

from lib.matplotlib.figure import Figure
from lib.matplotlib.axes._axes import Axes  # The class that defines hlines/vlines

# Helper to create a fresh Axes instance for each test.
def _new_axes():
    fig = Figure()
    # add_subplot returns an AxesSubplot which inherits from Axes.
    return fig.add_subplot(111)

def test_hlines_scalar_inputs():
    """Call hlines with scalar y, xmin, xmax to exercise the scalar‑to‑list conversion
    and the new delete_masked_points / resize logic."""
    ax = _new_axes()
    # No masking involved; all inputs are scalars.
    line = ax.hlines(y=1.5, xmin=0.0, xmax=2.0, colors="r", linestyles="solid")
    # The returned LineCollection is stored in ``line``; we do not assert anything.
    # The call itself records arguments, return value and any exception.
    del line

def test_hlines_masked_arrays_partial():
    """Call hlines with masked arrays where some points are masked.
    This triggers cbook.delete_masked_points and the resizing of xmin/xmax.
    """
    ax = _new_axes()
    y = np.ma.array([1.0, 2.0, 3.0], mask=[False, True, False])
    xmin = np.ma.array([0.0, 0.5, 1.0], mask=[False, False, True])
    xmax = np.ma.array([1.0, 1.5, 2.0], mask=[False, True, False])
    line = ax.hlines(y=y, xmin=xmin, xmax=xmax, colors="b", linestyles="dashed")
    del line

def test_hlines_all_masked():
    """All points are masked; the function should handle an empty dataset gracefully
    and skip the autoscaling block (len(y) == 0)."""
    ax = _new_axes()
    y = np.ma.array([1.0, 2.0], mask=[True, True])
    xmin = np.ma.array([0.0, 0.5], mask=[True, True])
    xmax = np.ma.array([1.0, 1.5], mask=[True, True])
    line = ax.hlines(y=y, xmin=xmin, xmax=xmax, colors="g")
    del line

def test_vlines_scalar_inputs():
    """Call vlines with scalar x, ymin, ymax to hit the scalar conversion path."""
    ax = _new_axes()
    line = ax.vlines(x=2.0, ymin=0.0, ymax=3.0, colors="m", linestyles="dashdot")
    del line

def test_vlines_masked_arrays_partial():
    """Call vlines with masked arrays, exercising delete_masked_points and resizing."""
    ax = _new_axes()
    x = np.ma.array([1.0, 2.0, 3.0], mask=[False, True, False])
    ymin = np.ma.array([0.0, 0.5, 1.0], mask=[False, False, True])
    ymax = np.ma.array([1.0, 1.5, 2.0], mask=[False, True, False])
    line = ax.vlines(x=x, ymin=ymin, ymax=ymax, colors="c", linestyles="dotted")
    del line

def test_vlines_all_masked():
    """All points masked for vlines; ensures the function copes with an empty dataset."""
    ax = _new_axes()
    x = np.ma.array([1.0, 2.0], mask=[True, True])
    ymin = np.ma.array([0.0, 0.5], mask=[True, True])
    ymax = np.ma.array([1.0, 1.5], mask=[True, True])
    line = ax.vlines(x=x, ymin=ymin, ymax=ymax, colors="k")
    del line
