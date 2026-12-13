import pytest
from thefuck.rules import sudo

class DummyCommand:
    def __init__(self, script_parts=None, stdout='', stderr=''):
        self.script_parts = script_parts or []
        self.stdout = stdout
        self.stderr = stderr

def test_match_sudo_with_pattern():
    cmd = DummyCommand(script_parts=['sudo', 'ls'], stderr='Permission denied')
    sudo.match(cmd)

def test_match_non_sudo_with_pattern():
    cmd = DummyCommand(script_parts=['ls'], stdout='Permission denied')
    sudo.match(cmd)

def test_match_no_pattern():
    cmd = DummyCommand(script_parts=['sudo', 'ls'], stdout='All good', stderr='All good')
    sudo.match(cmd)
