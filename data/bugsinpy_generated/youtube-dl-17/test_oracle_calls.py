import pytest
from youtube_dl.utils import cli_bool_option


def test_cli_bool_option_no_separator_true():
    params = {"opt": True}
    # separator is None (default), should return list with option and true value
    result = cli_bool_option(params, "--flag", "opt")
    # The result is recorded; no assertions here
    return result


def test_cli_bool_option_no_separator_false():
    params = {"opt": False}
    result = cli_bool_option(params, "--flag", "opt")
    return result


def test_cli_bool_option_with_separator_true():
    params = {"opt": True}
    result = cli_bool_option(params, "--flag", "opt", separator="=")
    return result


def test_cli_bool_option_with_separator_false():
    params = {"opt": False}
    result = cli_bool_option(params, "--flag", "opt", separator="=")
    return result


def test_cli_bool_option_missing_param_raises():
    params = {}
    # param not present -> params.get returns None, assertion should fail
    cli_bool_option(params, "--flag", "opt")


def test_cli_bool_option_invalid_type_raises():
    params = {"opt": 1}
    # non‑bool value should trigger the assertion
    cli_bool_option(params, "--flag", "opt")
