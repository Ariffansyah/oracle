import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend for testing

import pytest
from matplotlib import pyplot as plt


def test_scatter_nonfilled_marker_forces_edgecolors_to_face():
    """Call Axes.scatter with a non‑filled marker.
    The commit forces ``edgecolors`` to ``'face'`` internally for such markers.
    This test simply exercises the code path; any exception or return value
    will be recorded by the test harness.
    """
    fig, ax = plt.subplots()
    # ``marker='x'`` is a non‑filled marker. Provide an explicit edgecolor to
    # verify that the internal logic overrides it.
    ax.scatter([0, 1, 2], [0, 1, 2], marker='x', edgecolors='red')
    plt.close(fig)


def test_scatter_filled_marker_uses_given_edgecolors():
    """Call Axes.scatter with a filled marker.
    For filled markers the new code should use the ``edgecolors`` argument as
    supplied (no forced ``'face'``). This exercises the unchanged branch.
    """
    fig, ax = plt.subplots()
    # ``marker='o'`` is a filled marker. Provide ``edgecolors='none'`` and a
    # custom ``linewidths`` list to hit the code that handles iterable
    # linewidths.
    ax.scatter([0, 1, 2], [2, 1, 0], marker='o', edgecolors='none', linewidths=[1.5, 2.0, 2.5])
    plt.close(fig)
