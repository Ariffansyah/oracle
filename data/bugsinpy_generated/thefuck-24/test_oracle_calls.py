import pytest
from thefuck.types import SortedCorrectedCommandsSequence, CorrectedCommand

# Helper to create a dummy settings object (the code does not use it)
_dummy_settings = {}

def test_get_first_two_unique_empty():
    seq = SortedCorrectedCommandsSequence(iter([]), _dummy_settings)
    # With no commands the cached list should be empty
    assert seq._cached == []


def test_get_first_two_unique_one():
    cmd = CorrectedCommand('ls', None, 1)
    seq = SortedCorrectedCommandsSequence(iter([cmd]), _dummy_settings)
    # Only one command – cached should contain that single command
    assert seq._cached == [cmd]


def test_get_first_two_unique_two_unique():
    cmd1 = CorrectedCommand('ls', None, 1)
    cmd2 = CorrectedCommand('git', None, 2)
    seq = SortedCorrectedCommandsSequence(iter([cmd1, cmd2]), _dummy_settings)
    # Two different commands – both should be cached
    assert seq._cached == [cmd1, cmd2]


def test_get_first_two_unique_two_duplicate():
    cmd1 = CorrectedCommand('ls', None, 1)
    # Same script and side_effect as cmd1 – should be considered duplicate
    cmd2 = CorrectedCommand('ls', None, 2)
    seq = SortedCorrectedCommandsSequence(iter([cmd1, cmd2]), _dummy_settings)
    # Duplicate is ignored, only the first command stays in cache
    assert seq._cached == [cmd1]


def test_remove_duplicates_excludes_cached_and_keeps_highest_priority():
    # Cached command – will be excluded from the result regardless of priority
    cached = CorrectedCommand('ls', None, 5)
    seq = SortedCorrectedCommandsSequence(iter([cached]), _dummy_settings)

    # Prepare a list with:
    # * a command identical to cached (should be removed)
    # * several 'git' commands with varying priorities (keep highest)
    # * a distinct command 'make' with its own side_effect
    commands = [
        cached,
        CorrectedCommand('git', None, 3),
        CorrectedCommand('git', None, 1),
        CorrectedCommand('git', None, 5),  # highest priority for 'git'
        CorrectedCommand('make', 'side', 2),
    ]

    result = list(seq._remove_duplicates(commands))
    # Expect only two commands: highest‑priority 'git' and the distinct 'make'
    assert len(result) == 2
    assert any(c.script == 'git' and c.side_effect is None and c.priority == 5 for c in result)
    assert any(c.script == 'make' and c.side_effect == 'side' and c.priority == 2 for c in result)
