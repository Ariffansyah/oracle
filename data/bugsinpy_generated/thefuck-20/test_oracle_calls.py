import pytest
from thefuck.rules.dirty_unzip import _zip_file, get_new_command

class Cmd:
    def __init__(self, script):
        self.script = script

def test_zip_file_returns_zip_name():
    cmd = Cmd('unzip archive.zip')
    assert _zip_file(cmd) == 'archive.zip'

def test_zip_file_adds_zip_extension():
    cmd = Cmd('unzip archive')
    assert _zip_file(cmd) == 'archive.zip'

def test_zip_file_skips_flags():
    cmd = Cmd('unzip -q -c archive.zip')
    assert _zip_file(cmd) == 'archive.zip'

def test_zip_file_non_zip_then_adds():
    cmd = Cmd('unzip -q archive')
    assert _zip_file(cmd) == 'archive.zip'

def test_get_new_command_with_zip():
    cmd = Cmd('unzip archive.zip')
    assert get_new_command(cmd) == 'unzip archive.zip -d archive'

def test_get_new_command_with_non_zip():
    cmd = Cmd('unzip archive')
    assert get_new_command(cmd) == 'unzip archive -d archive'

def test_get_new_command_with_flags():
    cmd = Cmd('unzip -q archive')
    assert get_new_command(cmd) == 'unzip -q archive -d archive'
