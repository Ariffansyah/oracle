import pytest

# The project contains its own copy of matplotlib under the ``lib`` package.
# Import the pyplot module from that copy to create Figure and Axes objects.
import lib.matplotlib.pyplot as plt


def test_set_xlim_shared_axes():
    """Call ``set_xlim`` on an Axes that shares its x‑axis with another.

    The removed loop in the commit iterated over ``self._shared_x_axes``
    after ``self._viewLim.intervalx`` was set.  By using a shared‑x subplot we
    ensure that the code path that used to contain the loop is exercised.
    """
    # Create a figure with two sub‑plots that share the x‑axis.
    fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True)
    # ``set_xlim`` is exercised; ``emit=False`` avoids triggering callbacks
    # which could depend on a GUI backend.
    ax1.set_xlim((0, 2), emit=False)
    # Clean up the figure.
    plt.close(fig)


def test_set_ylim_shared_axes():
    """Call ``set_ylim`` on an Axes that shares its y‑axis with another.

    Mirrors the ``set_xlim`` test but for the y‑axis.  The removed loop that
    cleared ``_stale_viewlim_y`` is exercised when the axes share the y‑axis.
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, sharey=True)
    ax1.set_ylim((0, 5), emit=False)
    plt.close(fig)


def test_set_xlim_iterable_argument():
    """Pass an iterable as the first positional argument.

    This triggers the ``if right is None and np.iterable(left):`` branch before
    reaching the code that was changed by the commit.
    """
    fig, ax = plt.subplots()
    # ``left`` is a list; ``right`` is omitted, so the function unpacks it.
    ax.set_xlim([1, 4], emit=False)
    plt.close(fig)


def test_set_xlim_xmin_conflict_raises():
    """Verify that providing both ``xmin`` and ``left`` raises ``TypeError``.

    The exception path is unrelated to the removed code but ensures full
    coverage of the function body.
    """
    fig, ax = plt.subplots()
    with pytest.raises(TypeError):
        ax.set_xlim(left=1, xmin=2)
    plt.close(fig)


def test_set_ylim_ymin_conflict_raises():
    """Verify that providing both ``ymin`` and ``bottom`` raises ``TypeError``.
    """
    fig, ax = plt.subplots()
    with pytest.raises(TypeError):
        ax.set_ylim(bottom=1, ymin=2)
    plt.close(fig)
