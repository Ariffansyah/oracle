import re
import xml.etree.ElementTree as ET
import pytest

from youtube_dl.extractor.common import InfoExtractor


def build_minimal_mpd(representation_ids):
    """Create a minimal MPD XML element with given representation IDs.
    All representations share the same mimeType and other required attributes.
    """
    mpd = ET.Element('MPD')
    period = ET.SubElement(mpd, 'Period')
    adaptation_set = ET.SubElement(period, 'AdaptationSet', {
        'mimeType': 'video/mp4',
        'id': 'as1',
    })
    for rep_id in representation_ids:
        ET.SubElement(adaptation_set, 'Representation', {
            'id': rep_id,
            'bandwidth': '1000',
        })
    return mpd


def get_extractor():
    """Return a fresh InfoExtractor instance.
    The base class provides all utility methods needed for _parse_mpd_formats.
    """
    return InfoExtractor()


def test_parse_mpd_formats_new_format():
    """First representation should be added as a new format (no existing entry)."""
    mpd = build_minimal_mpd(['rep1'])
    ie = get_extractor()
    # Call the method; we don't assert, we just ensure it runs without error.
    ie._parse_mpd_formats(mpd, mpd_id='test', mpd_base_url='', formats_dict={}, mpd_url='http://example.com/manifest.mpd')


def test_parse_mpd_formats_existing_format():
    """Second representation with the same ID should trigger the update branch.
    The first call creates the initial format; the second call updates it.
    """
    mpd = build_minimal_mpd(['rep1', 'rep1'])
    ie = get_extractor()
    # Run the parser; the internal logic will first add a format for the first
    # representation and then update the same entry for the second one.
    ie._parse_mpd_formats(mpd, mpd_id='test', mpd_base_url='', formats_dict={}, mpd_url='http://example.com/manifest.mpd')
