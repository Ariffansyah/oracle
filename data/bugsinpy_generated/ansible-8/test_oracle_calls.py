import pytest
from lib.ansible.plugins.shell.powershell import ShellModule

class DummyShellModule(ShellModule):
    def __init__(self):
        # Bypass parent initialization; only _unquote is needed for join_path
        pass
    def _unquote(self, s):
        return s

def test_join_path_forward_slash():
    sm = DummyShellModule()
    sm.join_path('C:/path', 'to/file')

def test_join_path_double_backslash():
    sm = DummyShellModule()
    sm.join_path('C:\\folder', 'sub')

def test_join_path_leading_backslash():
    sm = DummyShellModule()
    sm.join_path('\\folder', 'sub')

def test_join_path_tilde():
    sm = DummyShellModule()
    sm.join_path('~', 'folder')

def test_join_path_mixed():
    sm = DummyShellModule()
    sm.join_path('C:/folder\\sub', 'file.txt')
