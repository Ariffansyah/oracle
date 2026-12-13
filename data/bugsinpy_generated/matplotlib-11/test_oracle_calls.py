import builtins
import types

# Import the classes to be tested from the project's package
from lib.matplotlib.text import Text, Annotation
from lib.matplotlib.transforms import Bbox

# Minimal dummy objects to satisfy the Text/Annotation internals
class DummyFigure:
    def __init__(self, dpi=100):
        self.dpi = dpi
        # In the real library this would hold a cached renderer after a draw.
        self._cachedRenderer = None

class DummyTransform:
    def transform(self, xy):
        # Identity transform – returns the input unchanged
        return xy

# ---------------------------------------------------------------------------
# Test 1: Text.get_window_extent when the artist is not visible.
# ---------------------------------------------------------------------------
def test_text_get_window_extent_not_visible():
    fig = DummyFigure()
    txt = Text(0, 0, "sample")
    # Attach the dummy figure manually (the real library would do this via
    # add_artist / set_figure).
    txt.figure = fig
    txt.set_visible(False)
    # The call should return a unit Bbox without raising.
    _ = txt.get_window_extent()

# ---------------------------------------------------------------------------
# Test 2: Empty text branch with an explicit dpi argument.
# ---------------------------------------------------------------------------
def test_text_get_window_extent_empty_text_with_dpi():
    fig = DummyFigure(dpi=72)
    txt = Text(0, 0, "")
    txt.figure = fig
    # Monkey‑patch the method that would otherwise need a full renderer.
    txt._get_xy_display = lambda: (10.0, 20.0)
    original_dpi = fig.dpi
    # Pass a custom dpi – the function should temporarily change the figure's
    # dpi and then restore it before returning.
    _ = txt.get_window_extent(dpi=144)
    assert fig.dpi == original_dpi

# ---------------------------------------------------------------------------
# Test 3: Non‑empty text with a custom dpi, exercising the layout path.
# ---------------------------------------------------------------------------
def test_text_get_window_extent_nonempty_with_dpi():
    fig = DummyFigure(dpi=96)
    txt = Text(0, 0, "hello")
    txt.figure = fig
    # Provide lightweight stand‑ins for the heavy internal calls.
    txt._get_layout = lambda renderer: (Bbox.from_bounds(0, 0, 2, 2), None, None)
    txt.get_unitless_position = lambda: (0.0, 0.0)
    txt.get_transform = lambda: DummyTransform()
    original_dpi = fig.dpi
    _ = txt.get_window_extent(dpi=150)
    # Ensure the temporary dpi change was reverted.
    assert fig.dpi == original_dpi

# ---------------------------------------------------------------------------
# Test 4: Annotation.get_window_extent – the method delegates to Text.
# ---------------------------------------------------------------------------
def test_annotation_get_window_extent():
    fig = DummyFigure()
    ann = Annotation(0, 0, "note")
    ann.figure = fig
    # The annotation may have an arrow; we keep it None for simplicity.
    ann.arrow_patch = None
    # The update_positions method is a no‑op for the test.
    ann.update_positions = lambda renderer: None
    # Re‑use the same lightweight patches as for Text.
    ann._get_layout = lambda renderer: (Bbox.from_bounds(0, 0, 1, 1), None, None)
    ann.get_unitless_position = lambda: (0.0, 0.0)
    ann.get_transform = lambda: DummyTransform()
    # The call should succeed and return a Bbox (union of a single box).
    _ = ann.get_window_extent()
