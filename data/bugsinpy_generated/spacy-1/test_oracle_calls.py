import pytest
from spacy.errors import add_codes


class DummyError:
    SOME = "some error"

# add a dunder attribute without name‑mangling
setattr(DummyError, "__special", "special error")


def test_errorswithcodes_normal():
    """Access a normal (non‑dunder) attribute via the ErrorsWithCodes proxy.
    The overridden ``__getattribute__`` should format the message.
    """
    errors = add_codes(DummyError)
    result = errors.SOME
    assert result == "[SOME] some error"


def test_errorswithcodes_dunder():
    """Access a dunder attribute (starts with ``__``) via the proxy.
    After the commit the condition is removed, so the attribute should be
    formatted rather than raising ``AttributeError``.
    """
    errors = add_codes(DummyError)
    result = errors.__special
    assert result == "[__special] special error"
