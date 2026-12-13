import os
from lib.ansible.plugins.lookup.env import LookupModule

def test_lookup_env_existing_var():
    """Variable is present in the environment – the lookup should return its value."""
    original = os.environ.get('TEST_VAR')
    os.environ['TEST_VAR'] = 'value123'
    try:
        lm = LookupModule()
        result = lm.run(['TEST_VAR'], variables={})
        assert result == ['value123']
    finally:
        if original is None:
            del os.environ['TEST_VAR']
        else:
            os.environ['TEST_VAR'] = original

def test_lookup_env_missing_var():
    """Variable is absent – the lookup should fall back to the default empty string."""
    var_name = 'MISSING_VAR_ABC'
    was_set = var_name in os.environ
    saved = os.environ.get(var_name)
    if was_set:
        del os.environ[var_name]
    try:
        lm = LookupModule()
        result = lm.run([var_name], variables={})
        assert result == ['']
    finally:
        if was_set:
            os.environ[var_name] = saved

def test_lookup_env_term_with_extra_words():
    """The term may contain extra whitespace or words – only the first token is used."""
    os.environ['MULTI'] = 'first'
    try:
        lm = LookupModule()
        result = lm.run(['MULTI extra words'], variables={})
        assert result == ['first']
    finally:
        del os.environ['MULTI']
