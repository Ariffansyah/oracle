import sys

# Import the function under test and the Command class from the project.
# The exact import paths are based on the typical structure of thefuck.
from thefuck.rules.ls_lah import match
from thefuck.types import Command

# Helper to create a minimal Command instance. The real Command class may accept
# additional arguments, but script is the only attribute used by ``match``.
def make_cmd(script: str) -> Command:
    # The Command constructor in thefuck project usually takes (script, stdout,
    # stderr, return_code). We provide empty strings and a zero exit code as
    # placeholders.
    return Command(script=script, stdout="", stderr="", return_code=0)


def test_match_exact_ls():
    """Script exactly ``ls`` – should match (contains ``ls`` and no ``ls -``)."""
    cmd = make_cmd("ls")
    # The return value is recorded by the test harness; we do not assert.
    match(cmd, None)


def test_match_ls_with_option():
    """Script ``ls -l`` – contains ``ls`` but also ``ls -``; should not match."""
    cmd = make_cmd("ls -l")
    match(cmd, None)


def test_match_ls_in_middle_of_command():
    """Script where ``ls`` appears later (e.g., ``git ls``). The new logic
    matches because ``'ls' in script`` is true and there is no ``ls -``.
    """
    cmd = make_cmd("git ls")
    match(cmd, None)


def test_match_no_ls():
    """Script without the substring ``ls`` – should not match."""
    cmd = make_cmd("echo hello")
    match(cmd, None)


def test_match_ls_dash_without_space():
    """Script ``ls-foo`` contains ``ls`` but not the exact ``ls -`` pattern;
    the new condition treats it as a match because the negative check only
    looks for the literal ``'ls -'`` substring.
    """
    cmd = make_cmd("ls-foo")
    match(cmd, None)
