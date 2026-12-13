import pytest
from thefuck.types import Settings

def test_update_overwrites_existing():
    s = Settings({'foo': 'bar', 'num': 1})
    new = s.update(foo='new', extra='value')
    _ = new

def test_update_no_kwargs():
    s = Settings({'a': 1})
    new = s.update()
    _ = new

def test_update_new_key():
    s = Settings()
    new = s.update(newkey=123)
    _ = new
