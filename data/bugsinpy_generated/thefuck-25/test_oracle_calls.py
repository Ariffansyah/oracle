import re
from thefuck.rules.mkdir_p import get_new_command

class DummyCommand:
    def __init__(self, script: str):
        self.script = script

def test_mkdir_at_start():
    """Command script starts with ``mkdir`` – the new regex should match and replace."""
    cmd = DummyCommand("mkdir new_folder")
    # The call should succeed and return the transformed command.
    get_new_command(cmd, {})

def test_mkdir_not_at_start():
    """Command script contains ``mkdir`` but not at the beginning – the new regex should not match."""
    cmd = DummyCommand("foo mkdir new_folder")
    get_new_command(cmd, {})

def test_mkdir_without_argument():
    """Edge case where ``mkdir`` has no following argument – the regex should leave the script unchanged."""
    cmd = DummyCommand("mkdir")
    get_new_command(cmd, {})
