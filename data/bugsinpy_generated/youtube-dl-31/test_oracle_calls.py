import re
import pytest
from youtube_dl.extractor.minhateca import MinhatecaIE
from youtube_dl.utils import parse_duration, int_or_none

# Helper dummy extractor to avoid network calls
class DummyMinhatecaIE(MinhatecaIE):
    def __init__(self, webpage):
        # Initialise the base class (InfoExtractor) without any arguments
        super().__init__()
        self._webpage = webpage

    def _match_id(self, url):
        # The URL format used by the real extractor is not important for the test
        return "12345"

    def _download_webpage(self, url, video_id):
        return self._webpage

    def _download_json(self, req, video_id, note=None):
        # Return a minimal JSON structure expected by _real_extract
        return {"redirectUrl": "http://example.com/video.mp4"}

    def _og_search_thumbnail(self, webpage):
        return "http://example.com/thumb.jpg"

# ---------------------------------------------------------------------------
# Tests for MinhatecaIE._real_extract (duration regex change)
# ---------------------------------------------------------------------------

def test_real_extract_with_duration():
    # Webpage containing all required fields, including a duration that matches the new regex
    webpage = (
        '<input name="__RequestVerificationToken" value="TOKEN123">'
        '<h1>SampleVideo.mp4</h1>'
        '<p class="fileSize">10 MB</p>'
        '<p class="fileLength">123 s</p>'
        '<p class="downloadsCounter">456</p>'
    )
    ie = DummyMinhatecaIE(webpage)
    result = ie._real_extract('http://minhateca.com.br/12345')

    assert result["id"] == "12345"
    assert result["url"] == "http://example.com/video.mp4"
    assert result["title"] == "SampleVideo"
    assert result["ext"] == "mp4"
    # filesize_approx is parsed by parse_filesize; we only check that it is not None
    assert result["filesize_approx"] is not None
    # Duration should be the integer extracted by the new regex (123 seconds)
    assert result["duration"] == 123
    assert result["view_count"] == 456
    assert result["thumbnail"] == "http://example.com/thumb.jpg"


def test_real_extract_without_duration():
    # Webpage missing the duration paragraph – the extractor should return None for duration
    webpage = (
        '<input name="__RequestVerificationToken" value="TOKEN123">'
        '<h1>AnotherVideo.mkv</h1>'
        '<p class="fileSize">5 MB</p>'
        '<p class="downloadsCounter">789</p>'
    )
    ie = DummyMinhatecaIE(webpage)
    result = ie._real_extract('http://minhateca.com.br/12345')

    assert result["duration"] is None
    assert result["view_count"] == 789

# ---------------------------------------------------------------------------
# Tests for utils.parse_duration (regex and logic change)
# ---------------------------------------------------------------------------

def test_parse_duration_seconds_only():
    assert parse_duration("45s") == 45
    assert parse_duration("45 secs") == 45
    assert parse_duration("45seconds") == 45

def test_parse_duration_seconds_with_millis():
    # Fractional seconds should be added as a float
    assert parse_duration("3.5s") == 3.5
    assert parse_duration("10.25 secs") == 10.25

def test_parse_duration_minutes_and_seconds():
    # "1m 30s" -> 90 seconds
    assert parse_duration("1m 30s") == 90
    assert parse_duration("2 mins 5 secs") == 125

def test_parse_duration_hours_minutes_seconds():
    # "2h 5m 10s" -> 2*3600 + 5*60 + 10 = 7510 seconds
    assert parse_duration("2h 5m 10s") == 7510
    # Hours may be separated by a colon as well (e.g., "2:5:10s") – the regex accepts ':'
    assert parse_duration("2:5:10s") == 7510

def test_parse_duration_invalid_and_none():
    assert parse_duration("not a time") is None
    assert parse_duration("") is None
    assert parse_duration(None) is None

# ---------------------------------------------------------------------------
# Additional sanity check for int_or_none (used by the extractor)
# ---------------------------------------------------------------------------

def test_int_or_none_behaviour():
    assert int_or_none("123") == 123
    assert int_or_none("  456  ") == 456
    assert int_or_none("abc") is None
    assert int_or_none(None) is None
