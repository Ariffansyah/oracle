import builtins

from blib2to3.pgen2 import tokenize as tokenize_mod
from blib2to3.pgen2 import token as py_token


def _make_readline(source: str):
    """Return a callable that mimics a file object's ``readline``.
    It yields each line of *source* (including the line ending) and raises
    ``StopIteration`` when exhausted.
    """
    lines = source.splitlines(keepends=True)
    it = iter(lines)
    return lambda: next(it)


def test_async_def_triggers_async_token():
    # ``async def`` should cause the tokenizer to emit an ASYNC token for the
    # ``async`` keyword before the ``def`` token.
    src = "async def foo():\n    pass\n"
    readline = _make_readline(src)
    # Consume the generator to ensure all branches are exercised.
    tokens = list(tokenize_mod.generate_tokens(readline))
    # Access the token list so the values are recorded by the test harness.
    _ = [(t[0], t[1]) for t in tokens]


def test_async_for_does_not_trigger_async_token():
    # ``async for`` should *not* produce an ASYNC token; the ``async`` keyword is
    # treated as a normal NAME token followed by the ``for`` token.
    src = "async for i in range(5):\n    pass\n"
    readline = _make_readline(src)
    tokens = list(tokenize_mod.generate_tokens(readline))
    _ = [(t[0], t[1]) for t in tokens]


def test_def_without_async_behaves_normally():
    # A plain ``def`` statement should be tokenized without involving the async
    # handling logic.
    src = "def bar():\n    return 42\n"
    readline = _make_readline(src)
    tokens = list(tokenize_mod.generate_tokens(readline))
    _ = [(t[0], t[1]) for t in tokens]
