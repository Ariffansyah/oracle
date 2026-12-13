import pytest
from fastapi.routing import serialize_response
from pydantic import BaseModel

class SampleModel(BaseModel):
    name: str = "default"
    count: int = 0

def test_serialize_response_skip_defaults_true():
    """Execute the path where ``skip_defaults`` is True and the response is a ``BaseModel``.
    The removed branch used to call ``response.dict(skip_defaults=True)``; after the commit
    the value is passed directly to ``jsonable_encoder`` with the flag.
    """
    model = SampleModel(name="example", count=0)
    # The function should return a JSON‑serialisable representation without raising.
    result = serialize_response(response=model, skip_defaults=True)
    # No assertions – the test harness records the return value.
    _ = result

def test_serialize_response_skip_defaults_false():
    """Execute the same branch with ``skip_defaults`` left at its default (False)."""
    model = SampleModel(name="example", count=5)
    result = serialize_response(response=model, skip_defaults=False)
    _ = result

def test_serialize_response_with_include_set():
    """Execute the branch while providing an ``include`` set to ensure the parameter is exercised."""
    model = SampleModel(name="included", count=10)
    result = serialize_response(response=model, include={"name"}, skip_defaults=False)
    _ = result
