import os
import shutil
import tempfile
from urllib.parse import urljoin, pathname2url

# Import the function under test
from keras.utils.data_utils import get_file


def _create_temp_source_file(content: bytes = b'hello world') -> str:
    """Create a temporary file on disk and return its absolute path."""
    src_dir = tempfile.mkdtemp()
    src_path = os.path.join(src_dir, 'source.txt')
    with open(src_path, 'wb') as f:
        f.write(content)
    return src_path


def _file_url(path: str) -> str:
    """Return a ``file://`` URL for the given absolute path."""
    return urljoin('file:', pathname2url(path))


def test_get_file_uses_home_keras_dir_even_if_KERAS_HOME_is_set():
    """When ``cache_dir`` is ``None`` the function should ignore ``KERAS_HOME``
    and always resolve to ``~/.keras`` (the home directory expanded via ``HOME``).
    """
    # Setup a temporary HOME directory so we don't touch the real user home.
    original_home = os.environ.get('HOME')
    temp_home = tempfile.mkdtemp()
    os.environ['HOME'] = temp_home

    # Set KERAS_HOME to a different location – the old implementation would have
    # used this, the new one must ignore it.
    original_keras_home = os.environ.get('KERAS_HOME')
    temp_keras_home = tempfile.mkdtemp()
    os.environ['KERAS_HOME'] = temp_keras_home

    # Create a source file that will be "downloaded" via a file:// URL.
    src_path = _create_temp_source_file()
    origin = _file_url(src_path)

    try:
        # Call the function with cache_dir=None (default).
        result_path = get_file('source.txt', origin, cache_dir=None)

        # Expected cache directory is $HOME/.keras/datasets
        expected_base = os.path.join(temp_home, '.keras')
        assert result_path.startswith(expected_base), (
            f"Result path {result_path!r} does not start with expected base {expected_base!r}")

        # Verify the file was actually copied.
        with open(result_path, 'rb') as f:
            data = f.read()
        assert data == b'hello world'
    finally:
        # Cleanup all temporary directories and restore environment variables.
        shutil.rmtree(temp_home, ignore_errors=True)
        shutil.rmtree(temp_keras_home, ignore_errors=True)
        if original_home is not None:
            os.environ['HOME'] = original_home
        else:
            os.environ.pop('HOME', None)
        if original_keras_home is not None:
            os.environ['KERAS_HOME'] = original_keras_home
        else:
            os.environ.pop('KERAS_HOME', None)
        # Remove the source file directory.
        shutil.rmtree(os.path.dirname(src_path), ignore_errors=True)


def test_get_file_respects_explicit_cache_dir_argument():
    """When an explicit ``cache_dir`` is provided the function must use it
    regardless of environment variables.
    """
    # Explicit cache directory (outside of HOME).
    explicit_cache = tempfile.mkdtemp()

    # Ensure KERAS_HOME and HOME are set to something else to prove they are ignored.
    original_home = os.environ.get('HOME')
    os.environ['HOME'] = tempfile.mkdtemp()
    original_keras_home = os.environ.get('KERAS_HOME')
    os.environ['KERAS_HOME'] = tempfile.mkdtemp()

    src_path = _create_temp_source_file(b'custom cache test')
    origin = _file_url(src_path)

    try:
        result_path = get_file('source.txt', origin, cache_dir=explicit_cache)
        # The result should be inside the explicit cache directory, under the default subdir.
        expected_prefix = os.path.join(explicit_cache, 'datasets')
        assert result_path.startswith(expected_prefix), (
            f"Result path {result_path!r} does not start with expected prefix {expected_prefix!r}")
        with open(result_path, 'rb') as f:
            assert f.read() == b'custom cache test'
    finally:
        shutil.rmtree(explicit_cache, ignore_errors=True)
        shutil.rmtree(os.path.dirname(src_path), ignore_errors=True)
        # Restore environment variables.
        if original_home is not None:
            os.environ['HOME'] = original_home
        else:
            os.environ.pop('HOME', None)
        if original_keras_home is not None:
            os.environ['KERAS_HOME'] = original_keras_home
        else:
            os.environ.pop('KERAS_HOME', None)


def test_get_file_uses_home_when_no_KERAS_HOME_and_no_cache_dir():
    """When neither ``KERAS_HOME`` nor ``cache_dir`` are set, the function should
    fall back to ``~/.keras`` derived from the ``HOME`` environment variable.
    """
    original_home = os.environ.get('HOME')
    temp_home = tempfile.mkdtemp()
    os.environ['HOME'] = temp_home
    # Ensure KERAS_HOME is not present.
    original_keras_home = os.environ.pop('KERAS_HOME', None)

    src_path = _create_temp_source_file(b'no env vars')
    origin = _file_url(src_path)

    try:
        result_path = get_file('source.txt', origin)
        expected_base = os.path.join(temp_home, '.keras')
        assert result_path.startswith(expected_base), (
            f"Result path {result_path!r} does not start with expected base {expected_base!r}")
        with open(result_path, 'rb') as f:
            assert f.read() == b'no env vars'
    finally:
        shutil.rmtree(temp_home, ignore_errors=True)
        if original_home is not None:
            os.environ['HOME'] = original_home
        else:
            os.environ.pop('HOME', None)
        if original_keras_home is not None:
            os.environ['KERAS_HOME'] = original_keras_home
        # Clean up source file.
        shutil.rmtree(os.path.dirname(src_path), ignore_errors=True)
