import logging
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders as Encoders
from email.utils import formatdate, COMMASPACE
import types

import pytest

# Import the MailSender class from the project
from scrapy.mail import MailSender
from twisted.internet import defer

# Helper to create a MailSender with minimal configuration
def make_mail_sender(debug=False):
    # The real MailSender likely accepts at least a "mailfrom" argument.
    # We provide a dummy email address and set debug flag.
    sender = MailSender(mailfrom='test@example.com')
    sender.debug = debug
    # Replace the internal _sendmail method with a stub that returns a Deferred.
    def _stub_sendmail(rcpts, message):
        d = defer.Deferred()
        # Immediately fire the callback with a dummy result.
        d.callback('sent')
        return d
    sender._sendmail = _stub_sendmail
    return sender

def test_send_debug_branch_with_list_to():
    """Exercise the debug path with a list for ``to`` and no ``cc``.
    The removal of ``arg_to_iter`` means ``to`` is used directly; a list works
    for slicing and ``COMMASPACE.join``.
    """
    sender = make_mail_sender(debug=True)
    # ``to`` as a list of strings
    to = ['alice@example.com', 'bob@example.com']
    subject = 'Test Subject'
    body = 'Hello World'
    # Call send – should hit the debug branch and return None.
    result = sender.send(to=to, subject=subject, body=body)
    assert result is None
    # Verify that the message headers were built correctly (no exception means
    # the code path executed). The internal logger may have emitted a debug
    # message, but we do not assert on it.

def test_send_with_tuple_to_and_cc():
    """Pass ``to`` as a tuple and a non‑empty ``cc`` list.
    This checks that the slice ``to[:]`` works on a tuple and that ``Cc`` header
    is added.
    """
    sender = make_mail_sender(debug=False)
    to = ('carol@example.com',)
    cc = ['dave@example.com']
    subject = 'Tuple To Test'
    body = 'Body content'
    dfd = sender.send(to=to, subject=subject, body=body, cc=cc)
    # The stubbed _sendmail returns a Deferred that is already fired.
    assert isinstance(dfd, defer.Deferred)
    # Ensure the Deferred fires without error.
    result = dfd.result
    assert result == 'sent'

def test_send_with_attachments_and_charset():
    """Send a message with an attachment and a specific charset.
    This exercises the branch where ``attachs`` is truthy and ``charset`` is
    provided.
    """
    sender = make_mail_sender(debug=False)
    to = ['eve@example.com']
    subject = 'Attachment Test'
    body = 'This is the email body.'
    # Create a simple in‑memory file‑like object for the attachment.
    attachment_content = b'attachment data'
    attachment_file = types.SimpleNamespace(read=lambda: attachment_content)
    attachs = [('test.txt', 'text/plain', attachment_file)]
    charset = 'utf-8'
    dfd = sender.send(to=to, subject=subject, body=body, attachs=attachs, charset=charset)
    assert isinstance(dfd, defer.Deferred)
    assert dfd.result == 'sent'

def test_send_with_callback():
    """Provide a callback and verify it receives the expected arguments.
    The callback is called before any network interaction.
    """
    sender = make_mail_sender(debug=False)
    to = ['frank@example.com']
    cc = ['grace@example.com']
    subject = 'Callback Test'
    body = 'Callback body'
    captured = {}
    def my_callback(**kwargs):
        captured.update(kwargs)
    dfd = sender.send(to=to, subject=subject, body=body, cc=cc, _callback=my_callback)
    # Callback should have been invoked synchronously.
    assert captured.get('to') == to
    assert captured.get('subject') == subject
    assert captured.get('body') == body
    assert captured.get('cc') == cc
    assert captured.get('attach') == ()
    # The message object should be present.
    assert 'msg' in captured
    # Ensure the Deferred still resolves.
    assert isinstance(dfd, defer.Deferred)
    assert dfd.result == 'sent'
