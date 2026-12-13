import pytest
from fastapi.routing import APIRouter, APIWebSocketRoute

# A minimal async endpoint that matches the signature FastAPI expects for a WebSocket route.
async def dummy_endpoint(websocket):
    return None

def test_add_api_websocket_route_without_name():
    """Call add_api_websocket_route without providing a name.
    This exercises the line that creates APIWebSocketRoute with the default ``name``
    argument (which is ``None``) and appends it to ``router.routes``.
    """
    router = APIRouter()
    # The call under test – the only line that changed in the commit.
    router.add_api_websocket_route("/ws", endpoint=dummy_endpoint)
    # Access the last route to ensure the call completed without raising.
    _ = router.routes[-1]

def test_add_api_websocket_route_with_name():
    """Call add_api_websocket_route providing an explicit ``name``.
    This also hits the changed line but with a non‑default ``name`` value, covering
    the branch where the ``name`` argument is passed through to ``APIWebSocketRoute``.
    """
    router = APIRouter()
    router.add_api_websocket_route("/ws-named", endpoint=dummy_endpoint, name="my_ws")
    _ = router.routes[-1]
