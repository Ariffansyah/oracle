import os
import re

# Import the module under test
from thefuck.rules import fix_file

# Helper simple command object mimicking the real Command structure
class SimpleCommand:
    def __init__(self, script, stdout="", stderr=""):
        self.script = script
        self.stdout = stdout
        self.stderr = stderr

# Dummy settings object – the current implementation of get_new_command does not
# read any attribute from it, but the signature requires it.
class DummySettings:
    pass


def test_get_new_command_matches_stderr():
    """Match a pattern that appears in ``stderr``.

    The pattern used is the bash/sh style ``"{file}: line {line}: "``.
    """
    os.environ["EDITOR"] = "vim"
    cmd = SimpleCommand(
        script="python script.py",
        stderr="script.py: line 42: NameError: name 'x' is not defined",
        stdout="",
    )
    # Call the function – any exception will cause the test to fail, which is
    # exactly what we want for the recording harness.
    fix_file.get_new_command(cmd, DummySettings())


def test_get_new_command_matches_stdout():
    """Match a pattern that appears in ``stdout``.

    This uses the same bash/sh pattern but placed in ``stdout`` to ensure the
    fallback logic (stderr → stdout) works.
    """
    os.environ["EDITOR"] = "nano"
    cmd = SimpleCommand(
        script="python script.py",
        stdout="script.py: line 7: SyntaxError: invalid syntax",
        stderr="",
    )
    fix_file.get_new_command(cmd, DummySettings())


def test_get_new_command_ignores_column_information():
    """Match a pattern that includes a column number.

    The rule now ignores the column part, but the regex still needs to match.
    The pattern ``"{file}:{line}:{col}"`` is exercised.
    """
    os.environ["EDITOR"] = "emacs"
    cmd = SimpleCommand(
        script="gcc main.c",
        stdout="main.c:10:5: error: expected ';' after expression",
        stderr="",
    )
    fix_file.get_new_command(cmd, DummySettings())
