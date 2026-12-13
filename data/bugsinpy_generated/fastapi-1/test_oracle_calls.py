import pytest
from fastapi.applications import FastAPI
from fastapi.encoders import jsonable_encoder

# ---------------------------------------------------------------------------
# FastAPI route registration methods – removed parameters
# ---------------------------------------------------------------------------

def _dummy_endpoint():
    return {"msg": "ok"}


def test_fastapi_add_api_route_removed_params():
    app = FastAPI()
    # The removed parameters are passed to trigger the changed signature.
    app.add_api_route(
        "/dummy",
        _dummy_endpoint,
        response_model_exclude_defaults=False,
        response_model_exclude_none=False,
    )


def test_fastapi_get_removed_params():
    app = FastAPI()
    app.get(
        "/dummy",
        response_model_exclude_defaults=False,
        response_model_exclude_none=False,
    )


def test_fastapi_post_removed_params():
    app = FastAPI()
    app.post(
        "/dummy",
        response_model_exclude_defaults=False,
        response_model_exclude_none=False,
    )


def test_fastapi_put_removed_params():
    app = FastAPI()
    app.put(
        "/dummy",
        response_model_exclude_defaults=False,
        response_model_exclude_none=False,
    )


def test_fastapi_delete_removed_params():
    app = FastAPI()
    app.delete(
        "/dummy",
        response_model_exclude_defaults=False,
        response_model_exclude_none=False,
    )


def test_fastapi_options_removed_params():
    app = FastAPI()
    app.options(
        "/dummy",
        response_model_exclude_defaults=False,
        response_model_exclude_none=False,
    )


def test_fastapi_head_removed_params():
    app = FastAPI()
    app.head(
        "/dummy",
        response_model_exclude_defaults=False,
        response_model_exclude_none=False,
    )


def test_fastapi_patch_removed_params():
    app = FastAPI()
    app.patch(
        "/dummy",
        response_model_exclude_defaults=False,
        response_model_exclude_none=False,
    )


def test_fastapi_trace_removed_params():
    app = FastAPI()
    app.trace(
        "/dummy",
        response_model_exclude_defaults=False,
        response_model_exclude_none=False,
    )


def test_fastapi_websocket_removed_params():
    app = FastAPI()
    app.websocket(
        "/dummy",
        response_model_exclude_defaults=False,
        response_model_exclude_none=False,
    )

# ---------------------------------------------------------------------------
# jsonable_encoder – changed parameters
# ---------------------------------------------------------------------------

class _DummyModel:
    def dict(self, *args, **kwargs):
        return {"field": None}


def test_jsonable_encoder_exclude_defaults_removed():
    # Pass the now‑removed ``exclude_defaults`` argument.
    jsonable_encoder(_DummyModel(), exclude_defaults=True)


def test_jsonable_encoder_exclude_none_removed():
    # Pass the now‑removed ``exclude_none`` argument.
    jsonable_encoder(_DummyModel(), exclude_none=True)


def test_jsonable_encoder_include_none_new():
    # Use the newly added ``include_none`` argument.
    jsonable_encoder(_DummyModel(), include_none=False)
