import pytest
from fastapi.routing import APIRouter, routing
from starlette.routing import Route as StarletteRoute

# Simple HTTP endpoint for APIRoute tests
async def http_endpoint():
    return {"msg": "ok"}

# Simple sync endpoint for Starlette Route tests
def sync_endpoint(request):
    return {"msg": "sync"}

# Simple WebSocket endpoint for WebSocketRoute tests
async def websocket_endpoint(websocket):
    await websocket.accept()
    await websocket.close()


def test_include_router_with_websocket_route():
    """Include a router that only contains a WebSocketRoute.
    The removed block in the commit used to add the websocket route; after the
    change it should be ignored without raising.
    """
    child = APIRouter()
    # Add a websocket route to the child router
    child.add_websocket_route("/ws", websocket_endpoint, name="ws")
    parent = APIRouter()
    # This call exercises the loop where the removed ``elif isinstance(route, routing.WebSocketRoute)``
    # would have been executed. No exception should be raised.
    parent.include_router(child)


def test_include_router_with_api_route_and_prefix():
    """Include a router that contains a normal APIRoute with a non‑empty prefix.
    This exercises the ``if isinstance(route, APIRoute)`` branch and the prefix
    handling logic.
    """
    child = APIRouter()
    child.get("/items", http_endpoint, name="items")
    parent = APIRouter()
    # Prefix starts with '/' and does not end with '/' to satisfy the assertions.
    parent.include_router(child, prefix="/api")


def test_include_router_with_starlette_route():
    """Include a router that contains a raw Starlette ``Route`` instance.
    This exercises the ``elif isinstance(route, routing.Route)`` branch.
    """
    child = APIRouter()
    # Directly append a Starlette Route to the child router's routes list.
    child.routes.append(StarletteRoute("/raw", sync_endpoint, methods=["GET"], name="raw"))
    parent = APIRouter()
    parent.include_router(child)
