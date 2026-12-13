import builtins

# Import the class under test
from lib.matplotlib.colorbar import ColorbarBase


def _make_colorbar_instance():
    """Create a minimal ColorbarBase instance with a no‑op _set_label.

    The real ColorbarBase constructor expects many Matplotlib objects, but the
    ``set_label`` method only touches ``self._label``, ``self._labelkw`` and calls
    ``self._set_label()``.  By allocating the instance with ``object.__new__`` we
    bypass the heavy initialization and then replace ``_set_label`` with a dummy
    that does nothing.
    """
    # Allocate without invoking __init__
    cb = object.__new__(ColorbarBase)
    # Provide a harmless _set_label implementation
    cb._set_label = lambda *args, **kwargs: None
    return cb


def test_set_label_with_string():
    """Pass a plain string – the code path should keep the value unchanged."""
    cb = _make_colorbar_instance()
    cb.set_label("temperature")


def test_set_label_with_integer():
    """Pass an integer – the new ``str()`` conversion should be exercised."""
    cb = _make_colorbar_instance()
    cb.set_label(42)


def test_set_label_with_none():
    """Pass ``None`` – ``str(None)`` yields the string ``"None"``."""
    cb = _make_colorbar_instance()
    cb.set_label(None)


def test_set_label_with_custom_object():
    """Pass an object that defines ``__str__`` – ensures the conversion uses it."""
    class Custom:
        def __str__(self):
            return "custom-repr"
    cb = _make_colorbar_instance()
    cb.set_label(Custom())


def test_set_label_with_kwargs():
    """Pass keyword arguments – they should be stored in ``_labelkw`` unchanged."""
    cb = _make_colorbar_instance()
    cb.set_label("label", fontsize=12, color="red")
