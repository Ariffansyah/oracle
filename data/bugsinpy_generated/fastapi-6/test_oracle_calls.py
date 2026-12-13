import pytest
import asyncio
from fastapi.dependencies import utils
from starlette.datastructures import FormData
from pydantic import BaseModel, Field
from typing import List

# Helper model to obtain ModelField instances used by FastAPI
class SampleModel(BaseModel):
    items: List[int] = Field(..., alias="items")
    count: int = Field(..., alias="count")

# Retrieve the two fields; order is deterministic in __fields__ dict insertion order
_fields = list(SampleModel.__fields__.values())
field_items, field_count = _fields[0], _fields[1]

@pytest.mark.asyncio
async def test_sequence_shape_and_formdata_uses_getlist():
    """When the field shape is a sequence and the body is FormData, ``getlist``
    should be used. The returned value is passed through validation, so we expect
    the list of strings (FastAPI will later coerce them to ints)."""
    # Ensure the field retains its original shape (which is in utils.sequence_shapes)
    assert field_items.shape in utils.sequence_shapes
    # Build a FormData instance with multiple values for the ``items`` key
    form = FormData([("items", "1"), ("items", "2"), ("count", "3")])
    values, errors = await utils.request_body_to_args([field_items, field_count], form)
    # No validation errors should be produced for this simple case
    assert not errors
    # ``items`` should be a list (the raw strings, validation will later coerce)
    assert values["items"] == ["1", "2"]
    # ``count`` should be coerced to an int by pydantic validation
    assert values["count"] == 3

@pytest.mark.asyncio
async def test_type_sequence_not_shape_uses_get():
    """When the field shape is *not* a sequence but the type is a sequence, the
    new logic should fall back to ``get`` instead of ``getlist``. We monkey‑patch
    the field's ``shape`` to a value not present in ``utils.sequence_shapes`` and
    replace its ``validate`` method with a no‑op to avoid pydantic validation
    complications for this test scenario."""
    # Clone the original field to avoid contaminating other tests
    field = field_items
    # Force a shape that is not recognised as a sequence shape
    field.shape = -1  # any value not in utils.sequence_shapes
    # Ensure the type is still a sequence type (list) – this is true for the
    # original field, but we keep the check explicit for clarity.
    assert field.type_ in utils.sequence_types
    # Replace validation with a simple pass‑through to keep the test focused on
    # the request‑body handling logic.
    def dummy_validate(value, values, loc):
        return value, []
    field.validate = dummy_validate  # type: ignore[attr-defined]

    form = FormData([("items", "single"), ("count", "5")])
    values, errors = await utils.request_body_to_args([field, field_count], form)
    assert not errors
    # Because ``get`` is used, only the first value for ``items`` is returned.
    assert values["items"] == "single"
    # ``count`` validation still works (int conversion) because we did not
    # modify that field.
    assert values["count"] == 5
