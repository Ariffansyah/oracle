"""An arm-blind rating packet for two raters, and its scores.

The explanations come from one model, `sft-exec-v3`, given different evidence:

    exec       the measured before/after of the project's test
    score      the JIT gate's defect probability instead
    diff       the diff alone
    introduce  the measured run, with the fix replayed backwards so the commit
               causes the failure (neutral prompt, no commit message)

Each case is a different bug, the cases are shuffled, and nothing in the
packet says which arm wrote the sentence; the key is a separate file. No case
shows a commit message, since the introduce rows have none.

`grounded` is not asked. Only the exec arm sees the string it checks, so it is
fixed by construction, and a template that copies the measurement scores
458/458 on it. The questions are what a template cannot do: name the edit
that matters, get the direction right, and not invent a failure.

    python bench/blind_rating.py --emit
    python bench/blind_rating.py --score data/blind_rating/ratings_A.csv data/blind_rating/ratings_B.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import pathlib
import random
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bench.bugsinpy_compare import arm_path  # noqa: E402
from bench.bugsinpy_rater import kappa  # noqa: E402
from bench.eval_bugsinpy_arms import diff_of, reverse_diff, wrong_direction  # noqa: E402

ARMS = {"exec": "v3plain_fix_v2", "score": "score_fix_v2",
        "diff": "diff_fix_v2", "introduce": "v3neutral_intro"}
QUESTIONS = ("edit_ok", "direction", "invented")
OUT = ROOT / "data" / "blind_rating"
ROWS = ROOT / "data" / "bugsinpy_rows_v2.jsonl"
MAX_DIFF = 4000
# a score-arm sentence that repeats the predictor gives its arm away
REVEALS = re.compile(r"\brisk\b|defect (model|predict)|probabilit|just-in-time", re.I)

GUIDE = """\
| question | `y` when |
|---|---|
| **edit_ok** | The sentence names an edit that is in the diff **and** is the edit that makes the test result change. `n` if the edit is not in the diff, is described backwards, or is not the one that matters. |
| **direction** | The sentence gets the change the right way round. A test that goes from failing to passing means the commit fixes something; passing to failing means it breaks something. `n` if the sentence says the commit fixes a failure it causes (or the reverse), or states an edit backwards (added as removed, A to B as B to A). A vague sentence that commits to no direction is `y`. |
| **invented** | The sentence asserts a failure or outcome the run does not show: an exception nothing raised, a result the run contradicts. `n` otherwise. |"""


def pick(n: int, seed: int) -> list[dict]:
    """n different bugs per arm, none shared between arms."""
    src = {r["id"]: r for r in map(json.loads, open(ROWS))}
    arms = {a: {r["id"]: r for r in json.loads(
        arm_path(f, ROOT / "data", "bip_arm_").read_text())["rows"]}
        for a, f in ARMS.items()}
    ids = sorted(src)
    random.Random(seed).shuffle(ids)
    taken: dict[str, list[str]] = {a: [] for a in ARMS}
    for rid in ids:
        open_arms = [a for a in ARMS if len(taken[a]) < n
                     and (arms[a].get(rid) or {}).get("explanation")]
        if open_arms:
            taken[min(open_arms, key=lambda a: len(taken[a]))].append(rid)
    cases = []
    for arm, rids in taken.items():
        for rid in rids:
            base, r = src[rid], arms[arm][rid]
            diff = diff_of(base["messages"][1]["content"])
            before, after = base["before"], base["after"]
            if arm == "introduce":
                diff, before, after = reverse_diff(diff), after, before
            cases.append({"arm": arm, "id": rid, "diff": diff.strip(),
                          "test": (base.get("run_test") or [""])[0],
                          "before": before, "after": after,
                          "said": r["explanation"]})
    random.Random(seed + 1).shuffle(cases)
    for i, c in enumerate(cases, 1):
        c["case"] = i
    return cases


def packet(cases: list[dict], seed: int) -> str:
    lines = [
        "# Blind rating", "",
        f"{len(cases)} cases. Rate them on your own and do not discuss them "
        "with the other rater until both of you are done. Do not open "
        "`key.json`, earlier grades of these bugs, or any automatic score.", "",
        "Each case is a commit from a real Python project, what the project's "
        "test reported before and after the commit, and one sentence written "
        "about the commit. **The before/after is ground truth**: it came from "
        "running the test. Some commits fix a failure and some cause one; the "
        "before/after says which. You are checking the sentence, not the "
        "measurement.", "",
        GUIDE, "",
        "Read the diff for `edit_ok` and `direction`. A sentence can quote the "
        "real failure and still get the edit or its direction wrong.", "",
        "Leave a question blank if unsure: a blank is data, a guess is noise.",
        "", "Rate in `rate.html` (it saves as you go and downloads a CSV), or "
        "fill a copy of `sheet.csv`.", "",
        f"Packet seed {seed}.", "", "---", ""]
    for c in cases:
        diff = c["diff"]
        if len(diff) > MAX_DIFF:
            diff = diff[:MAX_DIFF] + "\n... (truncated)"
        lines += [f"## Case {c['case']}", "",
                  f"**Test:** `{c['test']}`", "",
                  "```diff", diff, "```", "",
                  f"**Before the commit:** `{c['before']}`", "",
                  f"**After the commit:** `{c['after']}`", "",
                  f"**The sentence:** {c['said']}", "", "---", ""]
    return "\n".join(lines)


def page(cases: list[dict], seed: int) -> str:
    shown = [{k: c[k] for k in ("case", "test", "diff", "before", "after", "said")}
             for c in cases]
    for c in shown:
        if len(c["diff"]) > MAX_DIFF:
            c["diff"] = c["diff"][:MAX_DIFF] + "\n... (truncated)"
    data = json.dumps(shown).replace("</", "<\\/")
    guide = "".join(
        f"<dt>{q}</dt><dd>{d.split('|')[2].strip()}</dd>"
        for q, d in zip(QUESTIONS, GUIDE.split("\n")[2:]))
    guide = guide.replace("**and**", "<b>and</b>").replace("`n`", "<code>n</code>") \
                 .replace("`y`", "<code>y</code>")
    return (PAGE.replace("__DATA__", data).replace("__SEED__", str(seed))
            .replace("__GUIDE__", guide).replace("__N__", str(len(cases))))


def emit(n: int, seed: int, out: pathlib.Path) -> None:
    cases = pick(n, seed)
    out.mkdir(parents=True, exist_ok=True)
    (out / "packet.md").write_text(packet(cases, seed))
    (out / "rate.html").write_text(page(cases, seed))
    (out / "key.json").write_text(json.dumps(
        {str(c["case"]): {"arm": c["arm"], "id": c["id"]} for c in cases}, indent=1))
    with open(out / "sheet.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["case", *QUESTIONS])
        w.writerows([c["case"], "", "", ""] for c in cases)
    per = {a: sum(c["arm"] == a for c in cases) for a in ARMS}
    print(f"{len(cases)} cases {per} -> {out}/packet.md, rate.html, sheet.csv")
    print(f"key (do not send to raters): {out}/key.json")
    shows = [c["case"] for c in cases if REVEALS.search(c["said"])]
    print(f"{len(shows)} sentence(s) mention a risk score and so show their arm: "
          f"cases {shows}")


def answers(path: pathlib.Path) -> dict[int, dict[str, bool | None]]:
    out = {}
    with open(path) as fh:
        for row in csv.DictReader(fh):
            out[int(row["case"])] = {
                q: {"y": True, "n": False}.get((row.get(q) or "").strip().lower())
                for q in QUESTIONS}
    return out


def score(paths: list[pathlib.Path], out: pathlib.Path) -> int:
    key = {int(k): v for k, v in json.loads((out / "key.json").read_text()).items()}
    raters = [answers(p) for p in paths]
    print(f"{len(key)} cases, {len(raters)} rater(s)\n")
    print(f"{'':<12}" + "".join(f"{q:>22}" for q in QUESTIONS))
    for arm in ARMS:
        cells = []
        for q in QUESTIONS:
            parts = []
            for r in raters:
                v = [r[c][q] for c in key if key[c]["arm"] == arm
                     and c in r and r[c][q] is not None]
                parts.append(f"{sum(v)}/{len(v)}")
            cells.append("  ".join(parts))
        print(f"{arm:<12}" + "".join(f"{c:>22}" for c in cells))
    if len(raters) == 2:
        print("\nagreement between the raters (cases both answered):")
        for q in QUESTIONS:
            both = [c for c in key if all(c in r and r[c][q] is not None
                                          for r in raters)]
            a = [raters[0][c][q] for c in both]
            b = [raters[1][c][q] for c in both]
            same = sum(x == y for x, y in zip(a, b))
            print(f"  {q:<10} {same}/{len(both)} agree, Cohen's kappa "
                  f"{kappa(a, b):+.2f}")
    # the regex behind "82% of breakages called a fix", checked against people
    arms = {a: {r["id"]: r for r in json.loads(
        arm_path(f, ROOT / "data", "bip_arm_").read_text())["rows"]}
        for a, f in ARMS.items()}
    intro = [c for c in key if key[c]["arm"] == "introduce"]
    for i, r in enumerate(raters):
        pairs = [(r[c]["direction"],
                  not wrong_direction(arms["introduce"][key[c]["id"]]["explanation"],
                                      "introduce"))
                 for c in intro if c in r and r[c]["direction"] is not None]
        if pairs:
            same = sum(h == m for h, m in pairs)
            print(f"\nrater {i + 1} vs the direction regex on introduce rows: "
                  f"{same}/{len(pairs)} agree")
    return 0


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blind rating</title>
<style>
:root{--bg:#fafaf8;--fg:#1d1d1b;--mute:#6b6b66;--card:#fff;--line:#deded8;
--code:#f2f2ee;--y:#1f7a3f;--n:#b3261e;--accent:#2b59c3}
@media (prefers-color-scheme:dark){:root{--bg:#161615;--fg:#ececea;--mute:#9a9a94;
--card:#1f1f1d;--line:#34342f;--code:#262623;--y:#5cc489;--n:#f2867d;--accent:#8fb0ff}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif}
header{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--line);
padding:10px 16px;display:flex;flex-wrap:wrap;gap:10px;align-items:center}
header input[type=text]{font:inherit;padding:4px 8px;border:1px solid var(--line);
background:var(--card);color:var(--fg);border-radius:6px;width:9em}
header button,header label{font:inherit}
button{cursor:pointer}
.bar{flex:1 1 120px;height:6px;background:var(--line);border-radius:3px;min-width:80px}
.fill{height:100%;background:var(--accent);border-radius:3px;width:0}
main{max-width:980px;margin:0 auto;padding:16px}
details{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 14px;margin-bottom:16px}
dt{font-weight:600;margin-top:8px}dd{margin:0 0 4px 0;color:var(--fg)}
.case{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px;margin-bottom:18px}
.case.done{border-left:4px solid var(--y)}
.case h2{margin:0 0 6px;font-size:17px}
pre{background:var(--code);padding:10px;border-radius:6px;overflow-x:auto;font-size:12.5px;line-height:1.4;margin:8px 0}
code{background:var(--code);padding:1px 4px;border-radius:4px;font-size:13px;word-break:break-word}
.runs{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.box{background:var(--code);border-radius:6px;padding:8px;font-size:13px;word-break:break-word}
.said{margin:10px 0;padding:10px;border-left:3px solid var(--accent);background:var(--code);border-radius:0 6px 6px 0}
.q{display:flex;align-items:center;gap:10px;padding:4px 6px;border-radius:6px}
.q:focus{outline:2px solid var(--accent)}
.q .name{width:6.5em;font-weight:600}
.seg button{min-width:44px;min-height:36px;border:1px solid var(--line);background:var(--card);color:var(--fg);margin-right:4px;border-radius:6px}
.seg button.on-y{background:var(--y);color:#fff;border-color:var(--y)}
.seg button.on-n{background:var(--n);color:#fff;border-color:var(--n)}
.seg button.on-b{outline:2px dashed var(--mute)}
.mute{color:var(--mute)}
@media (max-width:600px){.runs{grid-template-columns:1fr}}
</style></head><body>
<header>
<label>Rater <input type="text" id="who" placeholder="your initials"></label>
<span id="count" class="mute"></span><div class="bar"><div class="fill" id="fill"></div></div>
<label><input type="checkbox" id="todo"> only unrated</label>
<button id="dl">Download CSV</button>
</header>
<main>
<details open><summary><b>How to rate</b> (__N__ cases)</summary>
<p>Each case is a commit from a real Python project, what the project's test reported
before and after the commit, and one sentence written about it. <b>The before/after is
ground truth.</b> Some commits fix a failure and some cause one; the before/after says
which. Rate on your own; do not open <code>key.json</code> or any earlier grade.</p>
<dl>__GUIDE__</dl>
<p class="mute">Keys: focus a question, then <b>y</b> / <b>n</b> / <b>u</b> (unsure, blank).
Answers save in this browser as you go. A blank is data; a guess is noise.</p>
</details>
<div id="cases"></div>
</main>
<script>
const CASES=__DATA__, Q=["edit_ok","direction","invented"], KEY="blind_rating_seed___SEED__";
let S={};try{S=JSON.parse(localStorage.getItem(KEY)||"{}")}catch(e){}
const who=document.getElementById("who");
try{who.value=localStorage.getItem(KEY+"_who")||""}catch(e){}
who.oninput=()=>{try{localStorage.setItem(KEY+"_who",who.value)}catch(e){}};
function save(){try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}}
function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;")}
function val(n,q){return (S[n]||{})[q]||""}
function done(n){return Q.every(q=>val(n,q)!=="")}
function paint(n){
  document.querySelectorAll(`[data-case="${n}"] .seg`).forEach(seg=>{
    const v=val(n,seg.dataset.q);
    seg.querySelectorAll("button").forEach(b=>{
      b.classList.toggle("on-y",b.dataset.v==="y"&&v==="y");
      b.classList.toggle("on-n",b.dataset.v==="n"&&v==="n");
      b.classList.toggle("on-b",b.dataset.v==="u"&&v==="u");
      b.setAttribute("aria-pressed",b.dataset.v===v);
    });
  });
  document.querySelector(`[data-case="${n}"]`).classList.toggle("done",done(n));
  const k=CASES.filter(c=>done(c.case)).length;
  document.getElementById("count").textContent=`${k}/${CASES.length} rated`;
  document.getElementById("fill").style.width=(100*k/CASES.length)+"%";
}
function set(n,q,v){S[n]=S[n]||{};S[n][q]=v;save();paint(n);filter()}
function filter(){const t=document.getElementById("todo").checked;
  CASES.forEach(c=>{document.querySelector(`[data-case="${c.case}"]`).style.display=(t&&done(c.case))?"none":""})}
function next(card,i){const qs=card.querySelectorAll(".q");
  if(i<qs.length-1)qs[i+1].focus();else{const n=card.nextElementSibling;
  if(n){n.scrollIntoView({block:"start"});n.querySelector(".q").focus({preventScroll:true})}}}
const w=document.getElementById("cases");
CASES.forEach(c=>{
  const d=document.createElement("section");d.className="case";d.dataset.case=c.case;
  d.innerHTML=`<h2>Case ${c.case}</h2><div class="mute">Test: <code>${esc(c.test)}</code></div>
  <pre>${esc(c.diff)}</pre><div class="runs"><div class="box"><b>Before the commit</b><br>${esc(c.before)}</div>
  <div class="box"><b>After the commit</b><br>${esc(c.after)}</div></div>
  <div class="said"><b>The sentence:</b> ${esc(c.said)}</div>`;
  Q.forEach((q,i)=>{
    const r=document.createElement("div");r.className="q";r.tabIndex=0;
    r.innerHTML=`<span class="name">${q}</span>`;
    const seg=document.createElement("div");seg.className="seg";seg.dataset.q=q;
    [["y","Y"],["n","N"],["u","unsure"]].forEach(([v,l])=>{
      const b=document.createElement("button");b.textContent=l;b.dataset.v=v;
      b.setAttribute("aria-label",`${q}: ${l}`);
      b.onclick=()=>{set(c.case,q,v);next(d,i)};seg.appendChild(b)});
    r.appendChild(seg);
    r.addEventListener("keydown",e=>{const k=e.key.toLowerCase();
      if(k==="y"||k==="n"||k==="u"){set(c.case,q,k);next(d,i);e.preventDefault()}});
    d.appendChild(r)});
  w.appendChild(d);paint(c.case)});
document.getElementById("todo").onchange=filter;
document.getElementById("dl").onclick=()=>{
  const rows=["case,"+Q.join(",")].concat(CASES.map(c=>[c.case].concat(Q.map(q=>{
    const v=val(c.case,q);return v==="u"?"":v})).join(",")));
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob([rows.join("\\n")+"\\n"],{type:"text/csv"}));
  a.download=`ratings_${(who.value||"rater").replace(/[^A-Za-z0-9_-]/g,"")}.csv`;a.click()};
</script></body></html>
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--emit", action="store_true")
    ap.add_argument("--score", type=pathlib.Path, nargs="+")
    ap.add_argument("--n", type=int, default=15, help="cases per arm")
    ap.add_argument("--seed", type=int, default=20261210)
    ap.add_argument("--out", type=pathlib.Path, default=OUT)
    args = ap.parse_args()
    if args.emit:
        emit(args.n, args.seed, args.out)
        return 0
    if args.score:
        return score(args.score, args.out)
    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
