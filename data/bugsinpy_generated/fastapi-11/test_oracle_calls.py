import pytest

# Import the function under test and required utilities from the FastAPI package
from fastapi.dependencies import utils as dep_utils
from fastapi.dependencies.models import Shape
from fastapi.params import Body
from pydantic import BaseModel

# Helper class mimicking the internal ``Field`` structure used by FastAPI.
# Only the attributes accessed by ``is_scalar_field`` are needed.
class DummyField:
    def __init__(self, shape, type_, schema=None, sub_fields=None):
        self.shape = shape
        self.type_ = type_
        self.schema = schema
        # ``sub_fields`` is retained for completeness – the new implementation
        # ignores it, but older code relied on it. Supplying it ensures the test
        # covers the change where the attribute is no longer consulted.
        self.sub_fields = sub_fields or []

# ---------------------------------------------------------------------------
# Test cases exercising each logical branch of the new implementation.
# ---------------------------------------------------------------------------

def test_is_scalar_field_all_conditions_true():
    """All checks pass – the function should return ``True``.

    * ``shape`` is ``Shape.SINGLETON``.
    * ``type_`` is a plain built‑in type (``int``) – not a ``BaseModel`` and not a
      sequence type.
    * ``schema`` is ``None`` – therefore not an instance of ``Body``.
    """
    field = DummyField(shape=Shape.SINGLETON, type_=int, schema=None)
    assert dep_utils.is_scalar_field(field) is True


def test_is_scalar_field_wrong_shape():
    """When ``shape`` is not ``SINGLETON`` the function must return ``False``.
    The other conditions are deliberately satisfied to isolate the shape check.
    """
    # Use a different shape value; FastAPI defines ``Shape.LIST`` for example.
    field = DummyField(shape=Shape.LIST, type_=int, schema=None)
    assert dep_utils.is_scalar_field(field) is False


def test_is_scalar_field_type_is_base_model():
    """A ``type_`` that subclasses ``BaseModel`` should make the function return ``False``.
    """
    class MyModel(BaseModel):
        pass

    field = DummyField(shape=Shape.SINGLETON, type_=MyModel, schema=None)
    assert dep_utils.is_scalar_field(field) is False


def test_is_scalar_field_type_is_sequence():
    """A ``type_`` that is a recognised sequence type (e.g., ``list``) must return ``False``.
    """
    field = DummyField(shape=Shape.SINGLETON, type_=list, schema=None)
    assert dep_utils.is_scalar_field(field) is False


def test_is_scalar_field_schema_is_body_instance():
    """If ``schema`` is an instance of ``fastapi.params.Body`` the result is ``False``.
    """
    body_schema = Body(default=None)
    field = DummyField(shape=Shape.SINGLETON, type_=int, schema=body_schema)
    assert dep_utils.is_scalar_field(field) is False


def test_is_scalar_field_ignores_sub_fields():
    """The new implementation no longer inspects ``sub_fields``.
    Provide a complex ``sub_fields`` structure that would have caused the old
    version to return ``False``; the new version should still evaluate only the
    top‑level attributes.
    """
    # ``sub_fields`` contains a field that fails the scalar check, but it should be ignored.
    inner_field = DummyField(shape=Shape.LIST, type_=int, schema=None)
    field = DummyField(
        shape=Shape.SINGLETON,
        type_=int,
        schema=None,
        sub_fields=[inner_field],
    )
    # All top‑level conditions are satisfied, so the result must be ``True``.
    assert dep_utils.is_scalar_field(field) is True
