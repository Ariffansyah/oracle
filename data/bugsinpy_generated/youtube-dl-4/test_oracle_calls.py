import pytest
from youtube_dl.jsinterp import JSInterpreter
from youtube_dl.utils import ExtractorError


def test_function_call_with_args():
    """A function call with at least one argument should be parsed correctly.
    The regex now requires ``+`` (one or more characters) for the argument list.
    """
    interpreter = JSInterpreter()
    # Stub a simple function that returns its arguments for verification
    interpreter._functions['myFunc'] = lambda args: ("result", args)
    # Provide a variable used as an argument
    local_vars = {"foo": 7}
    expr = "myFunc(1,foo)"
    result = interpreter.interpret_expression(expr, local_vars, allow_recursion=10)
    assert result == ("result", (1, 7))


def test_function_call_without_args_raises():
    """A function call with *no* arguments should no longer match the regex.
    The old implementation accepted an empty argument list (``*``), the new one
    requires at least one character (``+``). Therefore ``myFunc()`` must raise
    ``ExtractorError`` because it is not recognised as a function call.
    """
    interpreter = JSInterpreter()
    # Ensure the function is not pre‑registered; even if it were, the regex
    # would not match and the interpreter would fall through to the final error.
    with pytest.raises(ExtractorError):
        interpreter.interpret_expression("myFunc()", {}, allow_recursion=10)
