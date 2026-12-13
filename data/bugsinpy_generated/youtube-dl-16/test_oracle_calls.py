import io
import os
import tempfile
import shutil
import pytest

from youtube_dl.utils import dfxp2srt
from youtube_dl.postprocessor.ffmpeg import FFmpegSubtitlesConvertorPP

# Minimal dummy downloader that records messages
class DummyDownloader:
    def __init__(self):
        self.messages = []
    def to_screen(self, msg):
        self.messages.append(msg)

# Helper to create a tiny DFXP file with UTF‑8 characters
DFXP_SAMPLE = '''<?xml version="1.0" encoding="UTF-8"?>
<tt xmlns="http://www.w3.org/ns/ttml">
  <body>
    <div>
      <p begin="0s" end="2s">Héllo – тест</p>
    </div>
  </body>
</tt>'''

def test_dfxp2srt_accepts_string():
    """After the commit dfxp2srt expects a *string* (unicode) input.
    The function should return a string (the SRT representation) without
    raising an exception.
    """
    # The function works with a simple DFXP string; we don't assert the exact
    # output – the purpose is to record the return value.
    result = dfxp2srt(DFXP_SAMPLE)
    # Ensure the result is a string (unicode in Python 3)
    assert isinstance(result, str)

def test_dfxp2srt_rejects_bytes():
    """Passing a bytes object should now raise an AttributeError because the
    implementation tries to call ``encode`` on the argument.
    """
    with pytest.raises(AttributeError):
        dfxp2srt(DFXP_SAMPLE.encode('utf-8'))

def test_ffmpeg_subtitles_convertor_reads_file_as_text():
    """The FFmpegSubtitlesConvertorPP should open DFXP files using ``io.open``
    in text mode with UTF‑8 encoding. This test creates a temporary DFXP file
    containing non‑ASCII characters, runs the post‑processor and checks that
    the corresponding SRT file is created.
    """
    tmp_dir = tempfile.mkdtemp()
    try:
        # Create a dummy video file (required only for the path handling)
        video_path = os.path.join(tmp_dir, 'video.mp4')
        with open(video_path, 'wb') as f:
            f.write(b'')

        # Create the DFXP subtitle file
        dfxp_path = os.path.join(tmp_dir, 'sub.en.dfxp')
        with io.open(dfxp_path, 'wt', encoding='utf-8') as f:
            f.write(DFXP_SAMPLE)

        # Information dict mimicking what youtube‑dl would pass
        info = {
            'filepath': video_path,
            'ext': 'mp4',
            'requested_subtitles': {
                'en': {
                    'ext': 'dfxp',
                    'filename': dfxp_path,
                }
            },
        }

        downloader = DummyDownloader()
        pp = FFmpegSubtitlesConvertorPP(downloader, {})
        # Prevent actual ffmpeg execution – we only want the file‑conversion part
        pp.run_ffmpeg = lambda *args, **kwargs: None
        pp.run_ffmpeg_multiple_files = lambda *args, **kwargs: None

        # Run the post‑processor; it should read the DFXP file using ``io.open``
        # and write an SRT file next to it.
        pp.run(info)

        # The expected SRT filename is derived via ``subtitles_filename``
        # which adds the new extension. Re‑use the same helper from the module.
        from youtube_dl.postprocessor.ffmpeg import subtitles_filename
        srt_path = subtitles_filename(video_path, 'en', 'srt')
        assert os.path.isfile(srt_path), "SRT file was not created"
        # Verify that the SRT file contains UTF‑8 text (the non‑ASCII chars)
        with io.open(srt_path, 'rt', encoding='utf-8') as f:
            content = f.read()
        assert isinstance(content, str)
        # The content should include the original subtitle text (in some form)
        assert 'Héllo' in content or 'тест' in content
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
