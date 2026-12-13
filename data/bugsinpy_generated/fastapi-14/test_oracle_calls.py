import pytest
from fastapi.openapi import models
from pydantic import ValidationError

# Helper to create a minimal Response object
def make_response():
    return models.Response(description="ok")

# Helper to create a minimal Responses object
def make_responses():
    return models.Responses(default_response=make_response())

# SchemaBase additionalProperties tests
def test_schema_base_additional_properties_dict():
    # Previously accepted dict, still accepted
    sb = models.SchemaBase(additionalProperties={"key": "value"})
    assert isinstance(sb.additionalProperties, dict)

def test_schema_base_additional_properties_bool():
    sb = models.SchemaBase(additionalProperties=True)
    assert sb.additionalProperties is True

def test_schema_base_additional_properties_int_allowed_now():
    # After the change, an int should be accepted (any type)
    sb = models.SchemaBase(additionalProperties=42)
    assert sb.additionalProperties == 42

# Schema (subclass) additionalProperties tests
def test_schema_additional_properties_dict():
    s = models.Schema(additionalProperties={"a": 1})
    assert isinstance(s.additionalProperties, dict)

def test_schema_additional_properties_bool():
    s = models.Schema(additionalProperties=False)
    assert s.additionalProperties is False

def test_schema_additional_properties_int_allowed_now():
    s = models.Schema(additionalProperties=7)
    assert s.additionalProperties == 7

# Operation.responses tests
def test_operation_responses_with_responses_model():
    op = models.Operation(responses=make_responses())
    assert isinstance(op.responses, models.Responses)

def test_operation_responses_with_dict_of_responses():
    resp_dict = {"200": make_response()}
    op = models.Operation(responses=resp_dict)
    assert isinstance(op.responses, dict)
    assert "200" in op.responses
    assert isinstance(op.responses["200"], models.Response)

# Ensure that invalid types raise ValidationError where appropriate
def test_schema_base_additional_properties_invalid_type_raises():
    # Prior to the change, a list would be invalid; after the change it is allowed (any)
    # The current version should accept a list without error.
    sb = models.SchemaBase(additionalProperties=[1, 2, 3])
    assert sb.additionalProperties == [1, 2, 3]

def test_operation_responses_invalid_type_raises():
    with pytest.raises(ValidationError):
        models.Operation(responses=123)  # not a Responses nor a dict
