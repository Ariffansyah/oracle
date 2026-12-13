import pandas as pd

def test_str_isalnum():
    s = pd.Series(["abc123", "!!!", ""])
    result = s.str.isalnum()
    list(result)

def test_str_isalpha():
    s = pd.Series(["abc", "123", "abc123", ""])
    result = s.str.isalpha()
    list(result)

def test_str_isdigit():
    s = pd.Series(["123", "abc", "12a3", ""])
    result = s.str.isdigit()
    list(result)

def test_str_isspace():
    s = pd.Series(["   ", "\t\n", "a b", ""])
    result = s.str.isspace()
    list(result)

def test_str_islower():
    s = pd.Series(["abc", "ABC", "Abc", ""])
    result = s.str.islower()
    list(result)

def test_str_isupper():
    s = pd.Series(["ABC", "abc", "AbC", ""])
    result = s.str.isupper()
    list(result)

def test_str_istitle():
    s = pd.Series(["Hello World", "hello world", "Hello world", ""])
    result = s.str.istitle()
    list(result)

def test_str_isnumeric():
    s = pd.Series(["123", "Ⅷ", "abc", ""])
    result = s.str.isnumeric()
    list(result)

def test_str_isdecimal():
    s = pd.Series(["123", "½", "abc", ""])
    result = s.str.isdecimal()
    list(result)
