"""Control commits for the false-alarm check, and the page to label them on.

A recorded difference counts as a catch when the commit broke something. These
are the commits that say how often ORACLE shows one anyway: refactorings that
two readers agree change no behaviour, and ordinary commits. They come from
just before each BugsInPy bug, so that bug's pinned environment still builds
them.

    python bench/control_commits.py

writes `candidates.jsonl` (both sets, in the fixed random order), `label.html`
and `sheet.csv` (the refactorings only) to `data/controls/`. Label before
anything is run.
"""

from __future__ import annotations

import collections
import csv
import json
import pathlib
import random
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bench.blind_rating import PAGE as RATING_PAGE  # noqa: E402
from bench.bugsinpy_gate import git  # noqa: E402
from bench.existing_test_reach import REPOS, is_test, scope  # noqa: E402

ROWS = ROOT / "data" / "bugsinpy_rows_v2.jsonl"
MANIFEST = ROOT / "data" / "bugsinpy_manifest.jsonl"
OUT = ROOT / "data" / "controls"
SEED = 20261211
WINDOW = 100            # commits before each bug
MAX_FILES, MAX_LINES = 5, 200
# More than the 8 per project that are run, since labels and builds lose some.
PER_PROJECT, PER_SET = 14, 150

# "extract" only with a destination: in youtube-dl and scrapy it is a feature.
REFACTOR = re.compile(
    r"\b(refactor\w*|renam(e[ds]?|ing)|clean(ed|s|ing)?[ -]?ups?|simplif\w+"
    r"|restructur\w+|reorgani[sz]\w+|de-?duplicat\w+|dead code|move[ds]?|moving"
    r"|extract(ed|s|ing)? .*\b(in)?to\b)", re.I)
OTHER = re.compile(
    r"\b(fix\w*|bugs?|issues?|regress\w*|errors?|crash\w*|fail\w*|add(s|ed|ing)?|new"
    r"|support\w*|features?|deprecat\w*|docs?|docstrings?|typos?|revert\w*|tests?"
    r"|bump|release|lint|flake8|pep ?8|pep ?257|format(ting)?|mypy|ci|travis"
    r"|allow\w*|improv\w*|clos(e|es|ed) #\d+)\b", re.I)


def is_refactoring(subject: str) -> bool:
    return bool(REFACTOR.search(subject)) and not OTHER.search(subject)


def source_files(numstat: str) -> tuple[list[str], int]:
    """The commit's non-test Python files and how many lines it changes in them."""
    files, lines = [], 0
    for row in numstat.splitlines():
        cols = row.split("\t")
        if len(cols) != 3 or cols[0] == "-" or not cols[2].endswith(".py"):
            continue
        if is_test(cols[2]) or cols[2].split("/")[0] in ("setup.py", "doc", "docs",
                                                         "examples"):
            continue
        files.append(cols[2])
        lines += int(cols[0]) + int(cols[1])
    return files, lines


def pool() -> list[dict]:
    """Every commit of the right size in a window, tied to the nearest bug."""
    fixes = collections.defaultdict(set)
    for r in map(json.loads, open(MANIFEST)):
        if r["fixed_commit"]:
            fixes[r["project"]].add(
                git(["rev-parse", r["fixed_commit"]], REPOS / r["project"]).strip())
    best: dict[tuple[str, str], dict] = {}
    for r in map(json.loads, open(ROWS)):
        project = r["id"].rsplit("-", 1)[0]
        log = git(["log", "--no-merges", "--no-renames", f"-{WINDOW}", "--numstat",
                   "--format=%x01%H%x02%P%x02%s%x02", r["buggy_commit"]],
                  REPOS / project)
        for back, rec in enumerate(log.split("\x01")[1:]):
            commit, parent, subject, stat = rec.split("\x02")
            files, lines = source_files(stat)
            if (not parent or commit in fixes[project]
                    or not 1 <= len(files) <= MAX_FILES or lines > MAX_LINES):
                continue
            seen = best.get((project, commit))
            if seen is None or back < seen["back"]:
                best[project, commit] = {
                    "id": f"{project}-{commit[:9]}", "project": project,
                    "commit": commit, "parent": parent, "subject": subject,
                    "files": files, "lines": lines, "env": r["id"], "back": back}
    return list(best.values())


def choose(commits: list[dict]) -> list[dict]:
    """The fixed random order, skipping commits that change no function."""
    commits = sorted(commits, key=lambda c: c["commit"])
    random.Random(SEED).shuffle(commits)
    per: collections.Counter = collections.Counter()
    out = []
    for c in commits:
        if len(out) == PER_SET:
            break
        if per[c["project"]] == PER_PROJECT:
            continue
        # the commit's own tests are left out: `scope` looks at the parent's
        tests, targets = scope({**c, "buggy_commit": c["parent"],
                                "fixed_commit": c["commit"],
                                "patch_files": c["files"], "test_file": ""})
        if targets:
            per[c["project"]] += 1
            out.append({**c, "targets": targets, "n_test_files": len(tests)})
    return out


def page(cases: list[dict]) -> str:
    shown = []
    for i, c in enumerate(cases, 1):
        repo = REPOS / c["project"]
        others = [f for f in git(["diff", "--name-only", c["parent"], c["commit"]],
                                 repo).splitlines() if f not in c["files"]]
        shown.append({"case": i, "id": c["id"], "subject": c["subject"],
                      "others": others[:12],
                      "diff": git(["diff", "-U8", c["parent"], c["commit"], "--",
                                   *c["files"]], repo)})
    style = RATING_PAGE[RATING_PAGE.index("<style>"):RATING_PAGE.index("</style>")]
    return (HTML.replace("__STYLE__", style + "</style>")
            .replace("__SEED__", str(SEED)).replace("__N__", str(len(cases)))
            .replace("__DATA__", json.dumps(shown).replace("</", "<\\/")))


