import builtins
import types

# Import the Axis class from the project's vendored matplotlib copy
from lib.matplotlib import axis as axis_mod

Axis = axis_mod.Axis

# Helper dummy classes to stand in for ticks and offset text
class DummyTick:
    def __init__(self, name):
        self.name = name
        self.applied = []

    def _apply_params(self, **kw):
        # Record the parameters this dummy tick receives
        self.applied.append(kw)

class DummyOffset:
    def __init__(self):
        self.color = None
        self.visible = None

    def set_color(self, color):
        self.color = color

    def set_visible(self, visible):
        self.visible = visible

# Helper to create a minimal Axis instance without invoking the full __init__
def make_dummy_axis():
    # Bypass __init__ – we only need the attributes used by set_tick_params
    axis = Axis.__new__(Axis)
    # Minimal state required by the method under test
    axis._major_tick_kw = {}
    axis._minor_tick_kw = {}
    axis.majorTicks = [DummyTick('major1')]
    axis.minorTicks = [DummyTick('minor1')]
    axis.offsetText = DummyOffset()
    axis.reset_ticks = lambda: None  # no‑op
    axis.stale = False
    # Provide a trivial translation that returns the kw unchanged
    axis._translate_tick_kw = lambda kw: kw
    return axis

# Monkey‑patch the cbook check used inside set_tick_params so it does not raise
axis_mod.cbook._check_in_list = lambda allowed, **kwargs: None

def test_set_tick_params_labelcolor_applies():
    """When ``labelcolor`` is passed, the offset text colour is updated."""
    ax = make_dummy_axis()
    # Call with a labelcolor – this should trigger offsetText.set_color
    ax.set_tick_params(which='major', reset=False, labelcolor='magenta')
    assert ax.offsetText.color == 'magenta'
    # Ensure the stale flag is set as the method does at the end
    assert ax.stale is True

def test_set_tick_params_without_labelcolor():
    """When ``labelcolor`` is absent, offset text colour remains unchanged."""
    ax = make_dummy_axis()
    # Pre‑set a colour to detect that it does not change
    ax.offsetText.color = 'initial'
    ax.set_tick_params(which='minor', reset=False, length=5)
    # No change to colour because ``labelcolor`` was not in the kwargs
    assert ax.offsetText.color == 'initial'
    # The dummy tick should have received the translated kwargs
    assert ax.minorTicks[0].applied == [{'length': 5}]
    # Stale flag should be True after the call
    assert ax.stale is True

def test_set_tick_params_both_axes_and_reset_false():
    """When ``which='both'`` the params are applied to both major and minor ticks."""
    ax = make_dummy_axis()
    ax.set_tick_params(which='both', reset=False, labelcolor='green', width=2)
    # Both tick lists should have received the parameters (including labelcolor)
    assert ax.majorTicks[0].applied == [{'labelcolor': 'green', 'width': 2}]
    assert ax.minorTicks[0].applied == [{'labelcolor': 'green', 'width': 2}]
    # Offset text colour should be set to the provided labelcolor
    assert ax.offsetText.color == 'green'
    # The internal dictionaries should contain the merged kwtrans
    expected_dict = {'labelcolor': 'green', 'width': 2}
    assert ax._major_tick_kw == expected_dict
    assert ax._minor_tick_kw == expected_dict
    assert ax.stale is True
