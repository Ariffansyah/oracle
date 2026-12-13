import pytest
import datetime
from youtube_dl.utils import (
    AttrParser,
    MetaParser,
    ExtractorError,
    DownloadError,
    PostProcessingError,
    ContentTooShortError,
    DateRange,
    locked_file,
    OnDemandPagedList,
    InAdvancePagedList,
    js_to_json,
)

def test_attr_parser_init():
    parser = AttrParser('class', 'value')
    assert parser.attribute == 'class'
    assert parser.value == 'value'

def test_meta_parser_init():
    parser = MetaParser('name')
    assert parser.name == 'name'

def test_extractor_error_without_cause():
    err = ExtractorError('msg', expected=False, video_id='vid')
    # video_id should be prefixed and bug‑report text should be present
    err_str = str(err)
    assert err_str.startswith('vid: msg')
    assert 'please report this issue' in err_str

def test_extractor_error_with_cause():
    cause_exc = ValueError('cause')
    err = ExtractorError('msg', cause=cause_exc, video_id='vid')
    err_str = str(err)
    # the removed code would have added "caused by", ensure it is not present
    assert 'caused by' not in err_str
    assert err.cause is cause_exc

def test_download_error():
    err = DownloadError('download failed')
    assert isinstance(err, Exception)
    assert err.args[0] == 'download failed'

def test_post_processing_error():
    err = PostProcessingError('postproc')
    assert err.msg == 'postproc'

def test_content_too_short_error():
    err = ContentTooShortError(10, 20)
    assert err.downloaded == 10
    assert err.expected == 20

def test_date_range_normal():
    dr = DateRange('2020-01-01', '2020-12-31')
    assert dr.start <= dr.end

def test_date_range_invalid():
    with pytest.raises(ValueError):
        DateRange('2021-01-01', '2020-01-01')

def test_locked_file(tmp_path):
    p = tmp_path / "test.txt"
    p.write_text("hello")
    lf = locked_file(str(p), 'r')
    content = lf.f.read()
    lf.f.close()
    assert content == "hello"

def test_on_demand_paged_list():
    def pagefunc(page):
        return [page]
    opl = OnDemandPagedList(pagefunc, 5)
    assert opl._pagefunc is pagefunc
    assert opl._pagesize == 5

def test_in_advance_paged_list():
    def pagefunc(page):
        return [page]
    iapl = InAdvancePagedList(pagefunc, 3, 10)
    assert iapl._pagefunc is pagefunc
    assert iapl._pagecount == 3
    assert iapl._pagesize == 10

def test_js_to_json():
    code = "{a: [1,2], b: {c:3}, d: 'text', e: \"more\"}"
    json_code = js_to_json(code)
    # Keys must be quoted, single‑quoted values become double‑quoted, brackets/braces stay
    assert '"a": [1,2]' in json_code
    assert '"b": {"c":3}' in json_code
    assert '"d": "text"' in json_code
    assert '"e": "more"' in json_code
