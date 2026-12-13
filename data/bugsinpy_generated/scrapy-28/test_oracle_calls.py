import os
import tempfile
import logging

from scrapy.dupefilters import RFPDupeFilter


def test_rfpdupefilter_init_with_existing_file():
    """Instantiate RFPDupeFilter with a path containing a pre‑populated
    ``requests.seen`` file. The test returns the ``fingerprints`` set so the
    recording harness can capture the side‑effects of the ``__init__`` call.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = os.path.join(tmpdir, 'requests.seen')
        # Create a file with two fingerprint lines.
        with open(file_path, 'w') as f:
            f.write('fp1\n')
            f.write('fp2\n')
        # Initialise the filter – this is the changed function.
        filter_obj = RFPDupeFilter(path=tmpdir)
        # Ensure the file handle is closed to avoid resource leaks.
        if getattr(filter_obj, 'file', None):
            try:
                filter_obj.file.close()
            except Exception:
                pass
        # Return the fingerprints set for the recorder.
        return filter_obj.fingerprints


def test_rfpdupefilter_init_without_path():
    """Instantiate RFPDupeFilter without a path. The ``fingerprints`` set should
    be empty regardless of the commit change. The return value is recorded.
    """
    filter_obj = RFPDupeFilter()
    return filter_obj.fingerprints


def test_rfpdupefilter_init_debug_flag():
    """Instantiate RFPDupeFilter with ``debug=True`` and return the flag value.
    This exercises the unchanged part of the constructor but ensures the
    function is called with a different argument set.
    """
    filter_obj = RFPDupeFilter(debug=True)
    return filter_obj.debug
