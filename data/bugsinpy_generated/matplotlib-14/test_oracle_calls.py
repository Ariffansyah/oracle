import pytest

# Import the Text class and FontProperties from the project's modules
from lib.matplotlib.text import Text
from lib.matplotlib.font_manager import FontProperties


def test_update_with_bbox_and_fontproperties():
    """Call Text.update with both ``bbox`` and ``fontproperties`` keys.
    This exercises the new code path where ``fontproperties`` is no longer
    popped before ``bbox`` handling.
    """
    txt = Text(0, 0, "sample")
    fp = FontProperties()
    bbox = {"facecolor": "red", "alpha": 0.5}
    # The method should execute without raising; any side‑effects are recorded by the test harness.
    txt.update({"fontproperties": fp, "bbox": bbox})


def test_update_with_only_fontproperties():
    """Call Text.update with only a ``fontproperties`` entry.
    The removed branch previously handled this explicitly; now it is passed
    through to ``Artist.update``.
    """
    txt = Text(1, 1, "only font")
    fp = FontProperties()
    txt.update({"fontproperties": fp})


def test_update_with_only_bbox():
    """Call Text.update with only a ``bbox`` entry.
    This ensures the new sentinel logic for ``bbox`` works correctly.
    """
    txt = Text(2, 2, "only bbox")
    bbox = {"edgecolor": "blue", "linewidth": 2}
    txt.update({"bbox": bbox})


def test_update_with_no_special_kwargs():
    """Call Text.update with an empty dict (no ``bbox`` or ``fontproperties``).
    The function should simply delegate to ``Artist.update``.
    """
    txt = Text(3, 3, "empty")
    txt.update({})
