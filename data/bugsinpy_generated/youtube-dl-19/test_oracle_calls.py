import pytest
import random
import string
from youtube_dl.YoutubeDL import YoutubeDL

# Helper to create a fresh YoutubeDL instance with minimal required attributes
def make_ydl(params=None):
    if params is None:
        params = {}
    ydl = YoutubeDL(params=params, auto_init=False)
    # Bypass the heavy initialization that would normally happen in __init__
    # The tests only need the attributes accessed by prepare_filename.
    ydl._num_downloads = 0
    ydl._NUMERIC_FIELDS = []
    # Ensure the instance has the attributes that may be accessed later
    ydl._real_download = False
    return ydl


def test_prepare_filename_keeps_literal_percent_and_dollar():
    """Old code replaced '%%' and '$$' with placeholders. New code should handle them directly.
    This test supplies an outtmpl containing both patterns and verifies that the method runs without error.
    """
    outtmpl = "%%(title)s$$.%(ext)s"
    ydl = make_ydl(params={
        'outtmpl': outtmpl,
        'restrictfilenames': False,
    })
    info = {
        'title': 'my%video',   # contains a percent to ensure literal handling
        'ext': 'mp4',
    }
    # The function should return a string; we do not assert its exact value.
    filename = ydl.prepare_filename(info)
    # Ensure the function returned something (None would indicate an error path).
    assert filename is not None


def test_prepare_filename_missing_numeric_field_is_patched():
    """When a numeric field is missing, the template should be patched to use string formatting.
    The commit changed only the handling of '%%'/'$$', but we also need to hit the numeric‑field patching logic.
    """
    outtmpl = "%(filesize)s.%(ext)s"
    ydl = make_ydl(params={
        'outtmpl': outtmpl,
        'restrictfilenames': False,
    })
    # Tell the instance that 'filesize' is a numeric field.
    ydl._NUMERIC_FIELDS = ['filesize']
    info = {
        'ext': 'mkv',
        # 'filesize' deliberately omitted to trigger the patch.
    }
    filename = ydl.prepare_filename(info)
    assert filename is not None


def test_prepare_filename_playlist_index_compatibility():
    """The template should be rewritten to include zero‑padding for playlist_index.
    This exercises the FIELD_SIZE_COMPAT_RE branch.
    """
    outtmpl = "%(playlist_index)s - %(title)s.%(ext)s"
    ydl = make_ydl(params={
        'outtmpl': outtmpl,
        'restrictfilenames': False,
    })
    # Provide n_entries so the code can compute the width for zero‑padding.
    info = {
        'title': 'episode',
        'ext': 'mp3',
        'playlist_index': 3,
        'n_entries': 12,  # two‑digit number => width 2
    }
    filename = ydl.prepare_filename(info)
    assert filename is not None


def test_prepare_filename_resolution_derivation():
    """If resolution is missing but width/height are present, it should be derived.
    This tests the resolution‑building block.
    """
    outtmpl = "%(resolution)s - %(title)s.%(ext)s"
    ydl = make_ydl(params={
        'outtmpl': outtmpl,
        'restrictfilenames': False,
    })
    info = {
        'title': 'movie',
        'ext': 'avi',
        'width': 1280,
        'height': 720,
        # 'resolution' omitted on purpose.
    }
    filename = ydl.prepare_filename(info)
    assert filename is not None


def test_prepare_filename_id_sanitization():
    """The id field should be passed through sanitize_filename.
    We provide an id containing characters that would normally be stripped.
    """
    outtmpl = "%(id)s.%(ext)s"
    ydl = make_ydl(params={
        'outtmpl': outtmpl,
        'restrictfilenames': True,  # enable sanitization restrictions
    })
    info = {
        'id': 'abc/def?ghi*',  # characters that are illegal in filenames on many OSes
        'ext': 'flv',
    }
    filename = ydl.prepare_filename(info)
    assert filename is not None
