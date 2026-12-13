import tokenize
import pytest

from youtube_dl.YoutubeDL import _parse_format_selection, FormatSelector, PICKFIRST


class SimpleTokens:
    """A minimal token iterator supporting restore_last_token()."""
    def __init__(self, token_list):
        self._tokens = token_list
        self._pos = 0
        self._last = None

    def __iter__(self):
        return self

    def __next__(self):
        if self._pos >= len(self._tokens):
            raise StopIteration
        self._last = self._tokens[self._pos]
        self._pos += 1
        return self._last

    def restore_last_token(self):
        """Move the iterator one step back so the last token will be read again."""
        if self._last is not None and self._pos > 0:
            self._pos -= 1
            # _last stays the same; the next __next__ will return it again


def make_tokens_for_choice_expression():
    """Create a token stream that represents the expression ``bestvideo/best``.

    The stream is deliberately simple – it only contains the tokens needed to
    trigger the ``'/'`` handling inside ``_parse_format_selection``.
    """
    return [
        (tokenize.NAME, "bestvideo", (1, 0), None, None),
        (tokenize.OP, "/", (1, 9), None, None),
        (tokenize.NAME, "best", (1, 10), None, None),
        (tokenize.ENDMARKER, "", (1, 14), None, None),
    ]


def test_parse_format_selection_with_choice_operator():
    """Exercise the code path that changed for the '/' operator.

    The test simply invokes ``_parse_format_selection`` with a token stream that
    contains a '/' operator.  No assertions are made – the test runner records
    the arguments, return value and any exception.  The purpose is to ensure the
    function executes the newly‑added ``selectors.append`` line without raising
    an error.
    """
    tokens = SimpleTokens(make_tokens_for_choice_expression())
    # The function should return a list of ``FormatSelector`` objects.
    # We store the result to make sure the call completes.
    result = _parse_format_selection(tokens)
    # Access the first selector to guarantee the object is fully materialised.
    if result:
        first = result[0]
        # Touch a couple of attributes so that any lazy properties are also
        # exercised; this does not constitute an assertion.
        _ = getattr(first, "type", None)
        _ = getattr(first, "value", None)
