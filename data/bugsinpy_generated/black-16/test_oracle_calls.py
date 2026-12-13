import os
import re
import sys
import traceback
from pathlib import Path
import pytest

# Import the function under test from the project module
import black

# Simple Report stub to capture calls to path_ignored
class DummyReport:
    def __init__(self):
        self.ignored = []

    def path_ignored(self, path: Path, reason: str):
        # Record the path and reason for later inspection
        self.ignored.append((path, reason))


def test_gen_python_files_in_dir_yields_python_file(tmp_path_factory):
    """A regular .py file inside the root directory should be yielded.

    This exercises the normal flow of the function after the commit.
    """
    # Create a temporary root directory
    root = Path(tmp_path_factory.mktemp("root"))
    sub_dir = root / "sub"
    sub_dir.mkdir()
    py_file = sub_dir / "example.py"
    py_file.write_text("# dummy python file")

    # Patterns: include any .py file, exclude nothing
    include_pat = re.compile(r"\\.py$")
    exclude_pat = re.compile(r"a^")  # matches nothing

    report = DummyReport()

    # Collect results
    results = list(
        black.gen_python_files_in_dir(
            path=root,
            root=root,
            include=include_pat,
            exclude=exclude_pat,
            report=report,
        )
    )

    # The yielded path should be the .py file we created
    assert py_file in results
    # No paths should have been reported as ignored
    assert report.ignored == []


def test_gen_python_files_in_dir_symlink_outside_root(tmp_path_factory):
    """A symlink inside the root that points outside should raise ValueError.

    Before the commit this situation was handled gracefully; after the commit
    the function attempts to ``relative_to`` the root and propagates the
    ``ValueError``. The test confirms that the exception is raised.
    """
    # Skip on platforms where symlinks cannot be created without special rights
    if not hasattr(os, "symlink"):
        pytest.skip("os.symlink not available on this platform")

    # Create a root directory and an external directory
    root = Path(tmp_path_factory.mktemp("root"))
    external = Path(tmp_path_factory.mktemp("external"))

    # Create a real file outside the root
    external_file = external / "outside.py"
    external_file.write_text("# outside file")

    # Inside the root, create a symlink that points to the external file
    link_path = root / "link_to_outside.py"
    try:
        os.symlink(external_file, link_path)
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f"cannot create symlink on this platform: {exc}")

    # Patterns: include any .py file, exclude nothing
    include_pat = re.compile(r"\\.py$")
    exclude_pat = re.compile(r"a^")

    report = DummyReport()

    # The function is expected to raise a ValueError because the symlink points
    # outside the root and ``relative_to`` fails.
    with pytest.raises(ValueError):
        list(
            black.gen_python_files_in_dir(
                path=root,
                root=root,
                include=include_pat,
                exclude=exclude_pat,
                report=report,
            )
        )

    # No ignored paths should have been recorded – the exception occurs before
    # any call to ``report.path_ignored``.
    assert report.ignored == []
