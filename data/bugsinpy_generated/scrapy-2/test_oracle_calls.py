import pytest
from scrapy.utils.datatypes import MultiValueDict, CaselessDict, LocalCache

def test_multivalue_dict_setitem():
    d = MultiValueDict()
    d['key'] = 123
    assert isinstance(d['key'], list)
    assert d['key'] == [123]

def test_caseless_dict_setitem():
    d = CaselessDict()
    d['HeLLo'] = 'World'
    # normkey typically lower‑cases the key
    assert 'hello' in d
    assert 'HeLLo' not in d
    # value may be normalized; we assume it stays the same here
    assert d['hello'] == 'World'

def test_local_cache_setitem():
    cache = LocalCache(limit=2)
    cache['a'] = 1
    cache['b'] = 2
    # cache is now at its limit; adding another should evict the oldest entry
    cache['c'] = 3
    assert len(cache) == 2
    assert 'a' not in cache
    assert 'b' in cache and 'c' in cache
