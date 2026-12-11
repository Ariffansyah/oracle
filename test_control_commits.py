"""Which commits can be controls.

    python test_control_commits.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from bench.control_commits import is_refactoring, source_files  # noqa: E402

for s in ("Refactor s3 copy into sub-methods (#2508)", "MNT: simplify logic",
          "CLN: Move rolling helper functions to where they are used",
          "Extract the retry loop into a helper", "gen: Remove some dead code"):
    assert is_refactoring(s), s
for s in ("[acast] Extract more metadata", "Simplify and fix the parser",
          "Add rename support", "Move tests to pytest", "Faster groupby"):
    assert not is_refactoring(s), s

files, lines = source_files("3\t1\tpkg/a.py\n5\t5\ttests/test_a.py\n-\t-\tlogo.png\n"
                            "2\t0\tsetup.py\n1\t1\tREADME.md\n0\t4\tpkg/b.py\n")
assert (files, lines) == (["pkg/a.py", "pkg/b.py"], 8), (files, lines)
print("ok")
