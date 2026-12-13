import re
import pytest
from youtube_dl.extractor.arte import ArteTVPlus7IE
from youtube_dl.utils import unified_strdate


def test_arte_tvplus7ie_upload_date_parsed_from_vda():
    # Prepare a fake JSON response with VDA containing a date and time
    fake_json = {
        'videoJsonPlayer': {
            'VID': '12345',
            'VTI': 'Test Title',
            'VDE': 'Test Description',
            # VDA includes a time part; only the date part should be used
            'VDA': '2020-02-01 12:00:00',
            'programImage': None,
            'VTU': {},
            # Provide at least one format that is not M3U8
            'VSR': {
                'fmt1': {
                    'videoFormat': 'MP4',
                    'quality': '720p',
                    'height': 720,
                    'bitrate': 1500,
                    'url': 'http://example.com/video.mp4',
                    'mediaType': 'http',
                }
            },
        }
    }

    ie = ArteTVPlus7IE()
    # Monkey‑patch the network method to return our fake JSON
    ie._download_json = lambda url, video_id: fake_json

    result = ie._extract_from_json_url('http://dummy', 'dummy_id', 'fr')
    # The upload_date should be derived from the date part of VDA
    assert result['upload_date'] == '20200201'
    # Basic sanity checks for other fields
    assert result['id'] == '12345'
    assert result['title'] == 'Test Title'
    assert isinstance(result['formats'], list) and len(result['formats']) == 1


def test_arte_tvplus7ie_upload_date_none_when_vda_missing():
    # VDA is absent; the code should fall back to an empty string and return None
    fake_json = {
        'videoJsonPlayer': {
            'VID': '67890',
            'VTI': 'Another Title',
            'VDE': 'Another Description',
            # No VDA key at all
            'programImage': None,
            'VTU': {},
            'VSR': {
                'fmt1': {
                    'videoFormat': 'MP4',
                    'quality': '480p',
                    'height': 480,
                    'bitrate': 800,
                    'url': 'http://example.com/video2.mp4',
                    'mediaType': 'http',
                }
            },
        }
    }

    ie = ArteTVPlus7IE()
    ie._download_json = lambda url, video_id: fake_json

    result = ie._extract_from_json_url('http://dummy', 'dummy_id', 'de')
    # Without VDA the upload_date should be None
    assert result['upload_date'] is None
    assert result['id'] == '67890'
    assert result['title'] == 'Another Title'


def test_unified_strdate_fails_on_removed_format():
    # The format "%d/%m/%Y %H:%M:%S" was removed from the parser.
    # Therefore a date string matching that pattern should now return None.
    date_str = '01/02/2020 12:34:56'
    assert unified_strdate(date_str) is None


def test_unified_strdate_parses_iso_date():
    # A supported ISO‑like format should still be parsed correctly.
    date_str = '2020-02-01'
    assert unified_strdate(date_str) == '20200201'
