import os
import logging
from io import StringIO
from contextlib import redirect_stdout

# Import the modules under test
from thefuck.shells.bash import Bash
from thefuck.shells.fish import Fish
from thefuck.shells.zsh import Zsh
from thefuck import settings
from thefuck.types import CorrectedCommand

# The settings module is mutable; we will restore its original value after each test.

def test_bash_app_alias_alter_history_true():
    # Ensure the branch where settings.alter_history is True is exercised.
    original = getattr(settings, "alter_history", None)
    settings.alter_history = True
    try:
        result = Bash().app_alias("mycmd")
        assert "TF_ALIAS=mycmd" in result
        assert result.endswith(" && history -s $TF_CMD'")
    finally:
        if original is None:
            delattr(settings, "alter_history")
        else:
            settings.alter_history = original


def test_bash_app_alias_alter_history_false():
    original = getattr(settings, "alter_history", None)
    settings.alter_history = False
    try:
        result = Bash().app_alias("mycmd")
        assert "TF_ALIAS=mycmd" in result
        # When alter_history is False the alias string should end with a single quote.
        assert result.endswith("'") and not result.endswith(" && history -s $TF_CMD'")
    finally:
        if original is None:
            delattr(settings, "alter_history")
        else:
            settings.alter_history = original


def test_fish_app_alias_returns_correct_string():
    result = Fish().app_alias("mycmd")
    # The returned string should contain the function definition and the env variable.
    assert result.startswith("function mycmd")
    assert "env TF_ALIAS=mycmd PYTHONIOENCODING=utf-8" in result
    # Ensure the command substitution part is present.
    assert "thefuck $fucked_up_command" in result


def test_zsh_app_alias_alter_history_true():
    original = getattr(settings, "alter_history", None)
    settings.alter_history = True
    try:
        result = Zsh().app_alias("mycmd")
        assert "TF_ALIAS=mycmd" in result
        assert result.endswith(" && print -s $TF_CMD'")
    finally:
        if original is None:
            delattr(settings, "alter_history")
        else:
            settings.alter_history = original


def test_zsh_app_alias_alter_history_false():
    original = getattr(settings, "alter_history", None)
    settings.alter_history = False
    try:
        result = Zsh().app_alias("mycmd")
        assert "TF_ALIAS=mycmd" in result
        assert result.endswith("'") and not result.endswith(" && print -s $TF_CMD'")
    finally:
        if original is None:
            delattr(settings, "alter_history")
        else:
            settings.alter_history = original


def test_corrected_command_run_logs_default_encoding(monkeypatch=None):
    # Ensure PYTHONIOENCODING is not set to test the default value.
    original = os.environ.pop("PYTHONIOENCODING", None)
    # Capture logging output.
    log_stream = StringIO()
    handler = logging.StreamHandler(log_stream)
    handler.setLevel(logging.DEBUG)
    # The module uses a logger named "logs" imported from thefuck.
    import thefuck
    logger = thefuck.logs
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)
    try:
        # Capture stdout to verify the script is printed.
        stdout = StringIO()
        with redirect_stdout(stdout):
            cmd = CorrectedCommand(script="echo hello", side_effect=None)
            cmd.run(old_cmd=None)
        # Verify that the default placeholder appears in the log.
        log_contents = log_stream.getvalue()
        assert "PYTHONIOENCODING: >-not-set-<" in log_contents
        # Verify that the script was printed to stdout.
        assert stdout.getvalue().strip() == "echo hello"
    finally:
        logger.removeHandler(handler)
        if original is not None:
            os.environ["PYTHONIOENCODING"] = original
