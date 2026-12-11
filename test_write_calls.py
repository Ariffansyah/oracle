"""An API failure on one bug is recorded as a miss and does not stop the batch.

    python test_write_calls.py
"""
import json
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import corpus.label
from bench import write_calls


def boom(*a, **k):
    raise RuntimeError("groq 400: Failed to generate JSON")


corpus.label.ask = boom
write_calls.git = lambda *a, **k: ""
row = next(map(json.loads, open(write_calls.MANIFEST)))
with tempfile.TemporaryDirectory() as d:
    m = write_calls.write(row, corpus.label.PROVIDERS["groq"], "m", pathlib.Path(d))
    assert m["n_tests"] == 0 and "Failed to generate JSON" in m["error"]
    d = pathlib.Path(d) / row["id"]
    assert "error" in json.loads((d / "meta.json").read_text())
    assert not (d / "test_oracle_calls.py").exists()
print("ok")
