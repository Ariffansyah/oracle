import os
import tempfile
import types
from urllib.parse import urlparse

import pytest

# Import the modules under test
from ansible.cli import galaxy as galaxy_cli
from ansible.galaxy import collection as collection_mod
from ansible import context
from ansible.utils.display import Display

# Helper to silence display output during tests
class DummyDisplay:
    def __getattr__(self, name):
        # Return a no‑op callable for any display method (vvv, vvvv, warning, etc.)
        return lambda *args, **kwargs: None

# Replace the global display used by the modules with a dummy to avoid clutter
original_display = galaxy_cli.display
original_collection_display = collection_mod.display

galaxy_cli.display = DummyDisplay()
collection_mod.display = DummyDisplay()

def teardown_module(module):
    # Restore original displays after all tests run
    galaxy_cli.display = original_display
    collection_mod.display = original_collection_display

def test_execute_install_collection_partition(monkeypatch):
    """Exercise the new collection input handling path.

    The commit removed the file/URL detection logic and now always partitions the
    input string. We provide a string that looks like a URL (contains a scheme) but
    has no ':' separator, ensuring the code follows the new branch.
    """
    # Prepare a temporary directory to act as the collections output path
    with tempfile.TemporaryDirectory() as tmpdir:
        # Ensure the temporary directory is part of the configured collection paths
        monkeypatch.setattr(galaxy_cli.C, "COLLECTIONS_PATHS", [tmpdir], raising=False)

        # Mock install_collections to capture its arguments without performing real work
        called = {}
        def fake_install_collections(requirements, output_path, api_servers, validate_certs, ignore_errors,
                                      no_deps, force, force_deps):
            called["requirements"] = requirements
            called["output_path"] = output_path
            called["api_servers"] = api_servers
            called["validate_certs"] = validate_certs
            called["ignore_errors"] = ignore_errors
            called["no_deps"] = no_deps
            called["force"] = force
            called["force_deps"] = force_deps
            # Simulate successful installation by doing nothing
            return None
        monkeypatch.setattr(collection_mod, "install_collections", fake_install_collections)

        # Set up the global CLI context expected by GalaxyCLI.execute_install
        context.CLIARGS = {
            "type": "collection",
            "args": ["http://example.com/fake-collection.tar.gz"],
            "force": False,
            "collections_path": tmpdir,
            "ignore_certs": False,
            "ignore_errors": False,
            "requirements": None,
            "no_deps": True,
            "force_with_deps": False,
        }

        # Instantiate the CLI object (no command‑line args needed for this test)
        cli = galaxy_cli.GalaxyCLI([])
        # Provide a dummy api_servers attribute expected by the call
        cli.api_servers = []

        # Execute the method under test
        result = cli.execute_install()

        # Verify the method returns the expected success code
        assert result == 0
        # Verify that the requirements list was built using simple partitioning
        # The input string has no ':' so the whole string becomes the name and the
        # requirement defaults to '*'.
        expected_requirements = [("http://example.com/fake-collection.tar.gz", "*", None)]
        assert called["requirements"] == expected_requirements
        # The output path should have been normalised to include the 'ansible_collections'
        # sub‑directory because the temporary directory name is not that exact name.
        assert os.path.basename(called["output_path"]) == "ansible_collections"

def test_get_collection_info_file_and_url(monkeypatch):
    """Test the two branches of _get_collection_info.

    1. When the collection argument points to an existing file, the function should
       treat it as a tar artifact and set ``b_tar_path`` accordingly.
    2. When the collection argument is a URL (any scheme), the function should call
       ``_download_file`` and use its return value as ``b_tar_path``.
    """
    # Create a temporary empty file to act as a local tar artifact
    with tempfile.NamedTemporaryFile() as tmpfile:
        collection_path = tmpfile.name

        # Prepare dummy arguments for the function call
        dep_map = {}
        existing_collections = {}
        requirement = "*"
        source = None
        b_temp_path = tempfile.mkdtemp()
        apis = []
        validate_certs = True
        force = False
        parent = None

        # Call the function with a real file path – this should hit the first branch
        req = collection_mod._get_collection_info(
            dep_map, existing_collections, collection_path, requirement,
            source, b_temp_path, apis, validate_certs, force, parent
        )
        # The function returns a CollectionRequirement instance; we only need to ensure
        # it did not raise and that the internal ``b_tar_path`` was set. The returned
        # object has a ``source_path`` attribute pointing to the tar file.
        assert hasattr(req, "source_path")
        assert os.path.samefile(req.source_path, collection_path)

        # ---------------------------------------------------------------------
        # Now test the URL branch. We monkey‑patch ``_download_file`` to avoid network I/O.
        # ---------------------------------------------------------------------
        downloaded_path = os.path.join(b_temp_path, "downloaded.tar.gz")
        # Create an empty file to represent the downloaded artifact
        open(downloaded_path, "a").close()

        def fake_download_file(url, dest_dir, *args, **kwargs):
            # Verify that the URL passed in matches what we expect
            assert url == "http://example.com/collection.tar.gz"
            return downloaded_path.encode()  # _download_file returns bytes

        monkeypatch.setattr(collection_mod, "_download_file", fake_download_file)

        # Call the function with a URL – this should trigger the ``elif urlparse(...).scheme`` branch
        url_collection = "http://example.com/collection.tar.gz"
        req_url = collection_mod._get_collection_info(
            dep_map, existing_collections, url_collection, requirement,
            source, b_temp_path, apis, validate_certs, force, parent
        )
        # The returned requirement should reference the path returned by our fake downloader
        assert hasattr(req_url, "source_path")
        assert os.path.samefile(req_url.source_path, downloaded_path)
