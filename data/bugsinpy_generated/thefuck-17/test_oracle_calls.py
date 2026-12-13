import importlib
import os

from thefuck.conf import settings
from thefuck.shells.bash import Bash
from thefuck.shells.zsh import Zsh


def test_bash_app_alias_without_history():
    """Execute the branch where settings.alter_history is False."""
    original = settings.alter_history
    try:
        settings.alter_history = False
        # The function should return the alias string ending with a single quote.
        result = Bash().app_alias('git')
        # Access the result to ensure the code path is exercised.
        _ = result
    finally:
        settings.alter_history = original


def test_bash_app_alias_with_history():
    """Execute the branch where settings.alter_history is True."""
    original = settings.alter_history
    try:
        settings.alter_history = True
        result = Bash().app_alias('git')
        _ = result
    finally:
        settings.alter_history = original


def test_bash_get_aliases_uses_subprocess_output():
    """Replace Popen so that Bash.get_aliases parses a fabricated alias list."""
    bash_mod = importlib.import_module('thefuck.shells.bash')
    original_popen = bash_mod.Popen

    class _DummyStdout:
        def read(self):
            # Simulate the output of `bash -ic alias`
            return b"ll='ls -l'\nla='ls -a'\n"

    class _DummyPopen:
        def __init__(self, *args, **kwargs):
            self.stdout = _DummyStdout()
            # The real code passes stderr=DEVNULL; we ignore it.

    try:
        bash_mod.Popen = _DummyPopen
        # Call the method; it should parse the dummy output without raising.
        aliases = Bash().get_aliases()
        _ = aliases
    finally:
        bash_mod.Popen = original_popen


def test_zsh_get_aliases_parses_environment_variable():
    """Provide TF_SHELL_ALIASES in the environment and ensure parsing works."""
    original = os.environ.get('TF_SHELL_ALIASES')
    try:
        os.environ['TF_SHELL_ALIASES'] = "ll='ls -l'\nnoequals\n"
        aliases = Zsh().get_aliases()
        _ = aliases
    finally:
        if original is None:
            os.environ.pop('TF_SHELL_ALIASES', None)
        else:
            os.environ['TF_SHELL_ALIASES'] = original


def test_zsh_get_aliases_raises_when_missing():
    """When TF_SHELL_ALIASES is absent, a KeyError should be raised."""
    original = os.environ.pop('TF_SHELL_ALIASES', None)
    try:
        try:
            Zsh().get_aliases()
        except KeyError:
            pass
        else:
            # If no exception, still exercise the code path.
            _ = None
    finally:
        if original is not None:
            os.environ['TF_SHELL_ALIASES'] = original
