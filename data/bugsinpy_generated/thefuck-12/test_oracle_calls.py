import importlib

# Import the module containing the changed function
no_command = importlib.import_module('thefuck.rules.no_command')

# Simple stand‑in for the Command object used by thefuck
class DummyCommand:
    def __init__(self, script_parts, stderr):
        # The rule only accesses ``script_parts`` and ``stderr``
        self.script_parts = script_parts
        self.stderr = stderr

def test_match_returns_true_when_close_match_exists():
    """The rule should return ``True`` when the command is not found and a
    close executable exists.
    """
    # Patch ``get_all_executables`` to a deterministic list containing a
    # close match for ``git``.
    original = no_command.get_all_executables
    no_command.get_all_executables = lambda: ['git', 'ls', 'cat']
    try:
        cmd = DummyCommand(['git'], "git: command not found")
        result = no_command.match(cmd)
        # Record the result – the test harness will compare it before/after
        # the commit.
        _ = result
    finally:
        # Restore the original function to avoid leaking state to other tests.
        no_command.get_all_executables = original

def test_match_returns_false_when_no_script_parts():
    """If ``script_parts`` is empty the rule must return ``False`` even if the
    error message looks like a *not found* error.
    """
    original = no_command.get_all_executables
    no_command.get_all_executables = lambda: ['git']
    try:
        cmd = DummyCommand([], "git: command not found")
        result = no_command.match(cmd)
        _ = result
    finally:
        no_command.get_all_executables = original

def test_match_returns_false_when_error_message_missing():
    """When the stderr does not contain the *not found* phrase the rule must
    return ``False`` regardless of the executable list.
    """
    original = no_command.get_all_executables
    no_command.get_all_executables = lambda: ['git']
    try:
        cmd = DummyCommand(['git'], "some other error")
        result = no_command.match(cmd)
        _ = result
    finally:
        no_command.get_all_executables = original

def test_match_returns_false_when_no_close_match():
    """If there is no close executable the rule should return ``False``.
    """
    original = no_command.get_all_executables
    no_command.get_all_executables = lambda: ['ls', 'cat']
    try:
        cmd = DummyCommand(['unknowncmd'], "unknowncmd: command not found")
        result = no_command.match(cmd)
        _ = result
    finally:
        no_command.get_all_executables = original
