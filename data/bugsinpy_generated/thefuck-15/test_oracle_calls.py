import re

# Import the functions to be tested
from thefuck.rules import git_add

# Simple dummy command object mimicking the real Command used by thefuck
class DummyCommand:
    def __init__(self, stderr: str, script: str):
        self.stderr = stderr
        self.script = script


def test_match_both_strings_present():
    """Call ``git_add.match`` with stderr containing both trigger strings.
    This exercises the newly added ``and`` condition.
    """
    stderr = (
        "error: did not match any file(s) known to git.\n"
        "Did you forget to 'git add'?"
    )
    cmd = DummyCommand(stderr=stderr, script="git commit -m 'msg'")
    # The return value (True/False) will be recorded by the test harness.
    _ = git_add.match(cmd)


def test_get_new_command_extraction_and_format():
    """Call ``git_add.get_new_command`` with a typical git error message.
    This triggers the regex change and the command formatting.
    """
    missing = "untracked_file.py"
    stderr = (
        f"error: pathspec '{missing}' "
        "did not match any file(s) known to git."
    )
    cmd = DummyCommand(stderr=stderr, script="git commit -m 'msg'")
    # The resulting command string will be recorded.
    _ = git_add.get_new_command(cmd)
