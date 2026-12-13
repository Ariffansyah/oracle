import warnings
import matplotlib

# Use a non-interactive backend suitable for testing
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from lib.matplotlib.axes import _base

# Helper to create a fresh Axes object for each test
def make_axes():
    fig, ax = plt.subplots()
    # Ensure a clean state
    ax.cla()
    return fig, ax

def test_set_xlim_log_left_nonpositive():
    fig, ax = make_axes()
    # Set log scale and initial positive limits
    ax.set_xscale('log')
    ax.set_xlim(1, 10)
    # Capture warnings emitted by cbook._warn_external
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        left, right = ax.set_xlim(0, 5)
    # The left limit should fall back to the previous left (1)
    assert left == 1
    assert right == 5
    # At least one warning about non‑positive left limit should be issued
    msgs = [str(item.message) for item in w]
    assert any('non-positive left xlim' in m for m in msgs)
    plt.close(fig)

def test_set_xlim_log_right_nonpositive():
    fig, ax = make_axes()
    ax.set_xscale('log')
    ax.set_xlim(1, 10)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        left, right = ax.set_xlim(2, -3)
    # The right limit should fall back to the previous right (10)
    assert left == 2
    assert right == 10
    msgs = [str(item.message) for item in w]
    assert any('non-positive right xlim' in m for m in msgs)
    plt.close(fig)

def test_set_xlim_log_both_nonpositive():
    fig, ax = make_axes()
    ax.set_xscale('log')
    ax.set_xlim(1, 10)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        left, right = ax.set_xlim(0, -5)
    # Both limits should revert to the previous ones
    assert left == 1
    assert right == 10
    msgs = [str(item.message) for item in w]
    assert any('non-positive left xlim' in m for m in msgs)
    assert any('non-positive right xlim' in m for m in msgs)
    plt.close(fig)

def test_set_xlim_linear_left_nonpositive_no_warning():
    fig, ax = make_axes()
    ax.set_xscale('linear')
    # No prior limits needed; default is (0, 1)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        left, right = ax.set_xlim(-2, 5)
    # Limits should be set as‑is because scale is linear
    assert left == -2
    assert right == 5
    # No warnings about non‑positive limits should appear
    msgs = [str(item.message) for item in w]
    assert not any('non-positive' in m for m in msgs)
    plt.close(fig)

def test_set_xlim_log_left_none_uses_previous():
    fig, ax = make_axes()
    ax.set_xscale('log')
    # Establish known limits
    ax.set_xlim(2, 8)
    # Pass None for left; should keep previous left (2) without warning
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        left, right = ax.set_xlim(None, 5)
    assert left == 2
    assert right == 5
    msgs = [str(item.message) for item in w]
    # No non‑positive warnings should be emitted
    assert not any('non-positive' in m for m in msgs)
    plt.close(fig)
