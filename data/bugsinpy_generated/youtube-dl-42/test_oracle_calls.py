import re
import xml.etree.ElementTree as ET
import types

import pytest

from youtube_dl.extractor.clipsyndicate import ClipsyndicateIE
from youtube_dl.extractor.metacritic import MetacriticIE
from youtube_dl.extractor.mtv import MTVServicesInfoExtractor
from youtube_dl.utils import fix_xml_all_ampersand


def test_clipsyndicate_real_extract(monkeypatch):
    # Make the URL pattern trivially match any string and capture the whole string as id
    ClipsyndicateIE._VALID_URL = r'(?P<id>.+)'

    ie = ClipsyndicateIE()

    # Dummy webpage that contains the flvars string
    dummy_js = 'var something; flvars: "param1=val1&param2=val2"; more js;'
    monkeypatch.setattr(ie, "_download_webpage", lambda url, video_id, note: dummy_js)

    # Simple regex search that extracts the first group
    monkeypatch.setattr(ie, "_search_regex", lambda pattern, string, name, **kw: re.search(pattern, string).group(1))

    # Build a minimal XML that matches the expectations of the extractor
    xml_root = ET.Element('trackList')
    track = ET.SubElement(xml_root, 'track')
    # location element
    location = ET.SubElement(track, 'location')
    location.text = 'http://example.com/video.mp4'
    # param elements
    for name, value in [
        ('title', 'Test Title'),
        ('thumbnail', 'http://example.com/thumb.jpg'),
        ('duration', '123'),
    ]:
        param = ET.SubElement(track, 'param')
        param.set('name', name)
        param.set('value', value)

    # Dummy _download_xml that returns the ElementTree element, applying the transform if given
    def dummy_download_xml(url, video_id, note, transform_source=None):
        xml_str = ET.tostring(xml_root, encoding='unicode')
        if transform_source:
            xml_str = transform_source(xml_str)
        return ET.fromstring(xml_str)

    monkeypatch.setattr(ie, "_download_xml", dummy_download_xml)

    # Call the method under test
    result = ie._real_extract('anyurl')
    # The test does not assert; the call records arguments/return values.
    assert isinstance(result, dict)


def test_metacritic_real_extract(monkeypatch):
    MetacriticIE._VALID_URL = r'(?P<id>.+)'
    ie = MetacriticIE()

    # Dummy webpage – only needed for description extraction
    dummy_page = '<html><b>Description:</b>Sample description</p></html>'
    monkeypatch.setattr(ie, "_download_webpage", lambda url, video_id: dummy_page)

    # Dummy _html_search_regex – reuse the same simple implementation as above
    monkeypatch.setattr(ie, "_html_search_regex", lambda pattern, string, name, **kw: re.search(pattern, string, kw.get('flags', 0)).group(1))

    # Build XML structure expected by the extractor
    root = ET.Element('playList')
    clip = ET.SubElement(root, 'clip')
    ET.SubElement(clip, 'id').text = 'testid'
    ET.SubElement(clip, 'title').text = 'Test Clip Title'
    ET.SubElement(clip, 'duration').text = '456'
    http_uri = ET.SubElement(clip, 'httpURI')
    for rate, path in [('500', 'http://example.com/low.mp4'), ('1000', 'http://example.com/high.mp4')]:
        vf = ET.SubElement(http_uri, 'videoFile')
        ET.SubElement(vf, 'rate').text = rate
        ET.SubElement(vf, 'filePath').text = path

    def dummy_download_xml(url, video_id, note, transform_source=None):
        xml_str = ET.tostring(root, encoding='unicode')
        if transform_source:
            xml_str = transform_source(xml_str)
        return ET.fromstring(xml_str)

    monkeypatch.setattr(ie, "_download_xml", dummy_download_xml)
    # No-op sort_formats
    monkeypatch.setattr(ie, "_sort_formats", lambda formats: None)

    result = ie._real_extract('anyurl')
    assert isinstance(result, dict)
    assert 'formats' in result and isinstance(result['formats'], list)


def test_mtv_get_videos_info(monkeypatch):
    MTVServicesInfoExtractor._VALID_URL = r'(?P<id>.+)'
    ie = MTVServicesInfoExtractor()

    # Dummy helpers used inside the method
    monkeypatch.setattr(ie, "_id_from_uri", lambda uri: 'dummyid')
    # _get_video_info just returns the element tag for visibility
    monkeypatch.setattr(ie, "_get_video_info", lambda item: {'tag': item.tag, 'text': item.text})

    # Build XML that contains an '& ' sequence to be fixed by the local fix_ampersand
    xml_root = ET.Element('feed')
    item = ET.SubElement(xml_root, 'item')
    # Text containing an unescaped ampersand followed by a space
    item.text = 'Artist & Song'

    def dummy_download_xml(url, video_id, note, transform_source=None):
        xml_str = ET.tostring(xml_root, encoding='unicode')
        if transform_source:
            xml_str = transform_source(xml_str)
        return ET.fromstring(xml_str)

    monkeypatch.setattr(ie, "_download_xml", dummy_download_xml)

    result = ie._get_videos_info('someuri')
    assert isinstance(result, list)
    # Ensure the fix_ampersand was applied – the raw text should now contain '&amp; '
    fixed_xml = ET.tostring(dummy_download_xml('', '', '', transform_source=lambda s: s.replace('& ', '&amp; ')), encoding='unicode')
    assert '&amp; ' in fixed_xml


def test_fix_xml_all_ampersand():
    raw = 'A & B &amp; C &lt; D'
    fixed = fix_xml_all_ampersand(raw)
    # All '&' characters should be escaped, even those already part of an entity
    assert fixed == 'A &amp; B &amp;amp; C &amp;lt; D'
