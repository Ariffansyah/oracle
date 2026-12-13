import pytest
import youtube_dl

# Helper to safely create a YoutubeDL instance with minimal options
def make_ydl():
    # Suppress any network or filesystem side‑effects by providing empty options
    return youtube_dl.YoutubeDL({})

def test_parse_simple_selector():
    ydl = make_ydl()
    # Triggers the SINGLE branch (NAME token)
    result = ydl._parse_format_spec('best')
    # Ensure the parser returns a list of selectors without raising
    assert isinstance(result, list)

def test_parse_choice_selector():
    ydl = make_ydl()
    # Triggers the '/' choice branch
    result = ydl._parse_format_spec('best/bestvideo')
    assert isinstance(result, list)

def test_parse_merge_selector():
    ydl = make_ydl()
    # Triggers the '+' merge branch
    result = ydl._parse_format_spec('bestvideo+bestaudio')
    assert isinstance(result, list)

def test_parse_group_selector():
    ydl = make_ydl()
    # Triggers the '(' group branch and the corresponding ')' handling
    result = ydl._parse_format_spec('(best)')
    assert isinstance(result, list)

def test_parse_filter_selector():
    ydl = make_ydl()
    # Triggers the '[' filter branch
    result = ydl._parse_format_spec('best[ext=mp4]')
    assert isinstance(result, list)

def test_parse_multiple_selectors():
    ydl = make_ydl()
    # Triggers the ',' separator handling
    result = ydl._parse_format_spec('best,bestvideo')
    assert isinstance(result, list)
