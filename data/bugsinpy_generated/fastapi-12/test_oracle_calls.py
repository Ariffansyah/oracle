import pytest
from fastapi.security.http import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.exceptions import HTTPException
from starlette.requests import Request

def _make_request(authorization: str | None) -> Request:
    """Create a minimal Starlette Request with an optional Authorization header."""
    headers = []
    if authorization is not None:
        # Header names and values must be bytes in the ASGI scope
        headers.append((b"authorization", authorization.encode()))
    scope = {
        "type": "http",
        "method": "GET",
        "path": "/",
        "headers": headers,
    }
    return Request(scope)

@pytest.mark.asyncio
async def test_httpbearer_non_bearer_scheme_raises_auto_error_true():
    request = _make_request("Basic abcdef")
    bearer = HTTPBearer(auto_error=True)
    with pytest.raises(HTTPException) as exc_info:
        await bearer(request)
    assert exc_info.value.status_code == 403
    assert exc_info.value.detail == "Invalid authentication credentials"

@pytest.mark.asyncio
async def test_httpbearer_non_bearer_scheme_raises_auto_error_false():
    request = _make_request("Digest something")
    bearer = HTTPBearer(auto_error=False)
    with pytest.raises(HTTPException) as exc_info:
        await bearer(request)
    assert exc_info.value.status_code == 403
    assert exc_info.value.detail == "Invalid authentication credentials"

@pytest.mark.asyncio
async def test_httpbearer_valid_bearer_returns_credentials():
    request = _make_request("Bearer mytoken123")
    bearer = HTTPBearer(auto_error=True)
    credentials = await bearer(request)
    assert isinstance(credentials, HTTPAuthorizationCredentials)
    assert credentials.scheme == "Bearer"
    assert credentials.credentials == "mytoken123"

@pytest.mark.asyncio
async def test_httpbearer_missing_auth_auto_error_true():
    request = _make_request(None)
    bearer = HTTPBearer(auto_error=True)
    with pytest.raises(HTTPException) as exc_info:
        await bearer(request)
    assert exc_info.value.status_code == 403
    assert exc_info.value.detail == "Not authenticated"

@pytest.mark.asyncio
async def test_httpbearer_missing_auth_auto_error_false():
    request = _make_request(None)
    bearer = HTTPBearer(auto_error=False)
    result = await bearer(request)
    assert result is None
