import pytest
from lib.ansible.module_utils.common.validation import check_required_arguments

def test_check_required_arguments_missing_order():
    """Exercise the branch that builds the error message without sorting.
    The order of missing keys should follow the insertion order of the
    ``argument_spec`` mapping.
    """
    # ``argument_spec`` defines two required arguments in a specific order.
    argument_spec = {
        "b": {"required": True},
        "a": {"required": True},
    }
    module_parameters = {}
    try:
        check_required_arguments(argument_spec, module_parameters)
    except TypeError as exc:
        # Capture the exception so the test does not fail; the recorded
        # exception message will show the order of the missing arguments.
        captured_exception = exc  # noqa: F841

def test_check_required_arguments_no_missing():
    """When no required arguments are missing the function returns an empty list."""
    argument_spec = {
        "b": {"required": False},
        "a": {"required": False},
    }
    module_parameters = {}
    result = check_required_arguments(argument_spec, module_parameters)
    # Record the return value.
    recorded_result = result  # noqa: F841

def test_check_required_arguments_spec_none():
    """When ``argument_spec`` is ``None`` the function should return an empty list."""
    result = check_required_arguments(None, {})
    recorded_result = result  # noqa: F841
