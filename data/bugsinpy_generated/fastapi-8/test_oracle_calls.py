import pytest
from fastapi.routing import APIRouter, APIRoute, APIWebSocketRoute
from starlette.routing import Route as StarletteRoute, WebSocketRoute as StarletteWebSocketRoute
from starlette.responses import Response

# Simple async endpoint used for HTTP routes
async def dummy_endpoint():
    return "ok"

# Simple async endpoint used for WebSocket routes
async def dummy_ws_endpoint(websocket):
    await websocket.accept()
    await websocket.close()

def test_add_api_route_creates_apiroute():
    router = APIRouter()
    router.add_api_route("/test", dummy_endpoint, name="test_route")
    # The last route should be an APIRoute with the given path and name
    route = router.routes[-1]
    assert isinstance(route, APIRoute)
    assert getattr(route, "path") == "/test"
    assert getattr(route, "name") == "test_route"

def test_include_router_prefix_validation_errors():
    parent = APIRouter()
    child = APIRouter()
    child.add_api_route("/child", dummy_endpoint)
    # Prefix without leading slash should raise AssertionError
    with pytest.raises(AssertionError):
        parent.include_router(child, prefix="no_slash")
    # Prefix that ends with a slash should raise AssertionError
    with pytest.raises(AssertionError):
        parent.include_router(child, prefix="/endslash/")

def test_include_router_empty_path_raises_exception():
    parent = APIRouter()
    child = APIRouter()
    # Add a route with an empty path ("") – this triggers the special check
    child.add_api_route("", dummy_endpoint, name="empty_path_route")
    with pytest.raises(Exception) as exc_info:
        parent.include_router(child)
    assert "Prefix and path cannot be both empty" in str(exc_info.value)

def test_include_router_apiroute_combines_path_and_responses():
    parent = APIRouter()
    child = APIRouter()
    # Create an APIRoute with a custom response dict
    child.add_api_route(
        "/items",
        dummy_endpoint,
        name="items",
        responses={404: {"description": "Not found"}},
    )
    # Include with a prefix and a default response class
    parent.include_router(
        child,
        prefix="/api",
        default_response_class=Response,
    )
    # The parent should now have one route with the combined path
    route = parent.routes[-1]
    assert isinstance(route, APIRoute)
    assert getattr(route, "path") == "/api/items"
    # The combined responses should contain the child's custom response
    assert 404 in route.responses
    assert route.responses[404]["description"] == "Not found"
    # The response_class should be the default we passed (Response)
    assert route.response_class is Response

def test_include_router_starlette_route_is_preserved():
    parent = APIRouter()
    child = APIRouter()
    # Directly add a Starlette Route to the child router's routes list
    starlette_route = StarletteRoute("/star", dummy_endpoint, methods=["GET"])
    child.routes.append(starlette_route)
    parent.include_router(child, prefix="/pref")
    # The parent should now contain a Starlette Route with the prefixed path
    route = parent.routes[-1]
    assert isinstance(route, StarletteRoute)
    assert getattr(route, "path") == "/pref/star"
    # Methods should be preserved
    assert set(route.methods) == {"GET"}

def test_include_router_api_websocket_route():
    parent = APIRouter()
    child = APIRouter()
    # Add an APIWebSocketRoute to the child router
    ws_route = APIWebSocketRoute("/ws", dummy_ws_endpoint, name="ws_route")
    child.routes.append(ws_route)
    parent.include_router(child, prefix="/socket")
    # The parent should now contain an APIWebSocketRoute with the combined path
    route = parent.routes[-1]
    assert isinstance(route, APIWebSocketRoute)
    assert getattr(route, "path") == "/socket/ws"
    assert getattr(route, "name") == "ws_route"

def test_include_router_starlette_websocket_route():
    parent = APIRouter()
    child = APIRouter()
    # Add a Starlette WebSocketRoute to the child router
    starlette_ws = StarletteWebSocketRoute("/ws2", dummy_ws_endpoint)
    child.routes.append(starlette_ws)
    parent.include_router(child, prefix="/ws_prefix")
    route = parent.routes[-1]
    assert isinstance(route, StarletteWebSocketRoute)
    assert getattr(route, "path") == "/ws_prefix/ws2"
