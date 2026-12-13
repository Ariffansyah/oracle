import os
import shutil
import tempfile
import contextlib

# Import the module under test
from lib.ansible.galaxy import collection as coll_mod

# ---------------------------------------------------------------------------
# Helper context managers that replace the original ones in the module.
# They are lightweight and clean up any temporary directories they create.
# ---------------------------------------------------------------------------

def _dummy_display_progress():
    @contextlib.contextmanager
    def _cm():
        yield
    return _cm()


def _dummy_tempdir():
    @contextlib.contextmanager
    def _cm():
        path = tempfile.mkdtemp()
        try:
            yield path
        finally:
            shutil.rmtree(path, ignore_errors=True)
    return _cm()

# ---------------------------------------------------------------------------
# Minimal stand‑in objects that satisfy the attributes accessed by
# ``verify_collections``.  They perform no real work – they merely allow the
# function to run without touching the network or the filesystem beyond the
# temporary collection directory we create for the test.
# ---------------------------------------------------------------------------

class DummyLocal:
    def verify(self, remote, search_path, temp_tar_path):
        # No verification logic needed for the test.
        pass


class DummyRemote:
    class Metadata:
        download_url = "http://example.com/fake.tar.gz"

    metadata = Metadata()

    class API:
        def _add_auth_token(self, headers, url, required=False):
            # No token handling required.
            pass

    api = API()


class DummyRequirement:
    @staticmethod
    def from_path(path, flag):
        # Return a dummy local collection object.
        return DummyLocal()

    @staticmethod
    def from_name(name, apis, version, flag, parent=None, allow_pre_release=False):
        # Return a dummy remote collection object.
        return DummyRemote()


# ---------------------------------------------------------------------------
# Test case
# ---------------------------------------------------------------------------

def test_verify_collections_missing_manifest():
    """Exercise the code path that used to require a MANIFEST.json.

    Prior to the commit, the function raised ``AnsibleError`` when a collection
    directory existed without a ``MANIFEST.json`` file.  The commit removed that
    check, so after the change the call should succeed.
    """

    # Create a temporary directory that mimics a collection path.
    base_dir = tempfile.mkdtemp()
    try:
        namespace = "my_ns"
        name = "my_coll"
        collection_path = os.path.join(base_dir, namespace, name)
        os.makedirs(collection_path)
        # Intentionally *do not* create a MANIFEST.json file.

        # -------------------------------------------------------------------
        # Patch the module's external dependencies with the lightweight dummies.
        # -------------------------------------------------------------------
        coll_mod.CollectionRequirement = DummyRequirement
        coll_mod._download_file = lambda *args, **kwargs: os.path.join(base_dir, "downloaded.tar.gz")
        coll_mod._display_progress = lambda: _dummy_display_progress()
        coll_mod._tempdir = lambda: _dummy_tempdir()
        # ``display`` is used only for warnings; provide a no‑op implementation.
        if not hasattr(coll_mod, "display"):
            class _DummyDisplay:
                @staticmethod
                def warning(msg):
                    pass

            coll_mod.display = _DummyDisplay()

        # -------------------------------------------------------------------
        # Call the function under test.
        # -------------------------------------------------------------------
        collections = [(f"{namespace}.{name}", "1.0.0")]
        search_paths = [base_dir]
        coll_mod.verify_collections(
            collections,
            search_paths,
            apis={},
            validate_certs=True,
            ignore_errors=False,
        )
    finally:
        # Clean up the temporary directory regardless of test outcome.
        shutil.rmtree(base_dir, ignore_errors=True)
