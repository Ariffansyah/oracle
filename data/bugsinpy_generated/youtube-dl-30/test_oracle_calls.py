import builtins
import types
import pytest

# The tests exercise the selector function inside YoutubeDL._select_formats.
# The commit removed conversion of formats to a list and an early return for empty iterables.
# We invoke the method with both empty and non‑empty iterables to trigger the removed code paths.

def _make_ydl():
    """Create a minimal YoutubeDL instance.
    The constructor accepts a dictionary of options; an empty dict is sufficient for our tests.
    """
    from youtube_dl.YoutubeDL import YoutubeDL
    return YoutubeDL({})

class _DummySelector:
    def __init__(self, selector):
        self.selector = selector

def test_selector_function_with_empty_formats():
    """Call _select_formats with an empty iterable.
    Before the commit the function would return ``None`` because of an early return.
    After the commit it returns a generator that yields nothing.
    """
    ydl = _make_ydl()
    selector = _DummySelector('any')
    # Use an empty list – the exact type is not important, the function treats any iterable.
    result = ydl._select_formats([], selector)
    # Record the raw result; the test harness will capture it.
    print('empty_result:', result)
    # Force iteration to ensure any generator logic runs.
    try:
        items = list(result)
    except TypeError:
        # If the result is ``None`` (pre‑commit behaviour) this will raise.
        items = None
    print('empty_items:', items)

def test_selector_function_with_generator_formats():
    """Call _select_formats with a generator.
    The removed ``list(formats)`` conversion meant the function now works directly on the generator.
    """
    ydl = _make_ydl()
    selector = _DummySelector('any')

    def format_generator():
        yield {'format_id': '1', 'ext': 'mp4'}
        yield {'format_id': '2', 'ext': 'webm'}

    result = ydl._select_formats(format_generator(), selector)
    print('gen_result:', result)
    # Consume the generator to trigger the internal logic.
    items = list(result)
    print('gen_items:', items)
