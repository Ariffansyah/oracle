import pytest
import luigi.task as task_module
import luigi.parameter as parameter

# Dummy Parameter implementation matching the attributes used in get_param_values
class DummyParam:
    def __init__(self, significant=True, default=None):
        self.significant = significant
        self._default = default
        # ``is_global`` existed in older code; keep it for safety
        self.is_global = not significant

    def has_task_value(self, task_name, param_name):
        return self._default is not None

    def task_value(self, task_name, param_name):
        return self._default

# Helper to build a params list compatible with ``Task.get_param_values``
def make_params(**kwargs):
    """Create a list of (name, DummyParam) tuples.

    ``kwargs`` maps parameter name to a tuple ``(significant, default)``.
    """
    return [(name, DummyParam(significant=significant, default=default))
            for name, (significant, default) in kwargs.items()]

# ---------------------------------------------------------------------------
# 1. Positional argument is accepted when the parameter is significant
# ---------------------------------------------------------------------------
def test_positional_parameter_is_significant():
    params = make_params(foo=(True, None))
    args = ("bar",)
    kwargs = {}
    result = task_module.Task.get_param_values(params, args, kwargs)
    assert result == [("foo", "bar")]

# ---------------------------------------------------------------------------
# 2. Too many positional arguments raise UnknownParameterException when the
#    parameter is *not* significant (i.e., it is ignored for positional mapping)
# ---------------------------------------------------------------------------
def test_unknown_parameter_exception_when_non_significant():
    params = make_params(foo=(False, None))  # not significant → not a positional param
    args = ("bar",)  # this should be considered "too many"
    kwargs = {}
    with pytest.raises(parameter.UnknownParameterException) as exc:
        task_module.Task.get_param_values(params, args, kwargs)
    # The message should contain the class name and the count of allowed params (0)
    assert "takes at most 0 parameters" in str(exc.value)

# ---------------------------------------------------------------------------
# 3. DuplicateParameterException when a positional argument is also supplied via kwargs
# ---------------------------------------------------------------------------
def test_duplicate_parameter_exception():
    params = make_params(foo=(True, None))
    args = ("pos",)
    kwargs = {"foo": "kw"}
    with pytest.raises(parameter.DuplicateParameterException) as exc:
        task_module.Task.get_param_values(params, args, kwargs)
    assert "already set as a positional parameter" in str(exc.value)

# ---------------------------------------------------------------------------
# 4. UnknownParameterException for an unexpected keyword argument
# ---------------------------------------------------------------------------
def test_unknown_keyword_parameter_exception():
    params = make_params(foo=(True, None))
    args = ()
    kwargs = {"unknown": 123}
    with pytest.raises(parameter.UnknownParameterException) as exc:
        task_module.Task.get_param_values(params, args, kwargs)
    assert "unknown parameter unknown" in str(exc.value)

# ---------------------------------------------------------------------------
# 5. MissingParameterException when a required parameter has no default and is not supplied
# ---------------------------------------------------------------------------
def test_missing_parameter_exception():
    # Parameter has no default (has_task_value will return False)
    params = make_params(foo=(True, None))
    args = ()
    kwargs = {}
    with pytest.raises(parameter.MissingParameterException) as exc:
        task_module.Task.get_param_values(params, args, kwargs)
    assert "requires the 'foo' parameter to be set" in str(exc.value)
