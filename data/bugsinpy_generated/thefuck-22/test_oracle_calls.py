import pytest

from thefuck import types


class DummyCommand:
    def __init__(self, priority):
        self.priority = priority


def test_realise_with_nonempty_cached(monkeypatch):
    # Create an instance of the sequence
    seq = types.SortedCorrectedCommandsSequence()
    # Prepare internal state expected by the new implementation
    seq._cached = ["first"]  # the element that will be kept at index 0
    seq._commands = []  # not used because we monkey‑patch _remove_duplicates
    seq._settings = None  # debug will be monkey‑patched, so any value works

    # Two dummy corrected commands with different priorities
    cmd_low = DummyCommand(priority=1)
    cmd_high = DummyCommand(priority=5)

    # Patch the private method to return the dummy commands in unsorted order
    monkeypatch.setattr(seq, "_remove_duplicates", lambda cmds: [cmd_high, cmd_low])
    # Patch the debug function to a no‑op to avoid side effects
    monkeypatch.setattr(types, "debug", lambda *args, **kwargs: None)

    # Call the method under test
    seq._realise()

    # After sorting, the command with lower priority should come first after the cached element
    assert seq._cached[0] == "first"
    assert seq._cached[1] is cmd_low
    assert seq._cached[2] is cmd_high


def test_realise_with_empty_cached_raises(monkeypatch):
    seq = types.SortedCorrectedCommandsSequence()
    seq._cached = []  # empty list triggers the IndexError in the new code path
    seq._commands = []
    seq._settings = None

    dummy = DummyCommand(priority=0)
    monkeypatch.setattr(seq, "_remove_duplicates", lambda cmds: [dummy])
    monkeypatch.setattr(types, "debug", lambda *args, **kwargs: None)

    with pytest.raises(IndexError):
        seq._realise()
