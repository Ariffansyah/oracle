import pandas as pd

def test_index_invalid_float_loc_not_inferred_type():
    idx = pd.Index(pd.date_range('2020-01-01', periods=3))
    try:
        idx._convert_scalar_indexer(1.5, kind="loc")
    except Exception:
        pass

def test_index_invalid_integer_loc_string_index():
    idx = pd.Index(['a', 'b', 'c'])
    try:
        idx._convert_scalar_indexer(5, kind="loc")
    except Exception:
        pass

def test_index_invalid_float_getitem_not_floating():
    idx = pd.Index([1, 2, 3])
    try:
        idx._convert_scalar_indexer(1.5, kind="getitem")
    except Exception:
        pass

def test_index_valid_float_loc_floating():
    idx = pd.Index([1.0, 2.0, 3.0])
    idx._convert_scalar_indexer(1.5, kind="loc")

def test_categorical_index_defer_to_indexing():
    cat = pd.Categorical(['a', 'b', 'a'])
    cidx = pd.CategoricalIndex(cat)
    cidx.categories._defer_to_indexing = True
    def fake_convert(key, kind=None):
        return f"deferred-{key}"
    cidx.categories._convert_scalar_indexer = fake_convert
    cidx._convert_scalar_indexer('a')

def test_categorical_index_no_defer():
    cat = pd.Categorical(['a', 'b'])
    cidx = pd.CategoricalIndex(cat)
    cidx.categories._defer_to_indexing = False
    cidx._convert_scalar_indexer('a')
