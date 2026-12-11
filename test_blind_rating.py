"""The blind packet: disjoint bugs, no arm in what raters see, and scoring.

    python test_blind_rating.py
"""
import csv
import json
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from bench.blind_rating import ARMS, emit, score  # noqa: E402

out = pathlib.Path(tempfile.mkdtemp())
emit(3, 1, out)
key = json.loads((out / "key.json").read_text())
assert len(key) == 3 * len(ARMS)
assert all(sum(v["arm"] == a for v in key.values()) == 3 for a in ARMS), key
ids = [v["id"] for v in key.values()]
assert len(set(ids)) == len(ids), "a bug appears under two arms"

# what a rater sees names no bug and no arm
for name in ("packet.md", "rate.html", "sheet.csv"):
    text = (out / name).read_text()
    assert not any(f"`{i}`" in text or f'"{i}"' in text for i in ids), name
    assert not any(f"arm\": \"{a}" in text for a in ARMS), name
html = (out / "rate.html").read_text()
assert html.count("</script>") == 1, "a diff closed the script tag"

# two raters who agree on everything but one case
for who, flip in (("A", None), ("B", 1)):
    with open(out / f"r{who}.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["case", "edit_ok", "direction", "invented"])
        for c in key:
            w.writerow([c, "n" if int(c) == flip else "y", "y", ""])
assert score([out / "rA.csv", out / "rB.csv"], out) == 0
print("ok")
