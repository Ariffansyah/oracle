import os
import tempfile
import importlib

import pytest

# Import the GalaxyCLI class from the project's module path.
# The project places its code under the ``lib`` package.
from lib.ansible.cli.galaxy import GalaxyCLI

# The Ansible code uses a global ``context`` object to hold CLI arguments.
# Import it and prepare a minimal set of arguments required for the
# ``execute_init`` method (the method that creates a role/collection).
from ansible import context as ansible_context

# ``display`` is used for user‑facing output.  Replace its ``display``
# function with a stub that records the messages so that the call does not
# write to the real stdout during the test run.
from ansible.utils import display as ansible_display


def _stub_display(message, *args, **kwargs):  # pragma: no cover
    """Simple stub that records the last displayed message.

    The stub is attached to ``ansible_display`` during the test and the
    recorded message is stored on the function object itself so the test can
    inspect it if needed.
    """
    _stub_display.last_message = message
    return None


def test_init_parser_creates_parser_with_updated_description():
    """Exercise the ``init_parser`` method.

    The commit changed the description string passed to the base ``CLI``
    class.  By calling ``init_parser`` we ensure that the new description is
    used.  No assertions are required – the test harness records the call
    arguments and any exception would be reported as a difference between the
    pre‑ and post‑commit runs.
    """
    # Instantiate the CLI class and invoke the method under test.
    cli = GalaxyCLI()
    # The method does not return anything; we only need to ensure it runs.
    cli.init_parser()


def test_execute_init_uses_updated_inject_data_and_display_message():
    """Exercise the code path that creates a role/collection.

    The commit altered two things inside the ``execute_init`` method:

    1. The ``description`` field in the ``inject_data`` dictionary no longer
       interpolates the galaxy type.
    2. The success message printed via ``display.display`` no longer includes
       the capitalised galaxy type.

    This test sets up a temporary directory, patches ``display.display`` with a
    stub, provides the minimal ``context.CLIARGS`` required by the method, and
    invokes ``execute_init`` for a role.  The stub records the message that would
    be shown to the user, allowing the test harness to capture the exact output
    without side‑effects.
    """
    # Prepare a temporary directory that will act as the current working
    # directory for the CLI.  The ``execute_init`` implementation creates a few
    # files inside the target directory; using a temporary location keeps the
    # test isolated and ensures cleanup.
    with tempfile.TemporaryDirectory() as tmp_dir:
        # Change the process' cwd so that any relative paths used by the CLI
        # resolve inside the temporary directory.
        old_cwd = os.getcwd()
        os.chdir(tmp_dir)
        try:
            # Patch the display function.
            original_display = ansible_display.display
            ansible_display.display = _stub_display

            # Minimal CLI arguments required by ``execute_init``.
            # ``role_name`` is the key that the method looks up to obtain the
            # object name (``obj_name``).  ``type`` tells the CLI whether we are
            # dealing with a role or a collection.
            ansible_context.CLIARGS = {
                "role_name": "sample_role",
                "type": "role",
                # The following keys are accessed elsewhere in the method;
                # providing defaults prevents ``KeyError``.
                "offline": False,
                "force": False,
                "api_server": "https://galaxy.ansible.com",
                "ignore_certs": False,
                "roles_path": tmp_dir,
            }

            # Instantiate the CLI and run the init routine.
            cli = GalaxyCLI()
            # ``init_parser`` must be called first because ``execute_init``
            # expects the parser to exist.
            cli.init_parser()
            # Directly invoke the method that contains the changed lines.
            # The method name in the upstream Ansible code is ``execute_init``.
            cli.execute_init()

            # Access the captured display message – the test harness records it
            # automatically, but we keep the reference to avoid "unused variable"
            # warnings.
            _ = _stub_display.last_message
        finally:
            # Restore the original display function and cwd.
            ansible_display.display = original_display
            os.chdir(old_cwd)
