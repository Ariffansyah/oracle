import pytest
from typing import Set

# Import the function and the TargetVersion enum from the black package.
# The exact import path may vary depending on the project's __init__ exports.
# We try the most direct public imports first.
try:
    from black import get_grammars, TargetVersion
except ImportError:  # pragma: no cover
    # Fallback to the internal module locations if the public import fails.
    from black.black import get_grammars  # type: ignore
    from black.target_versions import TargetVersion  # type: ignore


def test_get_grammars_empty_target_versions():
    """Call get_grammars with an empty set to hit the first branch."""
    # No target versions – should return the default GRAMMARS list.
    result = get_grammars(set())
    # Record the result (the test runner will capture it).
    _ = result


def test_get_grammars_all_python3_versions():
    """Call get_grammars with only Python‑3 versions.

    This exercises the ``elif all(not version.is_python2() ...)`` branch,
    which now returns the two Python‑3‑compatible grammars.
    """
    # Use a couple of Python‑3 TargetVersion members.
    py3_versions: Set[TargetVersion] = {TargetVersion.PY36, TargetVersion.PY38}
    result = get_grammars(py3_versions)
    _ = result


def test_get_grammars_contains_python2_version():
    """Call get_grammars with a mix that includes a Python‑2 version.

    This triggers the ``else`` branch, which now returns only the generic
    Python grammar.
    """
    mixed_versions: Set[TargetVersion] = {TargetVersion.PY27, TargetVersion.PY38}
    result = get_grammars(mixed_versions)
    _ = result
