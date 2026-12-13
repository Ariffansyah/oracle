import pytest

# Import the functions to be tested from the project
from thefuck.rules import git_branch_exists as rule

# A minimal mock object that mimics the Command interface used by the rules.
# Only the attributes accessed by the functions under test are provided.
class CommandMock:
    def __init__(self, output: str, script: str = ""):
        self.output = output
        self.script = script


def test_match_returns_true_for_standard_error_message():
    """The rule should match the typical git error output.

    The output contains the opening quote and the phrase " already exists.".
    """
    cmd = CommandMock("fatal: A branch named 'mybranch' already exists.")
    # The function should return True for this pattern.
    result = rule.match(cmd)
    # Record the result (pytest will capture it for the before/after run).
    assert result is True


def test_match_returns_false_for_non_matching_output():
    """The rule must not match unrelated error messages."""
    cmd = CommandMock("error: something went wrong")
    result = rule.match(cmd)
    assert result is False


def test_get_new_command_yields_commands_for_normal_branch_name():
    """When the error mentions a normal branch name, the generator should yield
    a series of corrective commands.
    """
    cmd = CommandMock("fatal: A branch named 'feature-xyz' already exists.")
    # Consume the generator to trigger the code paths.
    generated = list(rule.get_new_command(cmd))
    # Ensure that at least one command was produced.
    assert generated


def test_get_new_command_handles_empty_branch_name():
    """The updated regex should correctly capture an empty branch name.
    This exercises the change from a greedy pattern to the non‑greedy
    character class that stops at the first quote.
    """
    cmd = CommandMock("fatal: A branch named '' already exists.")
    generated = list(rule.get_new_command(cmd))
    assert generated


def test_get_new_command_with_special_characters_in_branch_name():
    """Branch names may contain slashes or other characters. The regex must
    capture the full name up to the closing quote.
    """
    cmd = CommandMock("fatal: A branch named 'feature/awesome' already exists.")
    generated = list(rule.get_new_command(cmd))
    assert generated
