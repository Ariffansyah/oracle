import pytest
from lib.ansible.modules.system.pamd import PamdLine, PamdComment, PamdInclude, PamdRule, PamdService

def test_pamdline_init():
    line = "some line"
    pl = PamdLine(line)
    assert pl.line == line
    assert pl.prev is None
    assert pl.next is None

def test_pamdcomment_init():
    comment = "# a comment"
    pc = PamdComment(comment)
    # PamdComment should behave like PamdLine regarding prev/next
    assert pc.line == comment
    assert pc.prev is None
    assert pc.next is None

def test_pamdinclude_init():
    inc = "@include /etc/pam.d/other"
    pi = PamdInclude(inc)
    assert pi.line == inc
    assert pi.prev is None
    assert pi.next is None

def test_pamdrule_init():
    rule = PamdRule('auth', 'required', 'pam_unix.so', 'nullok')
    assert rule.rule_type == 'auth'
    assert rule.rule_control == 'required'
    assert rule.rule_path == 'pam_unix.so'
    assert rule.rule_args == 'nullok'

def test_pamdservice_init_parses_all_line_types():
    content = "# comment line\n@include /etc/pam.d/other\n\nauth required pam_unix.so nullok"
    service = PamdService(content)
    # Walk the linked list and collect class names
    types = []
    cur = service._head
    while cur is not None:
        types.append(type(cur).__name__)
        cur = cur.next
    assert types == ['PamdComment', 'PamdInclude', 'PamdLine', 'PamdRule']

def test_pamdservice_remove_middle_rule():
    # Build a service with three rules; remove the middle one
    content = (
        "auth required pam_unix.so\n"
        "auth required pam_deny.so\n"
        "auth required pam_permit.so"
    )
    service = PamdService(content)
    changed = service.remove('auth', 'required', 'pam_deny.so')
    assert changed == 1
    # Verify the remaining rule paths are the first and last ones
    remaining = []
    cur = service._head
    while cur is not None:
        if hasattr(cur, 'rule_path'):
            remaining.append(cur.rule_path)
        cur = cur.next
    assert remaining == ['pam_unix.so', 'pam_permit.so']

def test_pamdservice_remove_tail_raises_attribute_error():
    # Build a service with two rules; attempt to remove the tail (last) rule
    content = (
        "auth required pam_unix.so\n"
        "auth required pam_deny.so"
    )
    service = PamdService(content)
    with pytest.raises(AttributeError):
        service.remove('auth', 'required', 'pam_deny.so')
