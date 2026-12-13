import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend for testing
import matplotlib.pyplot as plt
import numpy as np


def test_hist_with_scalar_bins():
    """Call Axes.hist with a scalar ``bins`` argument.
    This exercises the code path where the removed ``if not cbook.is_scalar_or_string``
    condition would be *False* (i.e., ``bins`` is a scalar)."""
    fig, ax = plt.subplots()
    # Simple data set
    data = [1, 2, 3, 4, 5]
    # ``bins`` is an integer (scalar) – the original removed block would not run.
    ax.hist(data, bins=5)
    plt.close(fig)


def test_hist_with_sequence_bins():
    """Call Axes.hist with a sequence ``bins`` argument.
    This exercises the code path that previously triggered the removed conversion
    (i.e., ``bins`` was *not* a scalar or string)."""
    fig, ax = plt.subplots()
    data = [0.5, 1.5, 2.5, 3.5]
    # ``bins`` is a list of bin edges – before the commit this would have been
    # converted via ``self.convert_xunits``. After the commit the conversion is
    # omitted, so we simply ensure the call succeeds.
    bin_edges = [0, 1, 2, 3, 4]
    ax.hist(data, bins=bin_edges)
    plt.close(fig)


def test_hist_with_numpy_array_bins():
    """Call Axes.hist with a NumPy array as ``bins``.
    NumPy arrays are also non‑scalar, non‑string, so they would have hit the
    removed conversion block in the previous version. This test confirms the
    current version accepts such input without error."""
    fig, ax = plt.subplots()
    data = np.array([10, 20, 30, 40])
    bin_array = np.array([0, 15, 30, 45])
    ax.hist(data, bins=bin_array)
    plt.close(fig)
