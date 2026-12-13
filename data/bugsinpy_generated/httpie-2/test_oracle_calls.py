import builtins
import types
import errno
import pytest

# Import the modules under test
import httpie.client as client
import httpie.core as core

# Helper dummy objects
class DummyResponse:
    def __init__(self):
        self.history = []
        self.status_code = 200
        self.raw = types.SimpleNamespace(status='200 OK', reason='OK')
        self.request = None

class DummySession:
    def __init__(self):
        self.requested_kwargs = None
        self.max_redirects = None  # attribute that used to be set
    def request(self, **kwargs):
        self.requested_kwargs = kwargs
        return DummyResponse()

class DummyArgs:
    def __init__(self, **kwargs):
        # Provide defaults for attributes accessed in the code
        defaults = {
            'session': False,
            'session_read_only': False,
            'debug': False,
            'max_redirects': 5,
            'download': False,
            'follow': False,
            'show_redirects': False,
            'check_status': False,
            'stream': False,
            'prettify': [],
            'headers': {},
            'output_file': None,
            'download_resume': False,
        }
        defaults.update(kwargs)
        self.__dict__.update(defaults)

class DummyStream:
    def __init__(self):
        self.written = []
    def write(self, data):
        self.written.append(data)
    def flush(self):
        pass
    def __str__(self):
        return ''.join(self.written)

class DummyConfig:
    def __init__(self):
        self.default_options = []
        self.directory = '/tmp'

class DummyEnv:
    def __init__(self):
        self.stdout = DummyStream()
        self.stderr = DummyStream()
        self.stdin_encoding = 'utf-8'
        self.config = DummyConfig()
        self.stdout_isatty = False
        self.is_windows = False

# ---------------------------------------------------------------------------
# Test for httpie.client.get_response – the line that set max_redirects was
# removed. We verify that the function still works and that the dummy session
# does not receive a ``max_redirects`` attribute assignment.
# ---------------------------------------------------------------------------
def test_get_response_without_max_redirects(monkeypatch):
    dummy_session = DummySession()
    # Monkey‑patch the helpers used inside get_response
    monkeypatch.setattr(client, 'get_requests_session', lambda: dummy_session)
    monkeypatch.setattr(client, 'get_requests_kwargs', lambda args: {
        'method': 'GET',
        'url': 'http://example.com',
    })
    # Ensure the sessions module is not touched (we go through the first branch)
    monkeypatch.setattr(client, 'sessions', types.SimpleNamespace())

    args = DummyArgs()
    response = client.get_response(args, config_dir='dummy_dir')

    # The function should return the dummy response object
    assert isinstance(response, DummyResponse)
    # The dummy session's request method must have been called with the kwargs
    assert dummy_session.requested_kwargs == {'method': 'GET', 'url': 'http://example.com'}
    # The removed line would have set ``max_redirects`` on the session; ensure it
    # was never set (the attribute stays at its default ``None``).
    assert dummy_session.max_redirects is None

# ---------------------------------------------------------------------------
# Test for httpie.core.main – the generic ``except Exception`` block was
# extended with a comment. We trigger that block by making ``parser.parse_args``
# raise a generic Exception and verify that the error handling path is taken.
# ---------------------------------------------------------------------------
def test_main_generic_exception_handling(monkeypatch):
    # Force parser.parse_args to raise a generic Exception
    dummy_parser = types.SimpleNamespace()
    dummy_parser.parse_args = lambda *a, **kw: (_ for _ in ()).throw(Exception('test error'))
    monkeypatch.setattr(core, 'parser', dummy_parser)

    # Stub out get_response – it should never be called because the exception
    # occurs earlier, but we provide a harmless implementation just in case.
    monkeypatch.setattr(core, 'get_response', lambda *a, **kw: DummyResponse())

    env = DummyEnv()
    # Call main with a minimal argument list that does not enable debug or
    # traceback, so the generic exception path is exercised.
    exit_status = core.main(['http://example.com'], env=env)

    # The exit status should be the generic error code.
    assert exit_status == core.ExitStatus.ERROR
    # The error message written to stderr should contain the exception type and message.
    stderr_output = str(env.stderr)
    assert 'Exception: test error' in stderr_output
