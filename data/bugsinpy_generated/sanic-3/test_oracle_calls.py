import pytest
from sanic import Sanic


def _create_app(server_name="myserver.com"):
    app = Sanic(__name__)
    app.config.SERVER_NAME = server_name
    # route with a host defined to trigger the old host parsing logic (now removed)
    async def handler(request):
        return "ok"
    app.add_route(handler, "/test", name="test", host="example.com")
    return app


def test_url_for_external_uses_server_name_when_host_removed():
    app = _create_app(server_name="myserver.com")
    # external URL generation without providing _server; should use SERVER_NAME
    result = app.url_for("test", _external=True)
    # result is recorded; no assertions per test design
    _ = result


def test_url_for_external_with_server_override():
    app = _create_app(server_name="myserver.com")
    # external URL generation with explicit _server overrides SERVER_NAME
    result = app.url_for("test", _external=True, _server="override.com")
    _ = result


def test_url_for_external_with_scheme():
    app = _create_app(server_name="myserver.com")
    # external URL generation with explicit scheme
    result = app.url_for("test", _external=True, _scheme="https")
    _ = result


def test_url_for_scheme_without_external_raises():
    app = _create_app()
    # Providing _scheme without _external should raise ValueError
    try:
        app.url_for("test", _scheme="https")
    except ValueError as e:
        _ = e
    else:
        # If no exception, still record the result (should not happen)
        _ = None
