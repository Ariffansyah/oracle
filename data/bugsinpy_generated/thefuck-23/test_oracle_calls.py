import os
import time
import tempfile
from thefuck import utils

def _clear_cache_files():
    """Remove any files created by the cache shelve database."""
    cache_path = os.path.join(tempfile.gettempdir(), '.thefuck-cache')
    for suffix in ['', '.bak', '.dat', '.dir', '.db']:
        try:
            os.remove(cache_path + suffix)
        except FileNotFoundError:
            pass

def test_cache_disabled_calls_function_each_time():
    """When caching is disabled the wrapped function should be executed on every call."""
    _clear_cache_files()
    utils.cache.disabled = True
    counter = {'c': 0}

    @utils.cache()
    def inc():
        counter['c'] += 1
        return counter['c']

    # first call executes the function
    assert inc() == 1
    # second call executes the function again because caching is disabled
    assert inc() == 2
    utils.cache.disabled = False
    _clear_cache_files()

def test_cache_miss_hit_and_invalidation():
    """Test cache miss, hit, and invalidation when a dependent file changes."""
    _clear_cache_files()
    # Create a temporary file that the cache will depend on
    fd, dep_path = tempfile.mkstemp()
    os.close(fd)
    try:
        # Initialise the file so it has a known modification time
        with open(dep_path, 'w') as f:
            f.write('initial')
        counter = {'c': 0}

        @utils.cache(dep_path)
        def inc():
            counter['c'] += 1
            return counter['c']

        # First call – cache miss, function runs
        assert inc() == 1
        # Second call – cache hit, function should not run again
        assert inc() == 1
        # Modify the dependent file to change its mtime (etag)
        time.sleep(1)  # ensure the filesystem registers a different timestamp
        with open(dep_path, 'a') as f:
            f.write('changed')
        os.utime(dep_path, None)
        # Third call – cache miss due to changed etag, function runs again
        assert inc() == 2
    finally:
        try:
            os.remove(dep_path)
        except OSError:
            pass
    _clear_cache_files()
