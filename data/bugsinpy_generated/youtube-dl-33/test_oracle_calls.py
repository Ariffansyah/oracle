import calendar
import datetime
import re
from unittest import mock

import youtube_dl.extractor.drtv as drtv
from youtube_dl.utils import parse_iso8601


class DummyDownloader:
    def __init__(self):
        self.params = {}


class DummyMatch:
    def group(self, name):
        return "testid"


def _dummy_download_json(url, video_id, note):
    # The URL should contain the video_id extracted above
    # Return a minimal JSON structure that exercises the changed code paths
    return {
        "Data": [{
            "Title": "Sample Title",
            "Description": "Sample Description",
            "CreatedTime": "2021-01-01T12:34:56+02:00",
            "Assets": [
                {"Kind": "Image", "Uri": "http://example.com/thumb.jpg"},
                {
                    "Kind": "VideoResource",
                    "DurationInMilliseconds": 123456,
                    "RestrictedToDenmark": False,
                    "Links": [
                        {"Target": "HDS", "Uri": "http://example.com/video", "FileFormat": "flv"},
                        {"Target": "MP4", "Uri": "http://example.com/video2", "FileFormat": "mp4"},
                    ],
                    "SubtitlesList": [
                        {"Language": "Danish", "Uri": "http://example.com/sub.vtt"}
                    ]
                }
            ]
        }]
    }


def test_drtv_real_extract_basic():
    # Patch re.match used inside DRTVIE._real_extract to return a dummy match object
    with mock.patch("youtube_dl.extractor.drtv.re.match", return_value=DummyMatch()):
        ie = drtv.DRTVIE(DummyDownloader())
        # Stub out methods that would otherwise perform network I/O or complex processing
        ie._download_json = _dummy_download_json
        ie._sort_formats = lambda formats: None
        ie._list_available_subtitles = lambda video_id, subtitles: None
        ie.extract_subtitles = lambda video_id, subtitles: subtitles
        # Call the method under test; any exception will be recorded by the test harness
        result = ie._real_extract("http://any.url/that/matches")
        # Access a few fields to ensure the code paths were exercised (no assertions needed)
        _ = result["id"]
        _ = result["title"]
        _ = result["timestamp"]
        _ = result["formats"]
        _ = result["subtitles"]


def test_parse_iso8601_with_timezone_offset():
    # Date string with a positive timezone offset; the regex change should match the offset
    ts = parse_iso8601("2021-01-01T12:34:56+02:00")
    _ = ts  # value is recorded by the test harness


def test_parse_iso8601_with_utc_z():
    # Date string ending with 'Z' (UTC); the new regex should match this case as well
    ts = parse_iso8601("2021-01-01T12:34:56Z")
    _ = ts


def test_parse_iso8601_without_timezone():
    # Date string without any timezone information; should be parsed directly
    ts = parse_iso8601("2021-01-01T12:34:56")
    _ = ts
