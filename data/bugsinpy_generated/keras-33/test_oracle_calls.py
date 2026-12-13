import builtins
import sys
import importlib

# Import the function after the module is loaded
text_module = importlib.import_module('keras.preprocessing.text')
text_to_word_sequence = text_module.text_to_word_sequence

def test_text_to_word_sequence_python2_path():
    """Execute the Python‑2 specific branch.
    The branch is taken when ``sys.version_info < (3,)`` *and* the input is an
    instance of ``unicode``.  In Python 3 the name ``unicode`` does not exist, so
    we temporarily provide it (as an alias for ``str``) and monkey‑patch
    ``sys.version_info`` to a 2‑like tuple.
    """
    # Save originals
    original_version = sys.version_info
    original_unicode = getattr(builtins, 'unicode', None)
    try:
        # Make the environment look like Python 2
        sys.version_info = (2, 7)
        builtins.unicode = str  # type: ignore[attr-defined]
        # Use a text that contains filter characters (comma and exclamation)
        result = text_to_word_sequence('Hello,World!', lower=False)
        # The result is recorded by the test harness; we do not assert here.
        _ = result
    finally:
        # Restore originals
        sys.version_info = original_version
        if original_unicode is None:
            delattr(builtins, 'unicode')
        else:
            builtins.unicode = original_unicode


def test_text_to_word_sequence_python3_path():
    """Execute the normal (Python 3) branch.
    This uses ``maketrans`` with the default ``filters`` and ``split``.
    """
    # Default split is a space; lowercasing is enabled by default.
    result1 = text_to_word_sequence('Hello,World!')
    _ = result1

    # Test with a custom split character to hit the translation logic more
    # explicitly.
    result2 = text_to_word_sequence('a,b,c', split='|')
    _ = result2
