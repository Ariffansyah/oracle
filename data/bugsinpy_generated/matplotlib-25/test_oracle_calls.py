import pytest
import numpy as np

# Import the EventCollection class from the project's module path.
# Adjust the import path if the package name differs.
from lib.matplotlib.collections import EventCollection


def test_eventcollection_none_positions():
    """positions=None should result in an empty segments list without error."""
    ec = EventCollection(positions=None)
    # The internal storage for segments is _segments in LineCollection.
    # It should be an empty list.
    assert hasattr(ec, "_segments")
    assert ec._segments == []


def test_eventcollection_empty_positions():
    """An empty list of positions should also yield an empty segments list."""
    ec = EventCollection(positions=[])
    assert hasattr(ec, "_segments")
    assert ec._segments == []


def test_eventcollection_2d_positions_raises():
    """A 2‑dimensional positions array should raise a ValueError."""
    positions = np.array([[1, 2], [3, 4]])
    with pytest.raises(ValueError):
        EventCollection(positions=positions)


def test_eventcollection_normal_positions():
    """A normal 1‑D positions array should create one segment per position.

    The exact geometry depends on internal calculations, but we can verify
    that the number of generated segments matches the number of input positions
    and that each segment is a sequence of two points.
    """
    positions = np.array([0.0, 1.5, -2.0])
    ec = EventCollection(positions=positions, lineoffset=0.0, linelength=2.0)
    # Ensure segments were created.
    assert hasattr(ec, "_segments")
    segments = ec._segments
    # One segment per position.
    assert len(segments) == len(positions)
    # Each segment should be an iterable of two points (each point a tuple of two floats).
    for seg in segments:
        # The segment may be a list/tuple of two points.
        assert len(seg) == 2
        for point in seg:
            # Each point should be a sequence of two numeric values.
            assert len(point) == 2
            # Verify that the values are floats (or numpy scalars convertible to float).
            float(point[0])
            float(point[1])
