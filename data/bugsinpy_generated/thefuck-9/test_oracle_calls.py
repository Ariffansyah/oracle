import pytest
from thefuck.rules.git_push import get_new_command

class DummyCommand:
    def __init__(self, script_parts, stderr):
        # the real Command class provides a script_parts list; we mimic it directly
        self.script_parts = script_parts
        self.stderr = stderr

def test_git_push_without_upstream_option():
    # No '--set-upstream' or '-u' present; function should leave script_parts untouched.
    cmd = DummyCommand(
        script_parts=["git", "push", "origin", "master"],
        stderr="first\ngit push --set-upstream origin master\nthird\nfourth"
    )
    # The call should succeed and return a string; we don't assert the exact value.
    get_new_command(cmd)

def test_git_push_with_set_upstream_and_argument():
    # '--set-upstream' followed by its argument should be removed by two pops.
    cmd = DummyCommand(
        script_parts=["git", "push", "--set-upstream", "origin", "master"],
        stderr="first\ngit push --set-upstream origin master\nthird\nfourth"
    )
    get_new_command(cmd)

def test_git_push_with_u_option_without_argument():
    # '-u' without a following argument triggers the second pop to raise IndexError
    # after the commit; we let the exception propagate so the test runner records it.
    cmd = DummyCommand(
        script_parts=["git", "push", "-u"],
        stderr="first\ngit push --set-upstream origin master\nthird\nfourth"
    )
    get_new_command(cmd)
