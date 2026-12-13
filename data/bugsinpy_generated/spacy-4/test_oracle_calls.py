import builtins
from spacy.cli.converters import conllu2json


def _make_input(head_value: str, morph: str = "_", iob: str = "O") -> str:
    """Create a minimal CoNLL-U formatted string with a single token.

    Parameters
    ----------
    head_value: str
        The value for the HEAD column (e.g., "0", "_", "2").
    morph: str, optional
        The FEATS column value.
    iob: str, optional
        The MISC column value (used as the iob tag).
    """
    # ID, FORM, LEMMA, UPOS, XPOS, FEATS, HEAD, DEPREL, DEPS, MISC
    token_line = f"1\tword\t_\tNOUN\t_\t{morph}\t{head_value}\tdep\t_\t{iob}"
    # Include a comment line to ensure the comment‑skipping logic runs.
    return f"# comment line\n{token_line}\n"


def test_read_conllx_head_zero():
    """HEAD == "0" should follow the *else* branch and set head to the token id."""
    input_data = _make_input("0")
    # The function returns a generator; we exhaust it to trigger processing.
    result = list(conllu2json.read_conllx(input_data))
    # No assertions – the external harness records the return value.
    builtins.print(result)  # ensure the variable is used


def test_read_conllx_head_numeric():
    """HEAD with a numeric value other than "0" should be converted to an int index."""
    input_data = _make_input("2")
    result = list(conllu2json.read_conllx(input_data))
    builtins.print(result)


def test_read_conllx_head_underscore_raises():
    """HEAD == "_" used to be treated like "0"; after the change it raises ValueError."""
    input_data = _make_input("_")
    # This call is expected to raise an exception under the new code.
    result = list(conllu2json.read_conllx(input_data))
    builtins.print(result)
