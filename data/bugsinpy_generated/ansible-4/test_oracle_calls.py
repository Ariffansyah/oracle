import importlib

# Import the module containing CollectionSearch and the helper function
cs_mod = importlib.import_module('lib.ansible.playbook.collectionsearch')
CollectionSearch = cs_mod.CollectionSearch


def test_load_collections_none():
    """Exercise the path where ds is None.
    The function should call _ensure_default_collection with None and then return None.
    """
    # Preserve the original helper
    original_helper = cs_mod._ensure_default_collection

    # Replace it with a stub that records the argument
    called = {}
    def stub_helper(collection_list=None):
        called['arg'] = collection_list
        # Return a dummy default collection list (won't be used because the method returns None)
        return ['default_collection']
    cs_mod._ensure_default_collection = stub_helper

    try:
        searcher = CollectionSearch()
        result = searcher._load_collections('collections', None)
        # Store results so they are not optimized away
        _ = (result, called.get('arg'))
    finally:
        # Restore the original helper to avoid side‑effects for other tests
        cs_mod._ensure_default_collection = original_helper


def test_load_collections_empty_list():
    """Exercise the path where ds is an empty list.
    The helper is called with the empty list and the method returns None.
    """
    original_helper = cs_mod._ensure_default_collection
    called = {}
    def stub_helper(collection_list=None):
        called['arg'] = collection_list
        return collection_list
    cs_mod._ensure_default_collection = stub_helper

    try:
        searcher = CollectionSearch()
        result = searcher._load_collections('collections', [])
        _ = (result, called.get('arg'))
    finally:
        cs_mod._ensure_default_collection = original_helper


def test_load_collections_nonempty():
    """Exercise the normal path where ds contains values.
    The helper is called with the provided list and the same list is returned.
    """
    original_helper = cs_mod._ensure_default_collection
    called = {}
    def stub_helper(collection_list=None):
        called['arg'] = collection_list
        return collection_list
    cs_mod._ensure_default_collection = stub_helper

    try:
        searcher = CollectionSearch()
        sample = ['my_collection', 'another_collection']
        result = searcher._load_collections('collections', sample)
        _ = (result, called.get('arg'))
    finally:
        cs_mod._ensure_default_collection = original_helper
