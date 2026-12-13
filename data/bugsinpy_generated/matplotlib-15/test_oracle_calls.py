import itertools
import numpy as np
import pytest

# Import the classes from the project's matplotlib implementation
from lib.matplotlib.colors import (
    SymLogNorm,
    _ColorMapping,
    Colormap,
    LinearSegmentedColormap,
    ListedColormap,
    Normalize,
    TwoSlopeNorm,
)

# ---------------------------------------------------------------------------
# SymLogNorm tests – exercise the changed constructor, forward transform and
# inverse transform, and the removal of the ``base`` argument.
# ---------------------------------------------------------------------------

def test_symlognorm_forward_transform():
    """Call SymLogNorm.__call__ with values on both sides of linthresh.

    This triggers the masked (log) branch and the linear branch, exercising
    the new ``log = (self._linscale_adj + np.log(...))`` line.
    """
    norm = SymLogNorm(linthresh=0.03, linscale=0.03, vmin=-1.0, vmax=1.0)
    # Values: below, at, and above the linear threshold
    data = np.array([-0.1, -0.02, 0.0, 0.02, 0.1], dtype=float)
    # The call returns the transformed array (in‑place modification is also
    # performed, but we capture the return value for completeness).
    transformed = norm(data.copy())
    # Ensure the result is a NumPy array of the same shape.
    assert isinstance(transformed, np.ndarray)
    assert transformed.shape == data.shape


def test_symlognorm_inverse_transform():
    """Call SymLogNorm.inverse to exercise the new ``np.exp`` line.
    """
    norm = SymLogNorm(linthresh=0.03, linscale=0.03, vmin=-1.0, vmax=1.0)
    data = np.array([-0.2, -0.04, 0.0, 0.04, 0.2], dtype=float)
    transformed = norm(data.copy())
    # The inverse method works in‑place; we capture the returned array.
    recovered = norm.inverse(transformed.copy())
    assert isinstance(recovered, np.ndarray)
    assert recovered.shape == data.shape


def test_symlognorm_invalid_base_argument():
    """Passing ``base`` should raise a TypeError because the signature no longer
    accepts it.
    """
    with pytest.raises(TypeError):
        SymLogNorm(linthresh=0.03, linscale=0.03, vmin=-1.0, vmax=1.0, base=10)

# ---------------------------------------------------------------------------
# _ColorMapping test – ensure the new ``cache`` attribute is created.
# ---------------------------------------------------------------------------

def test_colormapping_init_creates_cache():
    mapping = {"a": 1, "b": 2}
    cm = _ColorMapping(mapping)
    assert hasattr(cm, "cache")
    assert isinstance(cm.cache, dict)
    # The cache should be empty right after construction.
    assert cm.cache == {}

# ---------------------------------------------------------------------------
# Colormap test – basic construction and attribute initialisation.
# ---------------------------------------------------------------------------

def test_colormap_basic_initialisation():
    cmap = Colormap(name="test_cmap", N=10)
    assert cmap.name == "test_cmap"
    # N is forced to int even if a float is supplied.
    cmap_float = Colormap(name="float_n", N=15.7)
    assert cmap_float.N == 15
    # Verify default attributes exist.
    assert cmap._rgba_bad == (0.0, 0.0, 0.0, 0.0)
    assert cmap._i_under == cmap.N
    assert cmap._i_over == cmap.N + 1
    assert cmap._i_bad == cmap.N + 2
    assert cmap._isinit is False

# ---------------------------------------------------------------------------
# LinearSegmentedColormap test – ensure the new ``monochrome`` flag and the
# delegation to ``Colormap.__init__`` work.
# ---------------------------------------------------------------------------

def test_linearsegmentedcolormap_initialisation():
    segmentdata = {
        "red": [(0.0, 0.0, 0.0), (1.0, 1.0, 1.0)],
        "green": [(0.0, 0.0, 0.0), (1.0, 1.0, 1.0)],
        "blue": [(0.0, 0.0, 0.0), (1.0, 1.0, 1.0)],
    }
    lsc = LinearSegmentedColormap(name="my_lsc", segmentdata=segmentdata, N=5, gamma=2.0)
    assert lsc.name == "my_lsc"
    assert lsc.N == 5
    assert lsc._segmentdata == segmentdata
    assert lsc._gamma == 2.0
    # The ``monochrome`` flag should be False for a normal segment map.
    assert lsc.monochrome is False

# ---------------------------------------------------------------------------
# ListedColormap tests – cover the different branches introduced/modified.
# ---------------------------------------------------------------------------

def test_listedcolormap_no_N_uses_len_of_colors():
    colors = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    lc = ListedColormap(colors=colors, name="no_N")
    # When N is omitted, N should become len(colors).
    assert lc.N == len(colors)
    assert lc.colors == colors
    assert lc.monochrome is False


def test_listedcolormap_string_N_repeats_color_and_sets_monochrome():
    lc = ListedColormap(colors="red", name="string_N", N=4)
    # The string should be repeated N times.
    assert lc.colors == ["red"] * 4
    assert lc.monochrome is True


def test_listedcolormap_iterable_N_handles_cycle_and_monochrome_detection():
    # Provide an iterable with a single element – should set monochrome.
    lc_single = ListedColormap(colors=[0.5], name="single_iter", N=3)
    assert lc_single.monochrome is True
    assert lc_single.colors == [0.5, 0.5, 0.5]
    # Provide an iterable with multiple elements – monochrome stays False.
    lc_multi = ListedColormap(colors=[0.1, 0.2, 0.3], name="multi_iter", N=5)
    assert lc_multi.monochrome is False
    # The colors should be cycled to length N.
    expected = list(itertools.islice(itertools.cycle([0.1, 0.2, 0.3]), 5))
    assert lc_multi.colors == expected


def test_listedcolormap_numeric_string_converted_to_float_and_monochrome():
    lc = ListedColormap(colors="0.7", name="numeric_str", N=2)
    # The string is convertible to float, resulting in a list of that float.
    assert lc.colors == [0.7, 0.7]
    assert lc.monochrome is True

# ---------------------------------------------------------------------------
# Normalize test – basic construction and attribute sanitisation.
# ---------------------------------------------------------------------------

def test_normalize_basic_initialisation():
    norm = Normalize(vmin=0.0, vmax=10.0, clip=True)
    # The attributes should be stored unchanged (the helper _sanitize_extrema
    # simply returns the value for numeric inputs).
    assert norm.vmin == 0.0
    assert norm.vmax == 10.0
    assert norm.clip is True

# ---------------------------------------------------------------------------
# TwoSlopeNorm tests – valid construction and the ValueError path.
# ---------------------------------------------------------------------------

def test_twoslopenorm_valid_initialisation():
    tsn = TwoSlopeNorm(vcenter=0.0, vmin=-5.0, vmax=5.0)
    assert tsn.vcenter == 0.0
    assert tsn.vmin == -5.0
    assert tsn.vmax == 5.0


def test_twoslopenorm_invalid_raises_valueerror():
    # vcenter >= vmax should raise.
    with pytest.raises(ValueError):
        TwoSlopeNorm(vcenter=10.0, vmin=0.0, vmax=5.0)
