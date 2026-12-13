import io
import unittest.mock as mock

from thefuck.shells.fish import Fish


def test_fish_info_calls_popen_and_parses():
    """Execute Fish.info ensuring the changed Popen call and version parsing are exercised.

    The test patches ``Popen`` to avoid invoking the real ``fish`` binary.
    It provides a stdout that contains a version string where the old and new
    parsing logic would produce different results (e.g. ``b'fish, version 3.1.2\n'``).
    The call itself is recorded by the test harness; no assertions are made.
    """
    # Prepare a fake stdout that mimics the output of the subprocess.
    fake_stdout = io.BytesIO(b"fish, version 3.1.2\n")
    mock_proc = mock.Mock()
    mock_proc.stdout = fake_stdout

    # Patch the Popen used inside the module.
    with mock.patch("thefuck.shells.fish.Popen", return_value=mock_proc):
        fish = Fish()
        # The return value is recorded; we do not assert on it.
        _ = fish.info()
