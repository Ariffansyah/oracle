import pytest
from youtube_dl.YoutubeDL import YoutubeDL


class TestYoutubeDL(YoutubeDL):
    """A minimal subclass that stubs out network‑heavy methods."""

    def __init__(self, stub_info):
        # Initialise with empty params – the code only reads a few keys.
        super().__init__(params={})
        self._stub_info = stub_info

    # Stub methods ----------------------------------------------------------
    def extract_info(self, url, download=False, ie_key=None, extra_info=None, process=True):
        # Return the pre‑configured stub info regardless of the URL.
        return self._stub_info

    def add_extra_info(self, info, extra):
        # No‑op – the tests do not rely on extra info handling.
        pass

    def process_video_result(self, info, download=True):
        # Simply return the info dict unchanged.
        return info

    def to_stdout(self, s):
        # Suppress output during tests.
        pass

    def to_screen(self, s):
        # Suppress output during tests.
        pass


def test_process_ie_result_url_transparent_deletes_keys():
    """Ensures the loop that deletes '_type', 'url' and 'ie_key' runs.

    The outer result contains those keys; after processing they must not be
    present in the final dictionary.
    """
    outer = {
        '_type': 'url_transparent',
        'url': 'http://example.com/outer',
        'ie_key': 'TestIE',
        'id': 'outer_id',
        'some': 'value',
        'extractor': 'test_extractor',
        'extractor_key': 'test_key',
    }
    # Inner info returned by extract_info – a normal video dict.
    inner = {'_type': 'video', 'id': 'inner_id'}
    ydl = TestYoutubeDL(stub_info=inner)

    result = ydl.process_ie_result(outer, download=False, extra_info={})

    # The outer keys that should have been stripped must be absent.
    assert 'url' not in result
    assert 'ie_key' not in result
    # The outer 'id' should have overwritten the inner one.
    assert result.get('id') == 'outer_id'
    # The remaining outer key should be preserved.
    assert result.get('some') == 'value'
    # The type should stay as 'video' because the inner dict was a video.
    assert result.get('_type') == 'video'


def test_process_ie_result_url_transparent_type_conversion():
    """Checks that a nested result with '_type' == 'url' is converted to
    'url_transparent' after the merge.
    """
    outer = {
        '_type': 'url_transparent',
        'url': 'http://example.com/outer',
        'ie_key': 'TestIE',
        'id': 'outer_id',
        'extractor': 'test_extractor',
        'extractor_key': 'test_key',
    }
    # Inner info reports a URL type – this triggers the conversion logic.
    inner = {'_type': 'url', 'id': 'inner_id'}
    ydl = TestYoutubeDL(stub_info=inner)

    result = ydl.process_ie_result(outer, download=False, extra_info={})

    # After merging, the code should have changed '_type' to 'url_transparent'.
    assert result.get('_type') == 'url_transparent'
    # The outer 'id' overwrites the inner one.
    assert result.get('id') == 'outer_id'
    # The stripped keys must not be present.
    assert 'url' not in result
    assert 'ie_key' not in result
