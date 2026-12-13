import os
import importlib
import sys
import tempfile
from pathlib import Path

# Import the module under test lazily after environment manipulation

def _reload_utils():
    """Reload the thefuck.utils module to reset memoization cache."""
    if 'thefuck.utils' in sys.modules:
        del sys.modules['thefuck.utils']
    import thefuck.utils as utils
    importlib.import_module('thefuck.utils')
    return utils

def _patch_shell(get_aliases_return, get_alias_return):
    """Patch thefuck.shells.shell functions used by get_all_executables.
    Returns a tuple with the original functions so they can be restored.
    """
    import thefuck.shells.shell as shell
    original_get_aliases = getattr(shell, 'get_aliases', None)
    original_get_alias = getattr(shell, 'get_alias', None)
    shell.get_aliases = lambda: get_aliases_return
    shell.get_alias = lambda: get_alias_return
    return original_get_aliases, original_get_alias

def _restore_shell(original_get_aliases, original_get_alias):
    import thefuck.shells.shell as shell
    if original_get_aliases is None:
        delattr(shell, 'get_aliases')
    else:
        shell.get_aliases = original_get_aliases
    if original_get_alias is None:
        delattr(shell, 'get_alias')
    else:
        shell.get_alias = original_get_alias

def test_get_all_executables_path_split_on_colon():
    # Save original environment and shell state
    original_path = os.environ.get('PATH')
    original_get_aliases, original_get_alias = _patch_shell(['alias1', 'thefuck'], 'thefuck')
    try:
        with tempfile.TemporaryDirectory() as dir1, tempfile.TemporaryDirectory() as dir2:
            # Create a regular executable file in dir1
            (Path(dir1) / 'cmd1').write_text('dummy')
            # Create a file named like a built‑in entry point in dir2 – it should be filtered out
            (Path(dir2) / 'thefuck').write_text('dummy')
            # Set PATH using colon separator (the new behaviour)
            os.environ['PATH'] = f"{dir1}:{dir2}"
            # Reload utils to pick up the modified PATH and patched shell
            utils = _reload_utils()
            # Call the function – the test harness records the return value and any exception
            _ = utils.get_all_executables()
    finally:
        # Restore environment and shell functions
        if original_path is None:
            os.environ.pop('PATH', None)
        else:
            os.environ['PATH'] = original_path
        _restore_shell(original_get_aliases, original_get_alias)

def test_get_all_executables_path_split_on_colon_with_semicolon_separator():
    # Save original environment and shell state
    original_path = os.environ.get('PATH')
    original_get_aliases, original_get_alias = _patch_shell(['alias2'], 'thefuck')
    try:
        with tempfile.TemporaryDirectory() as dir1, tempfile.TemporaryDirectory() as dir2:
            # Create executable files in both directories – they should NOT be discovered because PATH uses ';'
            (Path(dir1) / 'cmd2').write_text('dummy')
            (Path(dir2) / 'cmd3').write_text('dummy')
            # Set PATH using semicolon separator; the new code splits on ':' so the whole string is treated as one path
            os.environ['PATH'] = f"{dir1};{dir2}"
            # Reload utils to apply the new PATH and patched shell
            utils = _reload_utils()
            # Call the function – the test harness records the return value and any exception
            _ = utils.get_all_executables()
    finally:
        # Restore environment and shell functions
        if original_path is None:
            os.environ.pop('PATH', None)
        else:
            os.environ['PATH'] = original_path
        _restore_shell(original_get_aliases, original_get_alias)
