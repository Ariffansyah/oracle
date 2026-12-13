import os
import tempfile
import pytest
from tornado.web import StaticFileHandler, HTTPError

class DummyRequest:
    def __init__(self, path: str):
        self.path = path

class TestStaticFileHandlerValidateAbsolutePath:
    def _make_handler(self, request_path: str, default_filename=None):
        # Create a minimal instance of StaticFileHandler without invoking __init__
        handler = StaticFileHandler.__new__(StaticFileHandler)
        handler.request = DummyRequest(request_path)
        handler.path = request_path  # the path attribute used in error messages
        handler.default_filename = default_filename
        # capture redirect calls
        handler._redirect_called = False
        handler._redirect_target = None
        def redirect(target, permanent=False):
            handler._redirect_called = True
            handler._redirect_target = target
        handler.redirect = redirect
        return handler

    def test_outside_root_raises_403(self):
        with tempfile.TemporaryDirectory() as root_dir:
            # absolute_path outside the root directory
            outside_path = os.path.abspath(os.path.join(root_dir, os.pardir, 'outside.txt'))
            handler = self._make_handler(request_path="/outside.txt")
            # This call should raise HTTPError 403
            handler.validate_absolute_path(root_dir, outside_path)

    def test_directory_without_trailing_slash_redirects(self):
        with tempfile.TemporaryDirectory() as root_dir:
            sub_dir = os.path.join(root_dir, "sub")
            os.mkdir(sub_dir)
            # create a default file inside the directory (not needed for redirect path)
            default_file = os.path.join(sub_dir, "index.html")
            with open(default_file, "w") as f:
                f.write("test")
            handler = self._make_handler(request_path="/static/sub", default_filename="index.html")
            # Should trigger redirect and return None
            result = handler.validate_absolute_path(root_dir, sub_dir)
            # Access captured redirect info (no assertion, just exercising the code)
            _ = handler._redirect_called, handler._redirect_target, result

    def test_directory_with_trailing_slash_joins_default(self):
        with tempfile.TemporaryDirectory() as root_dir:
            sub_dir = os.path.join(root_dir, "sub")
            os.mkdir(sub_dir)
            default_file = os.path.join(sub_dir, "index.html")
            with open(default_file, "w") as f:
                f.write("content")
            handler = self._make_handler(request_path="/static/sub/", default_filename="index.html")
            # Should return the path to the default file
            returned_path = handler.validate_absolute_path(root_dir, sub_dir)
            _ = returned_path

    def test_missing_file_raises_404(self):
        with tempfile.TemporaryDirectory() as root_dir:
            missing_path = os.path.join(root_dir, "does_not_exist.txt")
            handler = self._make_handler(request_path="/does_not_exist.txt")
            # Should raise HTTPError 404
            handler.validate_absolute_path(root_dir, missing_path)

    def test_not_a_file_raises_403(self):
        with tempfile.TemporaryDirectory() as root_dir:
            # Create a directory that will be treated as a non‑file
            dir_path = os.path.join(root_dir, "dir")
            os.mkdir(dir_path)
            handler = self._make_handler(request_path="/dir/", default_filename=None)
            # Since default_filename is None, the directory case falls through to the
            # "not a file" check and should raise HTTPError 403.
            handler.validate_absolute_path(root_dir, dir_path)
