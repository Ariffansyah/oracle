import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from lib.matplotlib.axes._axes import Axes

# Use a non‑interactive backend to avoid GUI requirements.
matplotlib.use('Agg')


def _make_axes():
    """Create a fresh Figure and Axes for each test."""
    fig = plt.figure()
    ax = fig.add_subplot(111)
    # Ensure we are dealing with the concrete Axes subclass that implements bxp.
    assert isinstance(ax, Axes)
    return fig, ax


def _simple_stats():
    """Return a minimal bxpstats list with required keys."""
    return [{
        'med': 0.5,
        'q1': 0.2,
        'q3': 0.8,
        'whislo': 0.0,
        'whishi': 1.0,
    }]


def test_bxp_default_meanline_false_meanprops_none():
    """Meanline=False, meanprops=None – the removed property should be '' (linestyle)."""
    fig, ax = _make_axes()
    stats = _simple_stats()
    # Call bxp with defaults; this exercises line_props_with_rcdefaults.
    result = ax.bxp(stats, meanline=False, meanprops=None)
    # The function should return a dict containing a list of mean artists.
    means = result.get('means', [])
    assert len(means) == 1
    mean_line = means[0]
    # When meanline=False the removed property is 'linestyle'.
    # The code forces it to '' when meanprops is None.
    assert mean_line.get_linestyle() == ''
    plt.close(fig)


def test_bxp_meanline_true_meanprops_without_marker():
    """Meanline=True, meanprops does not contain 'marker' – marker should be set to '' ."""
    fig, ax = _make_axes()
    stats = _simple_stats()
    # Provide an explicit meanprops dict that does NOT include 'marker'.
    meanprops = {'linestyle': '--', 'color': 'red'}
    result = ax.bxp(stats, meanline=True, meanprops=meanprops)
    means = result.get('means', [])
    assert len(means) == 1
    mean_line = means[0]
    # Because meanline=True the removed property is 'marker'.
    # Since 'marker' is not in meanprops, it should be forced to ''.
    assert mean_line.get_marker() == ''
    plt.close(fig)


def test_bxp_meanline_true_meanprops_with_marker():
    """Meanline=True, meanprops contains 'marker' – marker should stay as provided."""
    fig, ax = _make_axes()
    stats = _simple_stats()
    # Provide a meanprops dict that includes a marker.
    meanprops = {'marker': 'o', 'linestyle': '--', 'color': 'green'}
    result = ax.bxp(stats, meanline=True, meanprops=meanprops)
    means = result.get('means', [])
    assert len(means) == 1
    mean_line = means[0]
    # The marker should be the one we supplied, not overwritten.
    assert mean_line.get_marker() == 'o'
    plt.close(fig)
