import pytest
from luigi.parameter import TupleParameter

def test_tupleparameter_json_success():
    tp = TupleParameter()
    result = tp.parse('[[1,2],[3,4]]')
    assert result == ((1, 2), (3, 4))

def test_tupleparameter_literal_eval():
    tp = TupleParameter()
    result = tp.parse('((1,2),(3,4))')
    assert result == ((1, 2), (3, 4))

def test_tupleparameter_typeerror_propagates():
    tp = TupleParameter()
    with pytest.raises(TypeError):
        tp.parse(None)
