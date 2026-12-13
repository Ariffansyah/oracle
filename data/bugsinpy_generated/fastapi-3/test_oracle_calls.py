import pytest
import importlib
from fastapi.routing import serialize_response, jsonable_encoder
from pydantic import BaseModel

# Simple Pydantic model for testing
class SimpleModel(BaseModel):
    name: str = "default"
    value: int | None = None

# Dummy field object mimicking the interface used by serialize_response
class DummyField:
    def __init__(self, return_value):
        self._return_value = return_value
        # FastAPI accesses ``field.type_`` when raising ValidationError; provide it
        self.type_ = type(return_value)

    def validate(self, value, *args, **kwargs):
        # Return the pre‑determined value and no errors
        return self._return_value, None

@pytest.mark.asyncio
async def test_serialize_response_without_exclude_unset_and_with_field():
    """When ``exclude_unset`` is False the shortcut block is skipped."""
    model_instance = SimpleModel(name="test", value=42)
    dummy = DummyField(return_value=model_instance)
    result = await serialize_response(
        field=dummy,
        response_content=model_instance,
        exclude_unset=False,
        is_coroutine=True,
    )
    expected = jsonable_encoder(model_instance)
    assert result == expected

@pytest.mark.asyncio
async def test_serialize_response_exclude_unset_pydantic1_true():
    """When ``exclude_unset`` is True and PYDANTIC_1 is True the ``dict`` call uses the ``exclude_unset`` flag."""
    routing = importlib.import_module("fastapi.routing")
    original = routing.PYDANTIC_1
    routing.PYDANTIC_1 = True
    try:
        model_instance = SimpleModel(name="test", value=42)
        dummy = DummyField(return_value=model_instance)
        result = await serialize_response(
            field=dummy,
            response_content=model_instance,
            exclude_unset=True,
            is_coroutine=True,
        )
        # The function should have called ``model_instance.dict(exclude_unset=True)``
        expected_dict = model_instance.dict(exclude_unset=True)
        expected = jsonable_encoder(expected_dict)
        assert result == expected
    finally:
        routing.PYDANTIC_1 = original

@pytest.mark.asyncio
async def test_serialize_response_exclude_unset_pydantic1_false():
    """When ``exclude_unset`` is True and PYDANTIC_1 is False the ``dict`` call uses ``skip_defaults``.
    This mirrors the behaviour for older Pydantic versions.
    """
    routing = importlib.import_module("fastapi.routing")
    original = routing.PYDANTIC_1
    routing.PYDANTIC_1 = False
    try:
        model_instance = SimpleModel(name="test", value=42)
        dummy = DummyField(return_value=model_instance)
        result = await serialize_response(
            field=dummy,
            response_content=model_instance,
            exclude_unset=True,
            is_coroutine=True,
        )
        # ``skip_defaults`` is the legacy argument; it should produce the same dict as ``exclude_unset`` for this model.
        expected_dict = model_instance.dict(skip_defaults=True)
        expected = jsonable_encoder(expected_dict)
        assert result == expected
    finally:
        routing.PYDANTIC_1 = original

@pytest.mark.asyncio
async def test_serialize_response_without_field():
    """When ``field`` is ``None`` the function should simply json‑encode the content."""
    data = {"a": 1, "b": [2, 3]}
    result = await serialize_response(
        field=None,
        response_content=data,
        exclude_unset=False,
        is_coroutine=True,
    )
    expected = jsonable_encoder(data)
    assert result == expected
