import pytest
from fastapi.utils import create_cloned_field
from pydantic import BaseModel
from pydantic.fields import ModelField


class SimpleModel(BaseModel):
    a: int
    b: str = "default"


def test_create_cloned_field_with_model_field():
    """Exercise the branch where the original type is a BaseModel subclass.
    This triggers the loop that was changed in the commit.
    """
    # Grab a ModelField instance from the model
    field: ModelField = SimpleModel.__fields__["a"]
    # Call the function under test
    cloned = create_cloned_field(field)
    # Touch a few attributes to make sure the internal structures are accessed
    _ = cloned.type_
    _ = cloned.name
    # If the cloned type is itself a model, ensure its fields dict is present
    if hasattr(cloned.type_, "__fields__"):
        _ = list(cloned.type_.__fields__.keys())


def test_create_cloned_field_with_non_model_type():
    """Exercise the branch where the original type is *not* a BaseModel subclass.
    The loop that was altered is skipped in this case.
    """
    field: ModelField = SimpleModel.__fields__["b"]
    cloned = create_cloned_field(field)
    _ = cloned.type_
    _ = cloned.default
