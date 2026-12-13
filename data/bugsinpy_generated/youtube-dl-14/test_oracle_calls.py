import re
import pytest
from youtube_dl.extractor import youtube as yt_mod

# Helper to create a dummy downloader with minimal params
class DummyDownloader:
    def __init__(self):
        self.params = {}

# ---------------------------------------------------------------------------
# Tests for the static _extract_chapters method
# ---------------------------------------------------------------------------

def test_extract_chapters_none_description():
    # When description is falsy the function should return None
    assert yt_mod.YoutubeIE._extract_chapters(None, 100) is None


def test_extract_chapters_no_chapter_lines():
    # Description without matching chapter pattern returns None
    description = "Just a plain description with no timestamps."
    assert yt_mod.YoutubeIE._extract_chapters(description, 300) is None


def test_extract_chapters_basic_two_chapters():
    # Two well‑formed chapter lines, duration longer than last chapter
    description = (
        "Intro <a onclick=\"yt.www.watch.player.seekTo('0')\">0:05</a>\n"
        "<br/>"
        "First Part <a onclick=\"yt.www.watch.player.seekTo('1')\">1:30</a>"
    )
    # The regex expects the whole line before the <a> tag, so we craft accordingly
    description = (
        "Intro text <a onclick=\"yt.www.watch.player.seekTo('0')\">0:05</a>"
        "<br/>"
        "First Part <a onclick=\"yt.www.watch.player.seekTo('1')\">1:30</a>"
    )
    # The function parses the timestamps and returns start/end times in seconds
    chapters = yt_mod.YoutubeIE._extract_chapters(description, 200)
    assert isinstance(chapters, list)
    assert len(chapters) == 2
    # First chapter starts at 5 seconds, ends at 90 seconds (1:30)
    assert chapters[0]["start_time"] == pytest.approx(5)
    assert chapters[0]["end_time"] == pytest.approx(90)
    assert chapters[0]["title"] == "Intro text"
    # Second chapter starts at 90 seconds, ends at the video duration (200)
    assert chapters[1]["start_time"] == pytest.approx(90)
    assert chapters[1]["end_time"] == pytest.approx(200)
    assert chapters[1]["title"] == "First Part"


def test_extract_chapters_start_exceeds_duration_break():
    # First chapter start time is greater than the supplied duration – loop breaks early
    description = (
        "Late Chapter <a onclick=\"yt.www.watch.player.seekTo('0')\">5:00</a>"
    )
    chapters = yt_mod.YoutubeIE._extract_chapters(description, 60)  # 60 seconds video
    # Loop breaks before adding any chapter, resulting in an empty list
    assert chapters == []


def test_extract_chapters_start_greater_than_end_break():
    # Second chapter's start time is earlier than the first chapter's end time – break
    description = (
        "First <a onclick=\"yt.www.watch.player.seekTo('0')\">0:30</a>"
        "<br/>"
        "Second <a onclick=\"yt.www.watch.player.seekTo('0')\">0:20</a>"
    )
    chapters = yt_mod.YoutubeIE._extract_chapters(description, 120)
    # Only the first chapter should be present because the loop breaks on the inconsistency
    assert len(chapters) == 1
    assert chapters[0]["title"] == "First"
    assert chapters[0]["start_time"] == pytest.approx(30)
    # End time is taken from the next chapter's timestamp (20 seconds) but loop breaks before adding it
    # Hence end_time should be the video duration (120) as the break occurs after computing end_time
    assert chapters[0]["end_time"] == pytest.approx(120)


def test_extract_chapters_end_exceeds_duration_adjust():
    # End time parsed from the next chapter exceeds video duration – it should be capped
    description = (
        "Start <a onclick=\"yt.www.watch.player.seekTo('0')\">0:10</a>"
        "<br/>"
        "Later <a onclick=\"yt.www.watch.player.seekTo('0')\">2:00</a>"
    )
    chapters = yt_mod.YoutubeIE._extract_chapters(description, 90)  # 1:30 video
    assert len(chapters) == 2
    # First chapter end time (2:00 = 120s) exceeds duration, should be capped to 90s
    assert chapters[0]["end_time"] == pytest.approx(90)
    # Second (last) chapter ends at video duration
    assert chapters[1]["end_time"] == pytest.approx(90)

# ---------------------------------------------------------------------------
# Test for YoutubePlaylistsBaseInfoExtractor._real_extract
# ---------------------------------------------------------------------------

class DummyPlaylistExtractor(yt_mod.YoutubePlaylistsBaseInfoExtractor):
    def __init__(self):
        super().__init__(downloader=DummyDownloader())

    # Stub methods required by _real_extract
    def _match_id(self, url):
        return "PLTEST"

    def _download_webpage(self, url, playlist_id):
        return "<html></html>"

    def _og_search_title(self, webpage, fatal=True):
        return "Test Playlist Title"

    def _entries(self, webpage, playlist_id):
        return ["entry1", "entry2"]

def test_playlist_real_extract_returns_expected_structure():
    extractor = DummyPlaylistExtractor()
    result = extractor._real_extract("https://www.youtube.com/playlist?list=PLTEST")
    # The result should be a dict produced by InfoExtractor.playlist_result
    assert isinstance(result, dict)
    assert result.get("id") == "PLTEST"
    assert result.get("title") == "Test Playlist Title"
    assert result.get("entries") == ["entry1", "entry2"]
