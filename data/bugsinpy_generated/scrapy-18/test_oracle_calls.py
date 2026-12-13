import pytest
from scrapy.responsetypes import ResponseTypes, Response


def test_from_content_disposition_normal():
    rt = ResponseTypes()
    # Typical header with a quoted filename
    rt.from_content_disposition('attachment; filename="example.txt"')


def test_from_content_disposition_bytes_ascii():
    rt = ResponseTypes()
    # ASCII bytes – should be decoded without error
    rt.from_content_disposition(b'attachment; filename="test.txt"')


def test_from_content_disposition_bytes_non_utf8():
    rt = ResponseTypes()
    # Bytes containing a latin‑1 character (0xe9 = "é").
    # The old implementation forced latin‑1 decoding; the new one uses the default
    # which may raise a UnicodeDecodeError on Python 3.8.
    rt.from_content_disposition(b'attachment; filename="caf\xe9.txt"')


def test_from_content_disposition_missing_parts():
    rt = ResponseTypes()
    # Header without the expected ';' and '=' parts – triggers IndexError and
    # falls back to returning the generic Response class.
    rt.from_content_disposition('attachment')
