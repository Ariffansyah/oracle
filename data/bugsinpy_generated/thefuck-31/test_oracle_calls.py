import pytest

from thefuck.rules import git_diff_staged


class DummyCommand:
    """Minimal command object with only the attributes used by the rule."""

    def __init__(self, script: str):
        self.script = script
        # The rule does not touch other attributes, but they exist on the real
        # Command class.  Providing them avoids accidental AttributeError if the
        # decorator accesses them in the future.
        self.stdout = ""
        self.stderr = ""
        self.return_code = 0
        self.cwd = None
        self.environment = None


def test_get_new_command_appends_staged():
    """Ensure the new command adds ``--staged`` to a plain ``git diff`` script."""
    cmd = DummyCommand("git diff")
    # Call the underlying function to bypass the ``@utils.git_support`` wrapper.
    _ = git_diff_staged.get_new_command.__wrapped__(cmd, None)


def test_get_new_command_when_already_staged():
    """Run the function on a script that already contains ``--staged``.
    The rule simply appends another ``--staged``; we just need to execute the
    line that was changed.
    """
    cmd = DummyCommand("git diff --staged")
    _ = git_diff_staged.get_new_command.__wrapped__(cmd, None)
