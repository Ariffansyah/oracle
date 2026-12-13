import os
import tempfile
import pytest
from luigi.file import LocalFileSystem, LocalTarget

def test_local_filesystem_move_creates_missing_dir():
    with tempfile.TemporaryDirectory() as tmpdir:
        fs = LocalFileSystem()
        # create source file
        src = os.path.join(tmpdir, "src.txt")
        with open(src, "w") as f:
            f.write("data")
        # destination path in a non-existing subdirectory
        dest_dir = os.path.join(tmpdir, "subdir")
        dest = os.path.join(dest_dir, "dest.txt")
        # ensure dest_dir does not exist
        assert not os.path.exists(dest_dir)
        # perform move
        fs.move(src, dest)
        # after move, dest should exist and src should not
        assert os.path.isfile(dest)
        assert not os.path.exists(src)
        # directory should have been created
        assert os.path.isdir(dest_dir)

def test_local_filesystem_move_raise_if_exists():
    with tempfile.TemporaryDirectory() as tmpdir:
        fs = LocalFileSystem()
        src = os.path.join(tmpdir, "src.txt")
        dest = os.path.join(tmpdir, "dest.txt")
        # create both files
        for path in (src, dest):
            with open(path, "w") as f:
                f.write("data")
        # attempt move with raise_if_exists=True should raise RuntimeError
        with pytest.raises(RuntimeError) as exc:
            fs.move(src, dest, raise_if_exists=True)
        assert "Destination exists" in str(exc.value)
        # ensure files unchanged
        assert os.path.isfile(src)
        assert os.path.isfile(dest)

def test_local_target_move_delegates_to_filesystem():
    with tempfile.TemporaryDirectory() as tmpdir:
        src = os.path.join(tmpdir, "src.txt")
        with open(src, "w") as f:
            f.write("content")
        target = LocalTarget(src)
        dest = os.path.join(tmpdir, "sub", "dest.txt")
        # perform move via LocalTarget
        target.move(dest)
        # verify move
        assert os.path.isfile(dest)
        assert not os.path.exists(src)
        # directory should exist
        assert os.path.isdir(os.path.dirname(dest))
