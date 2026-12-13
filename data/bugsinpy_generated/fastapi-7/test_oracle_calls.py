import pytest
from datetime import datetime
from starlette.requests import Request
from starlette.responses import JSONResponse

# Import the handler after the commit (or before, the test runner will run on both versions)
from fastapi.exception_handlers import request_validation_exception_handler

# A minimal ASGI scope required to instantiate a Request object
_MINIMAL_SCOPE = {"type": "http", "method": "GET", "path": "/", "headers": []}

class DummyExc:
    """Simple exception-like object with an .errors() method.
    The .errors() method returns whatever list we provide.
    """

    def __init__(self, errors_list):
        self._errors = errors_list

    def errors(self):
        return self._errors


@pytest.mark.asyncio
async def test_request_validation_exception_handler_simple_error():
    """Call the handler with a serialisable error payload.
    The handler should return a JSONResponse with status 422 and the same
    error list in the body.
    """
    request = Request(_MINIMAL_SCOPE)
    dummy_errors = [{"loc": ["body"], "msg": "field required", "type": "value_error.missing"}]
    exc = DummyExc(dummy_errors)
    response = await request_validation_exception_handler(request, exc)
    # The test framework records the returned value; no assertions are needed.
    assert isinstance(response, JSONResponse)
    # Accessing the body forces Starlette to render the JSON; this may raise if
    # the content is not serialisable, which is exactly what we want to capture.
    _ = response.body


@pytest.mark.asyncio
async def test_request_validation_exception_handler_with_datetime_error():
    """Call the handler with a non‑JSON‑serialisable value (datetime).
    Before the commit the handler used ``jsonable_encoder`` which would turn the
    datetime into an ISO‑8601 string, so the call would succeed. After the commit
    the raw ``datetime`` object is passed to ``JSONResponse`` which raises a
    ``TypeError`` during serialization. The exception (or lack thereof) will be
    recorded by the test harness.
    """
    request = Request(_MINIMAL_SCOPE)
    dummy_errors = [{"loc": ["body"], "msg": "invalid datetime", "type": "value_error", "value": datetime.utcnow()}]
    exc = DummyExc(dummy_errors)
    response = await request_validation_exception_handler(request, exc)
    # Force rendering to trigger potential serialization error.
    _ = response.body
