import pytest

# Import the function to be tested
from thefuck.rules import vagrant_up

# A minimal command-like object with a 'script' attribute.
class DummyCommand:
    def __init__(self, script: str):
        self.script = script


def test_get_new_command_without_machine():
    """When the script has fewer than three words, ``machine`` stays the empty string.
    The function should still call ``shells.and_`` with ``'vagrant up '`` (note the trailing space).
    """
    cmd = DummyCommand("vagrant up")
    # ``settings`` is not used by the function, so we can pass ``None``.
    result = vagrant_up.get_new_command(cmd, None)
    # No assertions – the test runner records the call, its arguments and the return value.
    # The purpose is to exercise the code path where ``len(cmds) < 3``.
    _ = result  # silence unused‑variable warnings


def test_get_new_command_with_machine():
    """When the script contains a machine name, it should be inserted after ``vagrant up``.
    This exercises the branch where ``len(cmds) >= 3`` and ``machine`` is taken from the script.
    """
    cmd = DummyCommand("vagrant up mymachine")
    result = vagrant_up.get_new_command(cmd, None)
    _ = result
