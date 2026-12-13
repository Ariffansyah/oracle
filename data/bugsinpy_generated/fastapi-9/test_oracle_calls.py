import pytest
from fastapi.dependencies.utils import get_body_field
from fastapi.dependencies.models import Dependant
from fastapi import Body, Form, File, params


def test_get_body_field_no_body_params():
    """When there are no body parameters the function should return None."""
    dependant = Dependant()
    dependant.body_params = []
    result = get_body_field(dependant=dependant, name="empty")
    # The result is expected to be None; we just ensure the call completes.
    assert result is None


def test_get_body_field_single_param_without_embed():
    """A single body param without ``embed`` should be returned directly via
    ``get_schema_compatible_field``. The exact type is not asserted – we only
    need the call to succeed.
    """
    dependant = Dependant()
    # ``Body(...)`` creates a required body parameter with no embed flag.
    dependant.body_params = [Body(...)]
    result = get_body_field(dependant=dependant, name="single")
    # ``result`` should be a pydantic ``FieldInfo`` (or similar) object.
    assert result is not None


def test_get_body_field_multiple_params_default_body_schema():
    """When multiple body params are present and none are ``File`` or ``Form``,
    the function should use ``params.Body`` as the schema class.
    """
    dependant = Dependant()
    # Two required body parameters.
    dependant.body_params = [Body(...), Body(...)]
    result = get_body_field(dependant=dependant, name="multiple")
    # The ``schema`` attribute should be an instance of ``params.Body``.
    assert isinstance(result.schema, params.Body)
    # The default passed to the schema should be ``None``.
    assert result.schema.default is None


def test_get_body_field_with_file_param():
    """If any body parameter is a ``File``, the schema should be ``params.File``.
    """
    dependant = Dependant()
    # Mix a regular Body and a File parameter.
    dependant.body_params = [Body(...), File(...)]
    result = get_body_field(dependant=dependant, name="file")
    assert isinstance(result.schema, params.File)
    assert result.schema.default is None


def test_get_body_field_with_form_param():
    """If any body parameter is a ``Form`` (and none are ``File``), the schema
    should be ``params.Form``.
    """
    dependant = Dependant()
    dependant.body_params = [Body(...), Form(...)]
    result = get_body_field(dependant=dependant, name="form")
    assert isinstance(result.schema, params.Form)
    assert result.schema.default is None
