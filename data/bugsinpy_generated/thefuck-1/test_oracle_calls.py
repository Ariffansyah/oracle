import pytest
from thefuck.rules import pip_unknown_command

class DummyCommand:
    def __init__(self, script, output):
        self.script = script
        self.output = output

def test_get_new_command_lowercase():
    """Run get_new_command with a lowercase unknown command so the new regex matches."""
    output = 'ERROR: unknown command "install"\nmaybe you meant "uninstall"'
    cmd = DummyCommand('pip install', output)
    # The return value (or any exception) will be recorded by the test harness.
    pip_unknown_command.get_new_command(cmd)

def test_get_new_command_uppercase():
    """Run get_new_command with an uppercase unknown command; the new regex should not match and raise IndexError."""
    output = 'ERROR: unknown command "Install"\nmaybe you meant "Uninstall"'
    cmd = DummyCommand('pip Install', output)
    # Let the exception propagate so it can be recorded.
    pip_unknown_command.get_new_command(cmd)
