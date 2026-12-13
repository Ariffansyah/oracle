import argparse
import types
import pytest

from luigi.parameter import (
    Parameter,
    BoolParameter,
    ListParameter,
    MissingParameterException,
)


def test_parse_from_input_has_value():
    # Parameter with a default value should return that value when input is falsy
    p = Parameter(default="default")
    # Ensure the internal flag for having a value is set (Luigi sets this based on default)
    assert getattr(p, "has_value", False) or p.default is not None
    result = p.parse_from_input("param", None)
    assert result == "default"


def test_parse_from_input_bool():
    # BoolParameter should return False when input is falsy
    p = BoolParameter()
    result = p.parse_from_input("flag", None)
    assert result is False


def test_parse_from_input_list_default():
    # ListParameter with a default (empty list) should return that default when input is falsy
    p = ListParameter(default=[])
    result = p.parse_from_input("items", None)
    assert result == []


def test_parse_from_input_missing():
    # Parameter without a default, not bool, not list should raise MissingParameterException
    p = Parameter()
    with pytest.raises(MissingParameterException):
        p.parse_from_input("missing", None)


def test_parse_from_input_list_value():
    # ListParameter should convert a list of values into a tuple of parsed values
    p = ListParameter()
    # The default parse method just returns the string unchanged
    result = p.parse_from_input("items", ["a", "b", "c"])
    assert result == ("a", "b", "c")


def test_parse_from_input_scalar():
    # Regular Parameter should return the parsed scalar value
    p = Parameter()
    result = p.parse_from_input("scalar", "value")
    assert result == "value"


def _find_action(parser, flag):
    for action in parser._actions:
        if flag in action.option_strings:
            return action
    return None


def test_add_to_cmdline_parser_default_help():
    parser = argparse.ArgumentParser()
    p = Parameter(default="defval")
    p.add_to_cmdline_parser(parser, "my_param", "MyTask")
    action = _find_action(parser, "--my_param")
    assert action is not None
    # Help should contain the default value representation
    assert "[default: defval]" in action.help


def test_add_to_cmdline_parser_bool_action():
    parser = argparse.ArgumentParser()
    p = BoolParameter()
    p.add_to_cmdline_parser(parser, "flag", "MyTask")
    action = _find_action(parser, "--flag")
    assert action is not None
    assert action.__class__.__name__ == "_StoreTrueAction"


def test_add_to_cmdline_parser_list_action():
    parser = argparse.ArgumentParser()
    p = ListParameter()
    p.add_to_cmdline_parser(parser, "items", "MyTask")
    action = _find_action(parser, "--items")
    assert action is not None
    # argparse uses 'append' action for list‑style parameters
    assert action.__class__.__name__ == "_AppendAction"


def test_parse_from_args_updates_params():
    parser = argparse.ArgumentParser()
    args = argparse.Namespace()
    # Simulate command‑line parsing where '--value' was provided
    setattr(args, "value", "provided")
    p = Parameter()
    # Ensure parser_dest returns the attribute name used in args
    p.parser_dest = lambda param_name, task_name, glob, is_without_section=False: "value"
    params = {}
    p.parse_from_args("value", "Task", args, params)
    assert params["value"] == "provided"


def test_set_global_from_args_calls_set_and_reset():
    # Create a dummy Parameter subclass that records calls to set_global and reset_global
    class DummyParam(Parameter):
        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            self.set_calls = []
            self.reset_calls = 0
        def set_global(self, val):
            self.set_calls.append(val)
        def reset_global(self):
            self.reset_calls += 1

    p = DummyParam()
    # Force parser_dest to a known name
    p.parser_dest = lambda param_name, task_name, glob, is_without_section=False: "opt"

    # Case 1: value is truthy – should call set_global
    args_truthy = argparse.Namespace(opt="truthy")
    p.set_global_from_args("opt", "Task", args_truthy)
    assert p.set_calls == ["truthy"]
    assert p.reset_calls == 0

    # Reset call records for next case
    p.set_calls.clear()
    p.reset_calls = 0

    # Case 2: value is falsy (None) – should call reset_global
    args_falsy = argparse.Namespace(opt=None)
    p.set_global_from_args("opt", "Task", args_falsy)
    assert p.set_calls == []
    assert p.reset_calls == 1
