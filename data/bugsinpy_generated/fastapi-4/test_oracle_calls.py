import fastapi.openapi.utils as utils
from fastapi.responses import JSONResponse


def test_get_openapi_path_parameters_duplicate():
    """Execute the branch where ``operation['parameters']`` is set directly.

    The original implementation deduplicated parameters by name; the new
    implementation assigns the list as‑is.  By monkey‑patching the helper that
    builds the parameter list we can provide duplicate entries and ensure the
    ``if parameters:`` block is exercised.
    """
    # ---------------------------------------------------------------------
    # Monkey‑patch helpers used inside ``get_openapi_path`` so that the call
    # runs without needing a full FastAPI app.
    # ---------------------------------------------------------------------
    utils.get_openapi_operation_metadata = lambda route, method: {}
    utils.get_flat_dependant = lambda dependant, skip_repeats: None
    utils.get_openapi_security_definitions = lambda flat_dependant: ({}, [])
    utils.get_openapi_params = lambda dependant: []

    duplicate_params = [
        {"name": "dup", "in": "query", "required": False, "schema": {"type": "string"}},
        {"name": "dup", "in": "query", "required": False, "schema": {"type": "string"}},
    ]
    utils.get_openapi_operation_parameters = lambda all_route_params: duplicate_params
    utils.get_openapi_operation_request_body = lambda body_field, model_name_map: None

    # ---------------------------------------------------------------------
    # Minimal ``APIRoute``‑like object.  Only the attributes accessed by the
    # function are provided; the concrete type is irrelevant because the code
    # uses duck‑typing.
    # ---------------------------------------------------------------------
    class DummyRoute:
        methods = ["GET"]
        response_class = JSONResponse
        include_in_schema = True
        dependant = object()
        body_field = None
        callbacks = None
        responses = {}
        status_code = 200
        response_description = "OK"
        response_fields = {}
        response_field = None

    # ---------------------------------------------------------------------
    # Invoke the function under test.  The return value is not asserted – the
    # test harness records it together with any raised exception.
    # ---------------------------------------------------------------------
    utils.get_openapi_path(route=DummyRoute(), model_name_map={})
