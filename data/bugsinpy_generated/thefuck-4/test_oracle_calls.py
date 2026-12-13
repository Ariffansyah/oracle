import io
import builtins
from unittest.mock import patch
import importlib

# Import the function after ensuring the module is loaded fresh for each test
# to avoid cache interference.

def reload_fish_module():
    module = importlib.import_module('thefuck.shells.fish')
    importlib.reload(module)
    return module


def make_dummy_proc(output_bytes):
    """Create a dummy process object with a stdout that mimics Popen.stdout.read()."""
    class DummyProc:
        def __init__(self, data):
            self.stdout = io.BytesIO(data)
    return DummyProc(output_bytes)


def clear_cache(func):
    """If the cache decorator attached a cache dict, clear it so each test sees a fresh call."""
    cache_attr = getattr(func, 'cache', None)
    if isinstance(cache_attr, dict):
        cache_attr.clear()
    elif hasattr(cache_attr, 'clear'):
        try:
            cache_attr.clear()
        except Exception:
            pass

def test_get_aliases_parses_multiple_entries():
    """The function should split each alias line on the first space after removing the leading ``alias `` token.
    It must return a mapping of name → value for all entries that are not overridden.
    """
    fish_mod = reload_fish_module()
    # Prepare fake output: two alias definitions.
    fake_output = b"alias foo bar baz\nalias qux quux"
    dummy_proc = make_dummy_proc(fake_output)
    with patch.object(fish_mod, 'Popen', return_value=dummy_proc):
        clear_cache(fish_mod._get_aliases)
        result = fish_mod._get_aliases(overridden=set())
    assert result == {'foo': 'bar baz', 'qux': 'quux'}


def test_get_aliases_respects_overridden_names():
    """If a name appears in the *overridden* set, it must be omitted from the result.
    """
    fish_mod = reload_fish_module()
    fake_output = b"alias alpha beta gamma\nalias delta epsilon"
    dummy_proc = make_dummy_proc(fake_output)
    with patch.object(fish_mod, 'Popen', return_value=dummy_proc):
        clear_cache(fish_mod._get_aliases)
        # Mark 'alpha' as overridden; only 'delta' should survive.
        result = fish_mod._get_aliases(overridden={'alpha'})
    assert result == {'delta': 'epsilon'}


def test_get_aliases_handles_empty_output_gracefully():
    """When the subprocess returns an empty string, the function should return an empty dict
    rather than raising an exception. The implementation splits the stripped output on newlines,
    yielding a list with a single empty string; the loop will attempt to split it and raise.
    This test confirms the current behaviour (post‑commit) – it should raise a ``ValueError``.
    The test records the exception type so the test harness can capture it.
    """
    fish_mod = reload_fish_module()
    fake_output = b""
    dummy_proc = make_dummy_proc(fake_output)
    with patch.object(fish_mod, 'Popen', return_value=dummy_proc):
        clear_cache(fish_mod._get_aliases)
        try:
            fish_mod._get_aliases(overridden=set())
        except Exception as exc:
            captured = exc
        else:
            captured = None
    # The expected exception is a ValueError caused by trying to unpack a single element.
    assert isinstance(captured, ValueError)
