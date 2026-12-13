import pytest

from thefuck.rules.git_push import match

class DummyCommand:
    def __init__(self, script, output):
        self.script = script
        self.script_parts = script.split()
        self.output = output

def test_match_set_upstream_substring():
    cmd = DummyCommand('git push', 'set-upstream')
    match(cmd)

def test_match_full_phrase():
    cmd = DummyCommand('git push', 'git push --set-upstream origin master')
    match(cmd)

def test_match_no_push():
    cmd = DummyCommand('git status', 'set-upstream')
    match(cmd)
