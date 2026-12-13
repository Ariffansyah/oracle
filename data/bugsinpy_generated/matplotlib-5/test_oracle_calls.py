import numpy as np
from lib.matplotlib.figure import Figure
from lib.matplotlib import rcParams


def _make_axes():
    """Create a fresh Axes instance for testing."""
    fig = Figure()
    ax = fig.add_subplot(111)
    return ax, fig


def test_scatter_unfilled_marker_linewidths_none():
    """Scatter with an unfilled marker and linewidths=None.
    The commit forces linewidths to rcParams['lines.linewidth'].
    """
    ax, fig = _make_axes()
    # Use a simple unfilled marker ("x")
    coll = ax.scatter([0, 1], [0, 1], marker='x', linewidths=None)
    # Ensure resources are released
    fig.clf()


def test_scatter_unfilled_marker_linewidths_iterable_with_none():
    """Scatter with an unfilled marker and an iterable linewidths containing None.
    The old code would replace None entries; the new code ignores the iterable.
    """
    ax, fig = _make_axes()
    coll = ax.scatter([0, 1], [0, 1], marker='x', linewidths=[None, 2.0])
    fig.clf()


def test_scatter_unfilled_marker_linewidths_scalar():
    """Scatter with an unfilled marker and a scalar linewidths value.
    The new implementation should still replace it with the rcParams default.
    """
    ax, fig = _make_axes()
    coll = ax.scatter([0, 1], [0, 1], marker='x', linewidths=5.0)
    fig.clf()
