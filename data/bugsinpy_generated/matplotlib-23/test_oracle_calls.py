import pytest
from lib.matplotlib.figure import Figure
from lib.matplotlib.axes._axes import Axes

def test_apply_aspect_uses_inverted_transform():
    """Exercise the code path that was changed to use ``inverted().transform``.

    The test creates a minimal Figure/Axes, forces the ``adjustable`` mode to
    ``'datalim'`` and sets a non‑auto aspect ratio.  With the default data limits
    and a square figure the computed ``y_expander`` is larger than the
    ``0.005`` threshold, causing the function to reach the lines that were
    modified in the commit.
    """
    # Create a figure with a deterministic size (2" x 2").
    fig = Figure(figsize=(2, 2))
    # Add an Axes instance using the default position rectangle.
    ax = Axes(fig, [0.125, 0.11, 0.775, 0.77])
    fig.add_axes(ax)

    # Force the branch that uses ``inverted().transform``.
    ax.set_adjustable('datalim')
    # Any non‑auto aspect triggers the numeric path; ``1.0`` is fine.
    ax.set_aspect(1.0)

    # Invoke the method – it should run without raising and hit the changed
    # lines.
    ax.apply_aspect()

    # Clean up the figure to avoid side‑effects for other tests.
    fig.clf()
