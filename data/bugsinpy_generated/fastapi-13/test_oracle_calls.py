import pytest
from fastapi.routing import APIRouter, APIRoute

# Simple endpoint used for all routes
def dummy_endpoint():
    return {"msg": "ok"}

def get_route_by_path(router: APIRouter, path: str) -> APIRoute:
    """Helper to fetch the first APIRoute with the given path from a router."""
    for r in router.routes:
        if isinstance(r, APIRoute) and r.path == path:
            return r
    raise ValueError(f"No APIRoute with path {path!r} found")

def test_include_router_merges_responses_when_none_provided():
    # Child router with a single route that defines its own responses
    child = APIRouter()
    child.add_api_route(
        "/test",
        dummy_endpoint,
        responses={404: {"description": "Not found"}},
    )

    parent = APIRouter()
    # Call include_router without passing a `responses` argument (defaults to None)
    parent.include_router(child)

    route = get_route_by_path(parent, "/test")
    # The merged responses should equal the child's responses because the parent started with an empty dict
    assert route.responses == {404: {"description": "Not found"}}

def test_include_router_merges_provided_and_child_responses():
    child = APIRouter()
    child.add_api_route(
        "/test",
        dummy_endpoint,
        responses={404: {"description": "Not found"}},
    )

    parent = APIRouter()
    # Provide an initial responses dict to the parent
    parent.include_router(child, responses={200: {"description": "OK"}})

    route = get_route_by_path(parent, "/test")
    # Both the parent‑provided and child‑provided responses should be present
    expected = {
        200: {"description": "OK"},
        404: {"description": "Not found"},
    }
    assert route.responses == expected

def test_include_router_accumulates_responses_across_multiple_child_routes():
    child = APIRouter()
    # First route with its own response code
    child.add_api_route(
        "/first",
        dummy_endpoint,
        responses={400: {"description": "Bad request"}},
    )
    # Second route with a different response code
    child.add_api_route(
        "/second",
        dummy_endpoint,
        responses={401: {"description": "Unauthorized"}},
    )

    parent = APIRouter()
    # No explicit `responses` argument – the function will initialise it on the first iteration
    parent.include_router(child)

    first_route = get_route_by_path(parent, "/first")
    second_route = get_route_by_path(parent, "/second")
    # After the change, the `responses` dict is accumulated across iterations, so both routes share the merged dict
    expected = {
        400: {"description": "Bad request"},
        401: {"description": "Unauthorized"},
    }
    assert first_route.responses == expected
    assert second_route.responses == expected

def test_include_router_prefix_concatenation_and_assertion():
    child = APIRouter()
    child.add_api_route("/endpoint", dummy_endpoint)

    parent = APIRouter()
    # Valid prefix – should not raise and should concatenate correctly
    parent.include_router(child, prefix="/api")
    route = get_route_by_path(parent, "/api/endpoint")
    assert route.path == "/api/endpoint"

    # Invalid prefix – missing leading slash – should raise AssertionError
    with pytest.raises(AssertionError):
        parent.include_router(child, prefix="api")
