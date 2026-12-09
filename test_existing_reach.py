"""Mapping a fix's changed lines to the names a test would call.

    python test_existing_reach.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from bench.existing_test_reach import changed_old_lines, enclosing_names

SRC = """\
import os
LIMIT = 3

class Bar:
    def __init__(self, n):
        self.n = n

    def total(self, xs):
        s = 0
        for i in range(len(xs) - 1):
            s += xs[i]
        return s

def helper(x):
    return x + 1
"""

DIFF = """\
diff --git a/m.py b/m.py
--- a/m.py
+++ b/m.py
@@ -2,1 +2,1 @@
-LIMIT = 3
+LIMIT = 4
@@ -10,1 +10,1 @@
-        for i in range(len(xs) - 1):
+        for i in range(len(xs)):
@@ -6,0 +7,1 @@
+        self.m = n
"""

lines = changed_old_lines(DIFF)
assert lines == {"m.py": {2, 10, 5}}, lines
# a removed line maps to its method; an added line to the method above it;
# a dunder to its class; a line outside every function to the module
assert enclosing_names(SRC, {10}) == {"total"}
assert enclosing_names(SRC, {6}) == {"Bar"}
assert enclosing_names(SRC, {2}) == {"<module>"}
assert enclosing_names(SRC, {15}) == {"helper"}

# a file the fix creates has no old lines to map
NEW = "--- /dev/null\n+++ b/n.py\n@@ -0,0 +1 @@\n+x = 1\n"
assert changed_old_lines(NEW) == {}

print("ok")
