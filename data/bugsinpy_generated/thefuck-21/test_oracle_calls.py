import pytest
from types import SimpleNamespace

from thefuck.rules.git_fix_stash import match


def test_match_stash_and_usage():
    """Script has two parts, second is 'stash' and stderr contains 'usage:'"""
    cmd = SimpleNamespace(script="git stash", stderr="error: usage: something")
    # The return value is recorded by the test harness
    result = match(cmd)
    # No assertion; just exercising the true branch
    _ = result


def test_match_stash_without_usage():
    """Second token is 'stash' but stderr does not contain 'usage:'"""
    cmd = SimpleNamespace(script="git stash", stderr="some other error message")
    result = match(cmd)
    _ = result


def test_match_not_stash():
    """Second token is not 'stash' while stderr contains 'usage:'"""
    cmd = SimpleNamespace(script="git commit", stderr="error: usage: something")
    result = match(cmd)
    _ = result


def test_match_short_script_raises():
    """Script has fewer than two parts; should raise IndexError after the change"""
    cmd = SimpleNamespace(script="git", stderr="error: usage: something")
    with pytest.raises(IndexError):
        match(cmd)
