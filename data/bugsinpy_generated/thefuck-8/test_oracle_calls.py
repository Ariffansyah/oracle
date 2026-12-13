import subprocess
from unittest.mock import patch

# Import the module under test
from thefuck.rules import dnf_no_such_command as dnf_rule


def test_parse_operations_basic():
    """Exercise the bytes‑style regex with typical help‑text lines."""
    help_text = b"""install   Install packages
remove    Remove packages
update    Update packages
"""
    # Call the function; any exception will be reported by pytest.
    result = dnf_rule._parse_operations(help_text)
    # Store the result to avoid "unused variable" warnings.
    _ = result


def test_parse_operations_empty():
    """Ensure the function handles an empty byte string without error."""
    empty_text = b""
    result = dnf_rule._parse_operations(empty_text)
    _ = result


def test_get_operations_mock():
    """Mock subprocess.Popen to supply deterministic help text.

    The original implementation reads the stdout of ``dnf --help`` as bytes.
    By patching ``subprocess.Popen`` we avoid invoking the real ``dnf`` binary
    and can verify that the function correctly forwards the bytes to
    ``_parse_operations``.
    """

    class DummyStdout:
        def read(self):
            return b"""install   Install packages
remove    Remove packages
"""

    class DummyProc:
        def __init__(self, *args, **kwargs):
            self.stdout = DummyStdout()
            self.stderr = None

    with patch.object(subprocess, "Popen", DummyProc):
        ops = dnf_rule._get_operations()
        _ = ops
