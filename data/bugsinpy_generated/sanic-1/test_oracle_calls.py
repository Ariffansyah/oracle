import pytest

# The Sanic framework is imported from the project package.
# We use the public Sanic class which resides in sanic.__init__ and forwards to sanic.app.Sanic.
from sanic import Sanic


def dummy_middleware(request):
    """A minimal middleware function used for registration tests."""
    return request


def test_register_named_response_middleware_first_insertion():
    """Exercise the code path that adds a new response‑middleware entry.

    The commit changed the collection method from ``appendleft`` to ``append``.
    By registering a middleware for a route name that is not yet present we
    trigger the ``if middleware not in self.named_response_middleware[_rn]:``
    block and therefore execute the line that was altered.
    """
    # Create a fresh Sanic application instance.
    app = Sanic("test_app_response_first")

    # Ensure the internal mapping is empty for the chosen route name.
    # (No assertions – the test harness records the state after the call.)
    _ = app.named_response_middleware.get("my_route")

    # Register the dummy middleware for a single route name, attaching it to
    # the response phase. This call hits the changed line.
    app.register_named_middleware(dummy_middleware, ["my_route"], attach_to="response")

    # Retrieve the deque that should now contain the middleware.
    _ = app.named_response_middleware.get("my_route")


def test_register_named_response_middleware_duplicate_insertion():
    """Exercise the code path where the middleware is already registered.

    The second registration of the same middleware for the same route name
    should *not* execute the ``append`` line because the ``if middleware not
    in ...`` guard fails. This ensures the changed line is not run in this
    scenario.
    """
    app = Sanic("test_app_response_duplicate")

    # First insertion – triggers the changed line.
    app.register_named_middleware(dummy_middleware, ["dup_route"], attach_to="response")

    # Second insertion – the guard prevents the line from running.
    app.register_named_middleware(dummy_middleware, ["dup_route"], attach_to="response")

    # Access the deque to capture its final state.
    _ = app.named_response_middleware.get("dup_route")
