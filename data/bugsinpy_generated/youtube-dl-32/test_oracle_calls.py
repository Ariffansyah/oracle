import json
import re

import pytest

from youtube_dl.utils import strip_jsonp
from youtube_dl.extractor.npo import NPOIE


def test_strip_jsonp_with_comment():
    # Input contains a JavaScript callback with a trailing comment.
    # The old implementation stripped the comment, the new one does not.
    input_str = 'callback({"a": 1}); // this is a comment'
    result = strip_jsonp(input_str)
    # No assertions; the test runner records the return value.
    _ = result


def test_strip_jsonp_without_comment():
    # Input contains a callback without a comment.
    input_str = 'callback({"a": 2});'
    result = strip_jsonp(input_str)
    _ = result


def test_npoie_get_info():
    # Create an instance of the extractor and monkey‑patch network‑related methods.
    ie = NPOIE()

    # Mock _download_json to handle the different URLs used in _get_info.
    def fake_download_json(url, video_id, note=None, transform_source=None):
        if 'metadata/aflevering' in url:
            # Simulate the JSON wrapped in a JavaScript callback with a newline comment.
            raw = (
                'parseMetadata({"pubopties": ["adaptive", "h264_sb"], '
                '"titel": "Test Title", "info": "Test description", '
                '"images": [{"url": "http://img1"}, {"url": "http://img2"}], '
                '"gidsdatum": "20210101", "tijdsduur": "5:00"});\n// comment'
            )
            if transform_source:
                raw = transform_source(raw)
            return json.loads(raw)
        if 'odi/?prid=' in url:
            # Return format‑specific information.
            if 'adaptive' in url:
                return {'streams': ['http://example.com/stream.m3u8']}
            return {'url': 'http://example.com/video.mp4'}
        if 'stream.m3u8' in url:
            # The JSON fetched after appending &type=json.
            return {'url': 'http://example.com/stream.m3u8'}
        # Fallback – should not be reached in this test.
        return {}

    # Mock _download_webpage to provide a page containing the token.
    def fake_download_webpage(url, video_id, note=None):
        if 'npoplayer/i.js' in url:
            return 'npoplayer.token = "TOKEN123";'
        return ''

    # Mock _search_regex to extract the token from the fake webpage.
    def fake_search_regex(pattern, string, name):
        m = re.search(pattern, string)
        return m.group(1) if m else None

    # Mock _extract_m3u8_formats to return a simple format dict.
    def fake_extract_m3u8_formats(url, video_id):
        return [{'url': url, 'format_id': 'hls', 'ext': 'mp4'}]

    # Mock _sort_formats – does nothing for the test.
    def fake_sort_formats(formats):
        pass

    # Apply the monkey patches.
    ie._download_json = fake_download_json
    ie._download_webpage = fake_download_webpage
    ie._search_regex = fake_search_regex
    ie._extract_m3u8_formats = fake_extract_m3u8_formats
    ie._sort_formats = fake_sort_formats

    # Execute the method under test.
    info = ie._get_info('test_video_id')
    _ = info
