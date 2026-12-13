import sys
import matplotlib

# Use a non‑interactive backend to avoid GUI requirements.
matplotlib.use('Agg')

# Ensure the project’s local copy of matplotlib is importable.
# The repository places the library under ``lib/matplotlib``.
# Adding the repository root (the directory containing ``lib``) to ``sys.path``
# makes ``import lib.matplotlib`` work.
if 'lib' not in sys.path:
    sys.path.insert(0, '.')

from lib.matplotlib import pyplot as plt


def _setup_axes():
    """Create a fresh Figure and Axes for each test.

    Returns
    -------
    tuple
        ``(fig, ax)`` where ``fig`` is a ``Figure`` instance and ``ax`` is the
        ``Axes`` object that ``plt.gca()`` will refer to.
    """
    fig = plt.figure()
    ax = fig.add_subplot(111)
    # ``plt.gca()`` now returns *ax* because it is the current axes.
    return fig, ax


def test_hlines_default_color_scalar():
    """Call ``plt.hlines`` with scalar inputs and omit the ``colors`` argument.

    This exercises the default‑value change from ``None`` to ``'k'``.
    """
    fig, ax = _setup_axes()
    # No ``colors`` argument – default should be used.
    linecol = plt.hlines(y=0.5, xmin=0.0, xmax=1.0)
    # The function returns a ``LineCollection``; we only need to ensure the call
    # completes without error.
    assert linecol is not None
    plt.close(fig)


def test_hlines_default_color_iterable():
    """Call ``plt.hlines`` with iterable inputs to hit the iterable handling.
    """
    fig, ax = _setup_axes()
    y = [0.2, 0.8]
    xmin = 0.0
    xmax = [0.5, 1.5]
    linecol = plt.hlines(y=y, xmin=xmin, xmax=xmax)
    assert linecol is not None
    plt.close(fig)


def test_vlines_default_color_scalar():
    """Call ``plt.vlines`` with scalar inputs and omit the ``colors`` argument.
    """
    fig, ax = _setup_axes()
    linecol = plt.vlines(x=0.3, ymin=0.0, ymax=1.0)
    assert linecol is not None
    plt.close(fig)


def test_vlines_default_color_iterable():
    """Call ``plt.vlines`` with iterable inputs to hit the iterable handling.
    """
    fig, ax = _setup_axes()
    x = [0.1, 0.9]
    ymin = 0.0
    ymax = [0.4, 0.6]
    linecol = plt.vlines(x=x, ymin=ymin, ymax=ymax)
    assert linecol is not None
    plt.close(fig)
