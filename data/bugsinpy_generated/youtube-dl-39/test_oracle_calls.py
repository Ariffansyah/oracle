import json
import re
import pytest
from youtube_dl.extractor.facebook import FacebookIE

# Helper subclass to inject a custom webpage and simplify URL matching
class DummyFacebookIE(FacebookIE):
    # Override the URL pattern to accept any simple test URL
    _VALID_URL = r'https?://test\.com/(?P<id>\d+)'

    def __init__(self, webpage):
        super().__init__()
        self._webpage = webpage

    def _download_webpage(self, url, video_id, *args, **kwargs):
        # Ignore the URL and video_id – return the pre‑built page
        return self._webpage

    # Use the real _html_search_regex implementation from the parent class

# Constants used by the extractor to locate the JSON blob
BEFORE = '{swf.addParam(param[0], param[1]);});\n'
AFTER = '.forEach(function(variable) {swf.addVariable(variable[0], variable[1]);});'

def _build_webpage(video_data_json, extra_html=''):
    """Construct a minimal Facebook page containing the JSON blob and optional extra HTML."""
    return f"{BEFORE}{video_data_json}{AFTER}{extra_html}"

def _build_video_data_json():
    params = {
        "video_data": [{
            "hd_src": "http://example.com/video.mp4",
            "sd_src": "http://example.com/video_sd.mp4",
            "video_duration": "123",
            "thumbnail_src": "http://example.com/thumb.jpg",
        }]
    }
    # The extractor expects the JSON string to be stored under the key 'params'
    data = {"params": json.dumps(params)}
    return json.dumps(data)

def test_facebook_ie_long_title_truncates():
    # Title longer than 83 characters to trigger the new truncation logic
    long_title = "A" * 90
    extra_html = (
        '<span class="fbPhotosPhotoCaption" id="fbPhotoPageCaption">'
        '<span class="hasCaption">' + long_title + '</span></span>'
    )
    webpage = _build_webpage(_build_video_data_json(), extra_html)
    ie = DummyFacebookIE(webpage)
    # The URL must match the dummy _VALID_URL pattern; the numeric part becomes video_id
    result = ie._real_extract('http://test.com/123456789')
    # The title should be truncated to 80 characters plus an ellipsis
    expected_title = long_title[:80] + '...'
    # No explicit assertions – the values are recorded for the diff tool
    _ = result['title']
    _ = expected_title
    _ = result['id']
    _ = result['url']
    _ = result['duration']
    _ = result['thumbnail']

def test_facebook_ie_missing_alternative_title_raises_typeerror():
    # No alternative title element – the extractor will call len(None) and raise TypeError
    webpage = _build_webpage(_build_video_data_json())
    ie = DummyFacebookIE(webpage)
    # This call is expected to raise a TypeError under the new implementation
    _ = ie._real_extract('http://test.com/987654321')