HTML = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Label the refactorings</title>
__STYLE__</head><body>
<header>
<label>Reader <input type="text" id="who" placeholder="your initials"></label>
<span id="count" class="mute" role="status"></span>
<label><input type="checkbox" id="todo"> only unlabelled</label>
<button id="dl">Download CSV</button>
</header>
<main>
<details open><summary><b>How to label</b> (__N__ commits)</summary>
<p>Does the commit keep the code's behaviour? Read the diff, on your own, and do not
discuss it with the other reader until both are done. The subject line is the author's
claim, not evidence.</p>
<dl><dt>Y, preserving</dt><dd>Every call from outside the changed code still gives the same
result, the same exception and message, and the same effects. Renamed or moved internals
and speed do not count as behaviour.</dd>
<dt>N, not preserving</dt><dd>Some call gives something different, even if it is better: a new
default, a removed or renamed public name, another error message, a case that used to fail.</dd>
<dt>unsure</dt><dd>The diff does not settle it. Use it freely; an unsure commit is left out.</dd></dl>
<p class="mute">Go in order. Keys on a focused row: <b>y</b>, <b>n</b>, <b>u</b>. Answers are
saved in this browser.</p></details>
<div id="cases"></div>
</main>
<script>
const CASES=__DATA__, KEY="control_labels___SEED__";
let S={};try{S=JSON.parse(localStorage.getItem(KEY)||"{}")}catch(e){}
const $=id=>document.getElementById(id), who=$("who");
try{who.value=localStorage.getItem(KEY+"_who")||""}catch(e){}
who.oninput=()=>{try{localStorage.setItem(KEY+"_who",who.value)}catch(e){}};
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;
  if(text!==undefined)n.textContent=text;return n};
const cards=CASES.map(c=>{
  const d=el("section","case");
  d.append(el("h2","",`${c.case}. ${c.subject}`),el("div","mute",c.id),el("pre","",c.diff));
  if(c.others.length)d.append(el("div","mute","Also changed, not shown: "+c.others.join(", ")));
  const q=el("div","q"),seg=el("div","seg");q.tabIndex=0;
  q.append(el("span","name","preserving"),seg);
  [["y","Y"],["n","N"],["u","unsure"]].forEach(([v,l])=>{const b=el("button","",l);
    b.dataset.v=v;b.setAttribute("aria-label",`commit ${c.case}: ${l}`);
    b.onclick=()=>set(c.case,v);seg.append(b)});
  q.onkeydown=e=>{const k=e.key.toLowerCase();
    if("ynu".includes(k)&&k.length===1&&!e.ctrlKey&&!e.metaKey){set(c.case,k);e.preventDefault()}};
  d.append(q);$("cases").append(d);return d});
function paint(){
  CASES.forEach((c,i)=>{const v=S[c.case];
    cards[i].classList.toggle("done",!!v);
    cards[i].style.display=$("todo").checked&&v?"none":"";
    cards[i].querySelectorAll("button").forEach(b=>{const on=b.dataset.v===v;
      b.classList.toggle("on-"+(b.dataset.v==="u"?"b":b.dataset.v),on);
      b.setAttribute("aria-pressed",on)})});
  const n=v=>CASES.filter(c=>S[c.case]===v).length;
  $("count").textContent=`${n("y")} Y, ${n("n")} N, ${n("u")} unsure, of ${CASES.length}`}
function set(n,v){S[n]=v;try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}
  paint();const next=cards.slice(n).find(d=>d.style.display!=="none");
  if(next){next.scrollIntoView();next.querySelector(".q").focus({preventScroll:true})}}
$("todo").onchange=paint;
$("dl").onclick=()=>{const a=el("a");
  a.href=URL.createObjectURL(new Blob(["case,id,preserving\\n"+CASES.map(c=>
    `${c.case},${c.id},${S[c.case]||""}`).join("\\n")+"\\n"],{type:"text/csv"}));
  a.download=`labels_${(who.value||"reader").replace(/[^A-Za-z0-9_-]/g,"")}.csv`;a.click()};
paint();
</script></body></html>
"""


def main() -> int:
    commits = pool()
    sets = {"refactor": choose([c for c in commits if is_refactoring(c["subject"])]),
            "ordinary": choose(commits)}
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "candidates.jsonl", "w") as fh:
        for name, chosen in sets.items():
            for i, c in enumerate(chosen, 1):
                fh.write(json.dumps({"set": name, "case": i, **c}) + "\n")
    (OUT / "label.html").write_text(page(sets["refactor"]))
    with open(OUT / "sheet.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["case", "id", "preserving"])
        w.writerows([i, c["id"], ""] for i, c in enumerate(sets["refactor"], 1))
    print(f"{len(commits)} commits in the windows, "
          f"{sum(is_refactoring(c['subject']) for c in commits)} with a refactoring subject")
    for name, chosen in sets.items():
        print(f"{name}: {len(chosen)} candidates, "
              f"{sum(c['n_test_files'] > 0 for c in chosen)} with an existing test, "
              f"{dict(collections.Counter(c['project'] for c in chosen))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
