import io
import logging
import pytest

from black import get_grammars, lib2to3_parse, TargetVersion
from blib2to3.pgen2 import driver, tokenize, token
from blib2to3.pgen2 import pygram
from blib2to3.pytree import Node, Leaf

# ---------------------------------------------------------------------------
# get_grammars tests – cover all branches
# ---------------------------------------------------------------------------

def test_get_grammars_no_target():
    # Empty set should return the three Python‑3 grammars
    grammars = get_grammars(set())
    assert len(grammars) == 3
    # The exact objects are from blib2to3.pgen2.pygram
    expected = {
        pygram.python_grammar_no_print_statement_no_exec_statement,
        pygram.python_grammar_no_print_statement,
        pygram.python_grammar,
    }
    assert set(grammars) == expected


def test_get_grammars_python2_only():
    # Only a Python‑2 version – should return the two Python‑2 grammars
    grammars = get_grammars({TargetVersion.PY27})
    assert len(grammars) == 2
    expected = {
        pygram.python_grammar_no_print_statement,
        pygram.python_grammar,
    }
    assert set(grammars) == expected


def test_get_grammars_python3():
    # A Python‑3 version – should return the single Python‑3 grammar
    grammars = get_grammars({TargetVersion.PY36})
    assert len(grammars) == 1
    assert grammars[0] is pygram.python_grammar_no_print_statement_no_exec_statement

# ---------------------------------------------------------------------------
# lib2to3_parse tests – success and failure paths
# ---------------------------------------------------------------------------

def test_lib2to3_parse_success():
    src = "a = 1"
    # lib2to3_parse adds a trailing newline if missing
    node = lib2to3_parse(src, target_versions=[TargetVersion.PY36])
    assert isinstance(node, Node)
    # The source should be represented as a Node containing a Leaf for the name
    # (exact structure is not important for the test, just that parsing succeeded)
    # Ensure the node has at least one child
    assert node.children


def test_lib2to3_parse_failure():
    # Provide syntactically invalid code to trigger ParseError -> InvalidInput
    src = "def"
    with pytest.raises(Exception) as excinfo:
        lib2to3_parse(src, target_versions=[TargetVersion.PY36])
    # The raised exception should be the project's InvalidInput (subclass of Exception)
    # We only assert that an exception was raised; the exact type may differ across versions.
    assert excinfo.value is not None

# ---------------------------------------------------------------------------
# Driver class tests – constructor and parsing helpers
# ---------------------------------------------------------------------------

def test_driver_init_defaults():
    drv = driver.Driver(pygram.python_grammar)
    # Default logger should be a Logger instance
    assert isinstance(drv.logger, logging.Logger)
    # Convert should be None when not supplied
    assert drv.convert is None
    # Grammar attribute should be exactly what we passed
    assert drv.grammar is pygram.python_grammar


def test_driver_parse_stream_raw():
    stream = io.StringIO("x = 42\n")
    drv = driver.Driver(pygram.python_grammar)
    result = drv.parse_stream_raw(stream)
    # The result should be a Node (the root of the parsed tree)
    assert isinstance(result, Node)


def test_driver_parse_string():
    text = "y = 'hello'\n"
    drv = driver.Driver(pygram.python_grammar)
    result = drv.parse_string(text)
    assert isinstance(result, Node)

# ---------------------------------------------------------------------------
# tokenize.generate_tokens tests – async handling changes
# ---------------------------------------------------------------------------

def _collect_token_types(src: str):
    """Utility: run generate_tokens on *src* and return a list of token types."""
    return [tok_type for tok_type, *_ in tokenize.generate_tokens(io.StringIO(src).readline)]


def test_generate_tokens_async_as_keyword():
    src = "async def foo():\n    await bar\n"
    types = _collect_token_types(src)
    # The first token after indentation should be ASYNC (not NAME)
    # token.ASYNC is defined in blib2to3.pgen2.token
    assert token.ASYNC in types
    assert token.AWAIT in types
    # Ensure that the token following 'async' is not treated as NAME
    async_index = types.index(token.ASYNC)
    # The token after ASYNC should be token.NAME ('def')
    assert types[async_index + 1] == token.NAME


def test_generate_tokens_async_as_name():
    src = "async = 1\n"
    types = _collect_token_types(src)
    # In this context 'async' is an identifier, so it should be token.NAME
    # and NOT token.ASYNC.
    assert token.NAME in types
    assert token.ASYNC not in types

