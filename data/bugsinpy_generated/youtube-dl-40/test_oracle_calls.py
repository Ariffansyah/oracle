import io
from struct import pack

def test_flvreader_read_unsigned_long_long():
    from youtube_dl.downloader.f4m import FlvReader
    data = pack('!Q', 0x0102030405060708)
    fr = FlvReader(data)
    fr.read_unsigned_long_long()


def test_flvreader_read_unsigned_int():
    from youtube_dl.downloader.f4m import FlvReader
    data = pack('!I', 0x0A0B0C0D)
    fr = FlvReader(data)
    fr.read_unsigned_int()


def test_flvreader_read_unsigned_char():
    from youtube_dl.downloader.f4m import FlvReader
    data = pack('!B', 0x7F)
    fr = FlvReader(data)
    fr.read_unsigned_char()


def test_write_flv_header():
    from youtube_dl.downloader.f4m import write_flv_header
    stream = io.BytesIO()
    metadata = b'hello'
    write_flv_header(stream, metadata)


def test_uppercase_escape():
    from youtube_dl.utils import uppercase_escape
    s = r'\U0001F600'
    uppercase_escape(s)
