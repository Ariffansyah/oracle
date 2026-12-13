import io
import os
import tempfile

import pytest

# Import the internal modules from the bundled matplotlib copy.
# The package root is assumed to be ``lib.matplotlib`` as per the repository layout.
from lib.matplotlib.backend_bases import _get_renderer, RendererBase
from lib.matplotlib.figure import Figure


def _dummy_draw_path(*args, **kwargs):
    """A placeholder draw_path implementation used only for type checking.
    The real renderer will provide its own implementation; we never call it
    directly in the tests except to verify that it has been replaced by a lambda.
    """
    return None


def test_get_renderer_default():
    """Calling ``_get_renderer`` without ``draw_disabled`` should return a renderer
    whose drawing methods are the original implementations (i.e. not the lambda
    no‑ops introduced by the new code path)."""
    fig = Figure()
    # Obtain a renderer using the default behaviour.
    renderer = _get_renderer(fig)

    # Find a representative drawing method on the renderer.
    draw_methods = [name for name in dir(RendererBase) if name.startswith("draw_")]
    assert draw_methods, "RendererBase should expose at least one draw_* method"
    method_name = draw_methods[0]
    method = getattr(renderer, method_name)

    # The method should not be the lambda injected when ``draw_disabled`` is True.
    # Lambdas have the name '<lambda>'.
    assert getattr(method, "__name__", None) != "<lambda>", (
        f"Method {method_name} should be the original implementation when "
        "draw_disabled is False"
    )

    # The method should be callable and not raise when given dummy arguments.
    # Most draw_* methods accept (renderer, *args) – we pass None placeholders.
    try:
        method(None, None, None)
    except Exception as exc:
        pytest.fail(f"Calling {method_name} on the renderer raised {exc!r}")


def test_get_renderer_draw_disabled():
    """When ``draw_disabled=True`` the renderer's drawing methods must be replaced
    by no‑op lambdas that simply return ``None`` without performing any work."""
    fig = Figure()
    renderer = _get_renderer(fig, draw_disabled=True)

    # Pick a drawing method name as before.
    draw_methods = [name for name in dir(RendererBase) if name.startswith("draw_")]
    assert draw_methods, "RendererBase should expose at least one draw_* method"
    method_name = draw_methods[0]
    method = getattr(renderer, method_name)

    # The method should now be a lambda (its __name__ is '<lambda>').
    assert getattr(method, "__name__", None) == "<lambda>", (
        f"Method {method_name} should be replaced by a no‑op lambda when "
        "draw_disabled is True"
    )

    # Calling the lambda should return None and not raise.
    result = method(None, None, None)
    assert result is None, "The no‑op lambda should return None"

    # Also verify that the special group methods are replaced.
    for special in ("open_group", "close_group"):
        special_method = getattr(renderer, special)
        assert getattr(special_method, "__name__", None) == "<lambda>", (
            f"{special} should be replaced by a no‑op lambda"
        )
        assert special_method() is None
