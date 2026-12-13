import pytest
from unittest.mock import Mock, call
from tornado.auth import OAuthMixin, GoogleOAuth2Mixin, FacebookGraphMixin, AuthError
from tornado.concurrent import TracebackFuture
import tornado.escape as escape

# Helper simple response object
class SimpleResponse:
    def __init__(self, body=b"", error=False):
        self.body = body
        self.error = error
    def __repr__(self):
        return f"SimpleResponse(error={self.error}, body={self.body!r})"

# ---------------------------------------------------------------------------
# OAuthMixin._on_access_token
# ---------------------------------------------------------------------------
class TestOAuthMixin(OAuthMixin):
    # Provide a dummy implementation for the abstract methods used in the mixin
    def _oauth_get_user_future(self, access_token):
        # Return a future that immediately finishes so the callback is invoked
        f = TracebackFuture()
        f.set_result({"user": "dummy", "token": access_token})
        return f

    def _on_oauth_get_user(self, access_token, outer_future, inner_future):
        # For testing we simply set the result of the outer future
        outer_future.set_result({"access_token": access_token, "user_info": inner_future.result()})

def test_oauthmixin_on_access_token_error():
    mixin = TestOAuthMixin()
    future = TracebackFuture()
    resp = SimpleResponse(error=True)
    mixin._on_access_token(future, resp)
    exc = future.exception()
    assert isinstance(exc, AuthError)
    assert "Could not fetch access token" in str(exc)

def test_oauthmixin_on_access_token_success():
    mixin = TestOAuthMixin()
    future = TracebackFuture()
    # body is a query string; the internal _oauth_parse_response will parse it
    resp = SimpleResponse(body=b"access_token=abc123&expires=3600", error=False)
    mixin._on_access_token(future, resp)
    # The outer future should be set by our overridden _on_oauth_get_user
    result = future.result()
    assert result["access_token"] == "abc123"
    assert result["user_info"]["user"] == "dummy"

# ---------------------------------------------------------------------------
# GoogleOAuth2Mixin._on_access_token
# ---------------------------------------------------------------------------
class TestGoogleOAuth2Mixin(GoogleOAuth2Mixin):
    pass  # No extra behavior needed for the test

def test_google_oauth2_on_access_token_error():
    mixin = TestGoogleOAuth2Mixin()
    future = TracebackFuture()
    resp = SimpleResponse(error=True)
    mixin._on_access_token(future, resp)
    exc = future.exception()
    assert isinstance(exc, AuthError)
    assert "Google auth error" in str(exc)

def test_google_oauth2_on_access_token_success():
    mixin = TestGoogleOAuth2Mixin()
    future = TracebackFuture()
    json_body = b'{"access_token": "gtoken", "expires_in": 3600}'
    resp = SimpleResponse(body=json_body, error=False)
    mixin._on_access_token(future, resp)
    result = future.result()
    assert isinstance(result, dict)
    assert result["access_token"] == "gtoken"
    assert result["expires_in"] == 3600

# ---------------------------------------------------------------------------
# FacebookGraphMixin._on_access_token
# ---------------------------------------------------------------------------
class TestFacebookGraphMixin(FacebookGraphMixin):
    def __init__(self):
        # The mixin expects a _FACEBOOK_BASE_URL attribute; set a dummy one
        self._FACEBOOK_BASE_URL = "https://graph.facebook.com"
        # We'll replace facebook_request with a mock in each test
        super().__init__()

    # Override _on_get_user_info to avoid network calls; just set result
    def _on_get_user_info(self, future, session, fields, response):
        future.set_result({"session": session, "fields": fields, "response": response})

def test_facebook_on_access_token_error():
    mixin = TestFacebookGraphMixin()
    future = TracebackFuture()
    resp = SimpleResponse(error=True)
    mixin._on_access_token(
        redirect_uri="http://example.com/redirect",
        client_id="cid",
        client_secret="csecret",
        future=future,
        fields=["id", "name"],
        response=resp,
    )
    exc = future.exception()
    assert isinstance(exc, AuthError)
    assert "Facebook auth error" in str(exc)

def test_facebook_on_access_token_success(monkeypatch):
    mixin = TestFacebookGraphMixin()
    future = TracebackFuture()
    # Prepare a response body that contains access_token and expires
    resp_body = b"access_token=fbtoken123&expires=7200"
    resp = SimpleResponse(body=resp_body, error=False)
    # Mock facebook_request to capture its arguments and return a dummy future
    mock_facebook_req = Mock(return_value=TracebackFuture())
    monkeypatch.setattr(mixin, "facebook_request", mock_facebook_req)
    fields = ["id", "email"]
    mixin._on_access_token(
        redirect_uri="http://example.com/redirect",
        client_id="cid",
        client_secret="csecret",
        future=future,
        fields=fields,
        response=resp,
    )
    # Verify facebook_request was called with expected parameters
    assert mock_facebook_req.called
    args, kwargs = mock_facebook_req.call_args
    # positional args: path, callback, access_token, post_args?, **args
    assert args[0] == "/me"
    # callback should be a functools.partial wrapping _on_get_user_info
    callback = args[1]
    # Ensure the callback is callable and its func is the mixin's method
    assert hasattr(callback, "func")
    assert callback.func == mixin._on_get_user_info
    # access_token extracted from response body
    assert kwargs["access_token"] == "fbtoken123"
    # fields argument should be a comma‑joined string of the list
    assert kwargs["fields"] == ",".join(fields)

# ---------------------------------------------------------------------------
# FacebookGraphMixin.facebook_request
# ---------------------------------------------------------------------------
class TestFacebookGraphMixinRequest(FacebookGraphMixin):
    def __init__(self):
        self._FACEBOOK_BASE_URL = "https://graph.facebook.com"
        super().__init__()

def test_facebook_request_delegates_to_oauth2_request(monkeypatch):
    mixin = TestFacebookGraphMixinRequest()
    # Mock oauth2_request to return a sentinel value
    sentinel = object()
    mock_oauth2 = Mock(return_value=sentinel)
    monkeypatch.setattr(mixin, "oauth2_request", mock_oauth2)
    # Call facebook_request with a variety of arguments
    callback = Mock()
    result = mixin.facebook_request(
        path="/test",
        callback=callback,
        access_token="tokenXYZ",
        post_args={"msg": "hi"},
        extra="value",
    )
    # The result should be whatever oauth2_request returned
    assert result is sentinel
    # Verify oauth2_request received the correct transformed arguments
    mock_oauth2.assert_called_once()
    called_args, called_kwargs = mock_oauth2.call_args
    # First positional arg is the full URL
    assert called_args[0] == mixin._FACEBOOK_BASE_URL + "/test"
    # Second positional arg is the original callback
    assert called_args[1] is callback
    # Third positional arg is the access_token
    assert called_args[2] == "tokenXYZ"
    # Fourth positional arg is post_args
    assert called_args[3] == {"msg": "hi"}
    # extra keyword argument should be passed through
    assert called_kwargs["extra"] == "value"
