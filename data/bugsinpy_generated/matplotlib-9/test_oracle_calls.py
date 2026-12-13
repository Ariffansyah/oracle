import os, sys
import pytest

# Ensure the local copy of matplotlib in the repository is used
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LIB_PATH = os.path.join(PROJECT_ROOT, "lib")
if LIB_PATH not in sys.path:
    sys.path.insert(0, LIB_PATH)

# Import the local matplotlib after adjusting sys.path
import matplotlib.pyplot as plt
from matplotlib.projections import polar  # noqa: F401  # ensure module is loaded


def _setup_axes(theta_limits=None, r_limits=None):
    """Create a fresh Figure and PolarAxes, optionally set limits.

    Returns a tuple ``(fig, ax, renderer)`` ready for calling ``ax.draw``.
    """
    fig = plt.figure()
    ax = fig.add_subplot(111, projection="polar")
    if theta_limits is not None:
        ax.set_thetalim(*theta_limits)
    if r_limits is not None:
        ax.set_rlim(*r_limits)
    # Force a draw so the canvas has a renderer instance.
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    return fig, ax, renderer


def test_draw_swaps_theta_limits_when_min_greater_than_max():
    """Exercise the branch where ``thetamin > thetamax``.

    The commit removed a call to ``self._unstale_viewLim()``; this test
    simply ensures the ``draw`` method runs with reversed theta limits.
    """
    fig, ax, renderer = _setup_axes(theta_limits=(200, 100))  # reversed order
    # The call should not raise; it will trigger the swap logic.
    ax.draw(renderer)
    # Clean up the figure to avoid resource warnings.
    plt.close(fig)


def test_draw_full_circle_visibility_branch():
    """Exercise the branch where the view covers a full circle.

    When thetamin/​thetamax span 0‑360°, ``_is_full_circle_deg`` returns True
    and ``visible`` becomes False, causing a different ``yaxis_text_transform``.
    """
    fig, ax, renderer = _setup_axes(theta_limits=(0, 360))
    ax.draw(renderer)
    plt.close(fig)


def test_draw_inner_spine_visibility_and_width_calculation():
    """Exercise the code that updates the inner spine and wedge geometry.

    The default PolarAxes uses a ``Wedge`` patch and defines an ``inner`` spine.
    By setting a non‑zero radial range we ensure ``inner_width != 0.0`` and the
    inner spine visibility logic runs.
    """
    fig, ax, renderer = _setup_axes(r_limits=(0.2, 1.0))
    ax.draw(renderer)
    plt.close(fig)
