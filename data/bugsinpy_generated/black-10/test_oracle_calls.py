import pytest
from blib2to3.pgen2.driver import Driver

# Helper to create a Driver instance without needing a real grammar.
def make_driver():
    # The Driver class in lib2to3 expects a grammar object, but the method under test
    # does not use any instance attributes, so we can safely pass None.
    return Driver(None)


def test_space_branch_execution():
    driver = make_driver()
    # Prefix contains a space to trigger the ``elif char == ' ':`` branch.
    # The column argument is arbitrary; we use 0.
    result, remaining = driver._partially_consume_prefix(" abc", 0)
    # Ensure the call completes without error.
    assert isinstance(result, str)
    assert isinstance(remaining, str)


def test_tab_branch_execution():
    driver = make_driver()
    # Prefix starts with a tab character to trigger the ``elif char == '\t':`` branch.
    result, remaining = driver._partially_consume_prefix("\t\tdef", 0)
    assert isinstance(result, str)
    assert isinstance(remaining, str)


def test_newline_branch_execution():
    driver = make_driver()
    # Include a newline character to hit the ``elif char == '\n':`` branch.
    result, remaining = driver._partially_consume_prefix(" \nghi", 0)
    assert isinstance(result, str)
    assert isinstance(remaining, str)


def test_indent_finished_branch_execution():
    driver = make_driver()
    # The first non‑space character triggers the ``else`` branch (indent finished).
    result, remaining = driver._partially_consume_prefix("xyz", 0)
    assert isinstance(result, str)
    assert isinstance(remaining, str)


def test_lines_accumulation_and_return():
    driver = make_driver()
    # This prefix causes the driver to enter the ``wait_for_nl`` block, encounter a
    # newline, and then append the line to ``lines`` because the column condition is
    # not satisfied (column == 0).
    prefix = "abc\n   "
    result, remaining = driver._partially_consume_prefix(prefix, column=0)
    # ``result`` should contain the line up to and including the newline.
    assert result == "abc\n"
    # ``remaining`` should be the spaces after the newline.
    assert remaining == "   "
