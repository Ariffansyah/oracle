import pytest
from thefuck.rules import php_s

class DummyCommand:
    def __init__(self, script: str):
        self.script = script


def test_match_detects_php_s():
    """Ensure the match function is exercised with a script containing the new trigger."""
    cmd = DummyCommand("php -s script.php")
    # The call records the return value / exception for the diff analysis.
    php_s.match(cmd)


def test_match_without_php_s():
    """Exercise the match function with a script that does not contain the trigger."""
    cmd = DummyCommand("php script.php")
    php_s.match(cmd)


def test_get_new_command_replaces_s_flag():
    """Call get_new_command so the replacement logic is executed."""
    cmd = DummyCommand("php -s script.php")
    php_s.get_new_command(cmd)
