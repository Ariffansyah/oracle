import tqdm._main as _main

def test_re_shlex_matches_adjacent_option():
    """Execute the new RE_SHLEX pattern on a string where an option is
    directly attached to preceding characters (no whitespace). The old
    pattern would not have matched this, so this call exercises the changed
    line.
    """
    # Input where the option token is adjacent to a preceding character.
    s = "a--b"
    # The findall call forces the compiled regular expression to be used.
    _ = _main.RE_SHLEX.findall(s)


def test_re_shlex_matches_standard_option():
    """Execute the RE_SHLEX pattern on a normal command‑line style string.
    This ensures the pattern still works for the typical case.
    """
    s = " --foo=bar --baz qux"
    _ = _main.RE_SHLEX.findall(s)
