import builtins
import types

import pytest

# Import the module and the class under test
from lib.ansible.galaxy import api as galaxy_api

# Helper to create a minimal GalaxyAPI instance with injectable behavior
class DummyGalaxyAPI(galaxy_api.GalaxyAPI):
    def __init__(self, api_server, available_api_versions):
        # Bypass the original __init__ (which may do network work) by not calling super()
        self.api_server = api_server
        self.available_api_versions = available_api_versions
        # placeholder for the method that will be monkey‑patched in each test
        self._call_galaxy = lambda url: {}


def test_fetch_role_related_pagination():
    """Exercise the pagination loop and verify the URL used for the next page.

    The first call returns a ``next_link``; the second call returns no ``next_link``.
    The test records the URLs passed to ``_call_galaxy`` and asserts that the
    second URL is built from ``self.api_server`` directly (the change introduced
    by the commit).
    """
    api_server = "https://example.com"
    available_api_versions = {"v1": "api/v1"}
    role_id = "123"
    related = "dependencies"

    # Create the dummy instance
    gal = DummyGalaxyAPI(api_server, available_api_versions)

    # Record the URLs that the instance receives
    called_urls = []

    # Define a side‑effect function that mimics the Galaxy API pagination
    def fake_call_galaxy(url):
        called_urls.append(url)
        if len(called_urls) == 1:
            # First request – return a page with a next_link
            return {"results": ["first"], "next_link": "/api/v1/roles/123/dependencies?page=2"}
        else:
            # Second request – final page, no next_link
            return {"results": ["second"]}

    # Inject the fake implementation
    gal._call_galaxy = fake_call_galaxy

    # Call the method under test
    results = gal.fetch_role_related(related, role_id)

    # Verify that both pages were concatenated
    assert results == ["first", "second"]

    # The first URL should be the fully‑qualified initial request
    expected_first = galaxy_api._urljoin(
        api_server,
        available_api_versions["v1"],
        "roles",
        role_id,
        related,
        "?page_size=50",
    )
    assert called_urls[0] == expected_first

    # The second URL must be built from ``api_server`` + the raw ``next_link``
    expected_second = galaxy_api._urljoin(api_server, "/api/v1/roles/123/dependencies?page=2")
    assert called_urls[1] == expected_second


def test_fetch_role_related_exception(monkeypatch):
    """Trigger an exception inside ``fetch_role_related`` and ensure it is caught.

    The function should swallow the exception, return an empty list and emit a
    ``display.vvvv`` message (the change from ``display.warning`` to ``vvvv``).
    """
    api_server = "https://example.com"
    available_api_versions = {"v1": "api/v1"}
    role_id = "999"
    related = "authors"

    gal = DummyGalaxyAPI(api_server, available_api_versions)

    # Make _call_galaxy raise an exception immediately
    def raise_error(url):
        raise RuntimeError("simulated failure")

    gal._call_galaxy = raise_error

    # Capture the message sent to display.vvvv
    captured = {}

    def fake_vvvv(message):
        captured["msg"] = message

    monkeypatch.setattr(galaxy_api, "display", types.SimpleNamespace(vvvv=fake_vvvv))

    # Execute the method – it should handle the exception and return []
    results = gal.fetch_role_related(related, role_id)
    assert results == []

    # Verify that a message was emitted and contains the role_id and related name
    assert "Unable to retrive role" in captured["msg"]
    assert role_id in captured["msg"]
    assert related in captured["msg"]
