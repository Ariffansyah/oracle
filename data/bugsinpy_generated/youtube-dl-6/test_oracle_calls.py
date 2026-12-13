import pytest
import youtube_dl.utils as utils


def test_parse_dfxp_time_expr_empty():
    # Empty string should now return 0.0 (was None before the commit)
    assert utils.parse_dfxp_time_expr('') == 0.0


def test_parse_dfxp_time_expr_seconds():
    # Simple seconds expression with optional trailing 's'
    assert utils.parse_dfxp_time_expr('12.5s') == 12.5
    assert utils.parse_dfxp_time_expr('7') == 7.0


def test_parse_dfxp_time_expr_hms():
    # Hours:minutes:seconds format
    expr = '01:02:03.5'
    expected = 1 * 3600 + 2 * 60 + 3.5
    assert utils.parse_dfxp_time_expr(expr) == expected


def test_dfxp2srt_basic_begin_and_dur():
    # DFXP with a begin time and a duration (no explicit end)
    dfxp = (
        '<tt>'
        '  <body>'
        '    <div>'
        '      <p begin="0s" dur="2s">Hello world</p>'
        '    </div>'
        '  </body>'
        '</tt>'
    )
    srt = utils.dfxp2srt(dfxp)
    # Expected SRT entry (index 1)
    expected_time_begin = utils.srt_subtitles_timecode(0.0)
    expected_time_end = utils.srt_subtitles_timecode(2.0)
    expected_entry = f"1\n{expected_time_begin} --> {expected_time_end}\nHello world\n\n"
    assert srt == expected_entry


def test_dfxp2srt_missing_begin_raises_keyerror():
    # When the <p> element lacks a 'begin' attribute the new code accesses it via []
    dfxp = (
        '<tt>'
        '  <body>'
        '    <div>'
        '      <p dur="2s">Missing begin</p>'
        '    </div>'
        '  </body>'
        '</tt>'
    )
    with pytest.raises(KeyError):
        utils.dfxp2srt(dfxp)


def test_dfxp2srt_missing_end_uses_dur():
    # When 'end' is missing but 'dur' is present, the end time should be calculated
    dfxp = (
        '<tt>'
        '  <body>'
        '    <div>'
        '      <p begin="1.5s" dur="3.5s">Span test</p>'
        '    </div>'
        '  </body>'
        '</tt>'
    )
    srt = utils.dfxp2srt(dfxp)
    begin = 1.5
    end = begin + 3.5
    expected = (
        f"1\n{utils.srt_subtitles_timecode(begin)} --> {utils.srt_subtitles_timecode(end)}\n"
        f"Span test\n\n"
    )
    assert srt == expected
