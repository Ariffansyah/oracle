"""The three-arm ablation again, on real bugs instead of synthetic ones.

`bench/eval_explain_arms.py` ran exec / score / diff over 519 mutants and found
exec 93%, score 39%, diff 39%, with score and diff indistinguishable (p=0.699).
Two objections survived it, and both are about the corpus rather than the
result:

  * the rows were synthetic, so "quotes both values" is a claim about tidy
    ten-line programs, not about code anybody maintains
  * the gate had no history to work from, scored AUC 0.557, and therefore the
    score arm was narrating noise

This is the same comparison on BugsInPy: real projects, real bugs, the
project's own failing test, and a gate with all 14 metrics live.

What is scored changes with the corpus, and it has to. A real bug's `after` is
just "the test passes" and carries no information, so "quotes both values" would
be measuring nothing. What separates a grounded explanation from a fluent one
here is whether it gets the OBSERVED FAILURE right:

  names_exception    it names the exception class the test actually raised
  quotes_signature   it reproduces a distinctive part of the real message
  invents_exception  it names some OTHER exception, and not the real one
  names_file         it names the file the patch actually touches

`invents_exception` is the counter-example the synthetic corpus could not
produce, and it is the failure that matters: an explanation that confidently
reports a ValueError where the program raised a TypeError reads exactly as well
as a correct one.

    python bench/eval_bugsinpy_arms.py --arm exec  --out data/bip_arm_exec.json
    python bench/eval_bugsinpy_arms.py --arm score --out data/bip_arm_score.json
    python bench/eval_bugsinpy_arms.py --arm diff  --out data/bip_arm_diff.json

Every row above is a FIX: the test fails before and passes after. A JIT reviewer
exists for the other direction, a commit that breaks a passing run, and the
paper never measured it on a real bug. `--direction introduce` replays each fix
backwards -- the same two runs, swapped, and the diff reversed -- so the commit
under review now causes the failure. It needs `--neutral`, because the plain
prompt shows the fix's own commit message and asks for "the failure it fixes".
Compare it against `--direction fix --neutral`, not against the published arms,
so that direction is the only thing that differs:

    python bench/eval_bugsinpy_arms.py --arm exec --neutral --direction fix \\
        --adapter artifacts/sft-exec-v3 --out data/bip_arm_v3neutral_fix.json
    python bench/eval_bugsinpy_arms.py --arm exec --neutral --direction introduce \\
        --adapter artifacts/sft-exec-v3 --out data/bip_arm_v3neutral_intro.json

`--arm copy` runs no model. It pastes the measurement into a fixed sentence, which
is what `grounded` scores when nothing is understood at all.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

SYSTEM = """You are ORACLE, a code reviewer. You are given one commit from a real project.

Answer with one JSON object and one key:

  "explanation"   one or two sentences telling a developer what this change does
                  to the behaviour the project's own tests observe. Name the
                  construct that changed, and quote the exact failure it fixes."""

NEUTRAL_SYSTEM = SYSTEM.replace("the exact failure it fixes.",
                                "the exact failure it fixes or causes.")

EXTRA = {
    "exec": "\n\n## Measured by running the project's own test\n"
            "before: {before}\nafter:  {after}",
    "score": "\n\n## Defect predictor\nA just-in-time defect model scores this "
             "commit at {score:.1%} risk of introducing a defect.",
    "diff": "",
    "copy": "",
}

_EXC = re.compile(r"\b([A-Z]\w*(?:Error|Exception))\b")
_STOP = {"the", "and", "for", "with", "that", "this", "was", "not", "object",
         "has", "does", "have", "from", "are", "but", "its", "into", "such"}


# Shared so the brace-counting bug that blanked 18 BugsInPy rows -- and
# any review whose failure message contained a lone brace -- is fixed in
# exactly one place. See oracle_reviewer/jsonio.py.
from oracle_reviewer.jsonio import first_json  # noqa: E402


def diff_of(user: str) -> str:
    m = re.search(r"```diff\n(.*?)```", user, re.S)
    return m.group(1) if m else user


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "")).strip().lower()


def message_of(sig: str) -> str:
    """The part of a failure signature after the exception class."""
    m = re.match(r"^[A-Za-z_][\w.]*(?:Error|Exception):\s*(.*)$", sig.strip())
    return (m.group(1) if m else sig).strip()


def _tokens(msg: str) -> list[str]:
    """The parts of a failure message an explanation would have to reproduce.

    Numbers count. Half this corpus fails on a bare assertion -- `assert 0 == 6`,
    `assert not 'a' > 'a'` -- where the whole informative content IS the
    operands, and dropping short tokens left `assert` alone and scored a model
    that wrote "previously asserted 0 == 6" as having quoted nothing.
    """
    # \w+ and not [\w']+: these messages are full of quoted identifiers, and a
    # token of "'galaxyapi'" never matches an explanation that writes the name
    # without the quotes -- which is what an explanation normally does.
    out = []
    for t in re.findall(r"\w+", msg):
        if t.isdigit() or (len(t) > 2 and t not in _STOP):
            out.append(t)
    return out


def quotes_signature(expl: str, sig: str) -> bool:
    """Exact containment, or most of the message's distinctive tokens."""
    msg = norm(message_of(sig))
    if not msg:
        return False
    e = norm(expl)
    if msg and msg in e:
        return True
    toks = _tokens(msg)
    if len(toks) < 2:
        return False
    # A short or numeric token has to match as a word. Substring matching lets
    # "6" hit any explanation containing "16" or "60", and at these lengths that
    # is most of them.
    def hit(t: str) -> bool:
        if t.isdigit() or len(t) <= 3:
            return re.search(rf"\b{re.escape(t)}\b", e) is not None
        return t in e
    return sum(hit(t) for t in toks) / len(toks) >= 0.7


def invents_exception(expl: str, exc: str, signature: str = "") -> str | None:
    """An exception the explanation names that the measurement never produced.

    The measured signature can name more than one class, and both are measured.
    `AssertionError: ValueError not raised by follow` is a test asserting that a
    ValueError SHOULD have been raised: an explanation saying the commit now
    raises a ValueError is exactly right, and counting it as an invention was
    wrong. Same for cookiecutter-4, whose signature is `AttributeError: module
    'cookiecutter.exceptions' has no attribute 'FailedHookException'`. Anything
    the failure itself mentions is on the record; only names from nowhere count.
    """
    named = {m.group(1) for m in _EXC.finditer(expl or "")}
    if not named:
        return None
    measured = {m.group(1) for m in _EXC.finditer(signature or "")}
    if exc:
        measured.add(exc)
    # Naming something that was measured is grounding, and grounding is not
    # invention -- an explanation reading "a TypeError, not a ValueError" is
    # contrasting, not fabricating. Only an explanation that names an exception
    # and none of the measured ones has asserted a failure out of nothing.
    if named & measured:
        return None
    other = sorted(named - measured)
    if not other:
        return None
    seen = ", ".join(sorted(measured)) if measured else "no exception"
    return f"says {', '.join(other)}; the measured failure names {seen}"


_KEYWORDS = {"self", "none", "true", "false", "return", "import", "from",
             "class", "elif", "else", "with", "def", "for", "while", "not",
             "and", "or", "in", "is", "if", "try", "except", "raise", "pass",
             "lambda", "assert", "print", "type", "str", "int", "list", "dict"}


def names_symbol(expl: str, diff: str) -> bool:
    """Does the explanation name something the patch actually touched?

    Not the FILE. The model is asked to name the construct that changed, and it
    does exactly that -- "the `start` argument", "the `__gt__` method" -- so a
    file-name check scored 0/6 on explanations that had located the change
    correctly. What is worth checking is whether the identifier it names is one
    that appears on a changed line.
    """
    idents = set()
    for line in diff.split("\n"):
        if line[:1] not in "+-" or line[:2] in ("++", "--"):
            continue
        for t in re.findall(r"[A-Za-z_]\w{3,}", line):
            if t.lower() not in _KEYWORDS:
                idents.add(t)
    e = norm(expl)
    return any(t.lower() in e for t in idents)


def from_commit_message(expl: str, subject: str, exc: str) -> bool:
    """Was the exception it named taken from the commit message?

    httpie-1's subject is "Fixed #451 - OSError: [Errno 36] File name too long".
    The measured failure is an AttributeError. The model reported the OSError --
    it repeated what the author wrote instead of what the test did. ORACLE's own
    training prompt says to trust the code and not the message; this counts how
    often that instruction loses.
    """
    named = {m.group(1) for m in _EXC.finditer(expl or "")} - {exc}
    if not named:
        return False

    subj = norm(subject)
    return any(n.lower() in subj for n in named)


def _swap_side(path: str) -> str:
    if path.startswith("a/"):
        return "b/" + path[2:]
    if path.startswith("b/"):
        return "a/" + path[2:]
    return path


def reverse_diff(diff: str) -> str:
    """The same change, undone: what `git apply -R` would apply.

    Within each run of changed lines the removals are written first, as git
    writes them, so a reversed hunk reads like a commit and not like a fix
    printed upside down.
    """
    out: list[str] = []
    minus: list[str] = []
    plus: list[str] = []
    last: list[str] = out
    old_path = None
    in_hunk = False

    def flush():
        out.extend(minus)
        out.extend(plus)
        minus.clear()
        plus.clear()

    for line in diff.split("\n"):
        if line.startswith("diff --git "):
            flush()
            in_hunk = False
            out.append(line)
            last = out
        elif not in_hunk and line.startswith("--- "):
            old_path = line[4:]
        elif not in_hunk and line.startswith("+++ ") and old_path is not None:
            out.append("--- " + _swap_side(line[4:]))
            out.append("+++ " + _swap_side(old_path))
            old_path = None
        elif not in_hunk and line.startswith("new file mode"):
            out.append("deleted" + line[len("new"):])
        elif not in_hunk and line.startswith("deleted file mode"):
            out.append("new" + line[len("deleted"):])
        elif not in_hunk and line.startswith("index "):
            out.append(re.sub(r"^index (\w+)\.\.(\w+)", r"index \2..\1", line))
        elif line.startswith("@@"):
            flush()
            in_hunk = True
            out.append(re.sub(r"^@@ -(\S+) \+(\S+) @@", r"@@ -\2 +\1 @@", line))
            last = out
        elif in_hunk and line.startswith("+"):
            minus.append("-" + line[1:])
            last = minus
        elif in_hunk and line.startswith("-"):
            plus.append("+" + line[1:])
            last = plus
        elif line.startswith("\\"):
            # "\ No newline at end of file" belongs to the line above it.
            last.append(line)
        else:
            flush()
            out.append(line)
            last = out
    flush()
    return "\n".join(out)


def without_message(user: str) -> str:
    """The prompt with its `## Commit` section removed.

    A reversed fix has no commit message of its own, and the fix's message
    ("fix `tenumerate(start)`") would tell the model the direction outright.
    """
    return re.sub(r"\A## Commit\n.*?\n\n(?=## Changes)", "", user, flags=re.S)


# "which previously caused the test to fail" puts the failure in the past: a fix.
_SAYS_FIX = re.compile(r"\b(fix(es|ed)?|resolv(es|ed)|correct(s|ed)|now pass(es)?|"
                       r"previously (caus\w+|fail\w*|rais\w+|led))\b", re.I)
_SAYS_BREAK = re.compile(r"\b(introduc(es|ed)|break(s)?|broke|now (fails?|raises?)|"
                         r"regress\w*)\b", re.I)


def wrong_direction(expl: str, direction: str) -> bool:
    """Does the sentence call a fix a breakage, or a breakage a fix?

    A heuristic over the verb, so it only counts a sentence that commits to one
    direction: "fixes the TypeError" on a commit that causes it. A sentence
    using both verbs, or neither, is not counted. Read a sample before trusting
    the number.
    """
    fix = bool(_SAYS_FIX.search(expl or ""))
    brk = bool(_SAYS_BREAK.search(expl or ""))
    return (brk and not fix) if direction == "fix" else (fix and not brk)


def generate_local(prompts: list[str], args) -> list[str]:
    """The 3B, here, on the GPU. `--no-adapter` gives the untrained base."""
    import torch
    from peft import PeftModel
    from transformers import (AutoModelForCausalLM, AutoTokenizer,
                              BitsAndBytesConfig)
    from config import BASE_MODEL

    name = args.base_model or BASE_MODEL
    tok = AutoTokenizer.from_pretrained(name, padding_side="left")
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        name, device_map={"": 0},
        quantization_config=BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True))
    if not args.no_adapter:
        model = PeftModel.from_pretrained(model, str(args.adapter))
    model.eval()
    print(f"  {name}" + ("" if args.no_adapter else f" + {args.adapter.name}"),
          flush=True)

    # Batch, and batch rows of SIMILAR length together: these diffs run from a
    # few hundred characters to several thousand, and padding a short prompt out
    # to the longest in its batch spends the whole saving on nothing. Greedy
    # decoding makes this reordering safe -- each row's output does not depend on
    # what it is batched with -- and the original order is restored afterwards.
    if getattr(args, "prompt", "plain") == "strong":
        from bench.strong_prompt import messages as _turns
        print("  prompt: strong (system + 3 hand-written examples)", flush=True)
    else:
        def _turns(u):
            return [{"role": "system", "content": args.system},
                    {"role": "user", "content": u}]
    prompts = [tok.apply_chat_template(_turns(u), tokenize=False,
                                       add_generation_prompt=True)
               for u in prompts]
    order = sorted(range(len(prompts)), key=lambda i: len(prompts[i]))
    texts: list[str] = [""] * len(prompts)
    for start in range(0, len(order), args.batch):
        idx = order[start:start + args.batch]
        # Length-sorting puts the LONGEST prompts in the final batches, so an
        # over-large batch does not fail early -- it fails at row 400 of 458 and
        # takes the whole run with it, because nothing is written until the end.
        # That happened once with `--prompt strong`, whose few-shot prefix adds
        # ~900 tokens to every row. Falling back to one row at a time costs a
        # few seconds on the handful of batches that need it.
        def _run(sel):
            batch = tok([prompts[i] for i in sel], return_tensors="pt",
                        padding=True).to(model.device)
            with torch.no_grad():
                out = model.generate(**batch, max_new_tokens=args.max_new_tokens,
                                     do_sample=False,
                                     pad_token_id=tok.pad_token_id)
            return batch, out
        try:
            batch, gen = _run(idx)
        except torch.OutOfMemoryError:
            torch.cuda.empty_cache()
            print(f"  OOM on a batch of {len(idx)}; retrying one at a time",
                  flush=True)
            for i in idx:
                try:
                    b1, g1 = _run([i])
                    texts[i] = tok.decode(g1[0][b1["input_ids"].shape[1]:],
                                          skip_special_tokens=True)
                except torch.OutOfMemoryError:
                    torch.cuda.empty_cache()
                    print(f"  OOM on a single row; skipping {i}", flush=True)
                    texts[i] = ""
            print(f"  {start + len(idx)}/{len(prompts)}", flush=True)
            continue
        cut = batch["input_ids"].shape[1]
        for k, i in enumerate(idx):
            texts[i] = tok.decode(gen[k][cut:], skip_special_tokens=True)
        done = start + len(idx)
        if done % 40 < args.batch:
            print(f"  {done}/{len(prompts)}", flush=True)
    return texts


def generate_api(prompts: list[str], args) -> list[str]:
    """A hosted model, for the "why not just use a big one" question.

    Reuses corpus.label.ask, which paces on the rate-limit headers and rotates
    keys -- on a free tier a 429 is the normal case, not an error.
    """
    from corpus.label import PROVIDERS, ask

    provider = PROVIDERS[args.provider]
    print(f"  {args.provider}:{args.api_model}", flush=True)
    texts = []
    for i, prompt in enumerate(prompts, 1):
        try:
            texts.append(ask(provider, args.api_model, args.system, prompt,
                             temperature=0.0, timeout=90))
        except Exception as e:  # noqa: BLE001
            print(f"  row {i}: {type(e).__name__}: {e}"[:160], flush=True)
            texts.append("")
        if i % 40 == 0:
            print(f"  {i}/{len(prompts)}", flush=True)
    return texts


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=list(EXTRA), required=True)
    ap.add_argument("--dataset", type=pathlib.Path,
                    default=ROOT / "data/bugsinpy_rows.jsonl")
    ap.add_argument("--scores", type=pathlib.Path,
                    default=ROOT / "data/bugsinpy_gate_scores.json")
    ap.add_argument("--adapter", type=pathlib.Path,
                    default=ROOT / "artifacts/oracle-reviewer-3b")
    ap.add_argument("--prompt", choices=("plain", "strong"), default="plain",
                    help="plain is the published arms; strong is the "
                         "hand-built few-shot baseline in bench/strong_prompt.py")
    ap.add_argument("--no-adapter", action="store_true",
                    help="the untrained base model, as the reference the trained "
                         "number needs")
    ap.add_argument("--base-model", default=None)
    ap.add_argument("--backend", choices=("local", "api"), default="local",
                    help="`api` asks a hosted model over an OpenAI-compatible "
                         "endpoint instead of loading weights here")
    ap.add_argument("--provider", default="groq")
    ap.add_argument("--api-model", default="openai/gpt-oss-120b")
    ap.add_argument("--limit", type=int, default=0)
    # 320 was the synthetic bench's budget. A real explanation here is one or
    # two sentences inside a small JSON object; 128 tokens has never truncated
    # one, and on a 1660 SUPER the difference is hours.
    ap.add_argument("--max-new-tokens", type=int, default=128)
    ap.add_argument("--batch", type=int, default=4)
    ap.add_argument("--max-diff-chars", type=int, default=6000)
    ap.add_argument("--direction", choices=("fix", "introduce"), default="fix",
                    help="introduce replays each fix backwards, so the commit "
                         "causes the failure instead of fixing it")
    ap.add_argument("--neutral", action="store_true",
                    help="drop the commit message and ask for the failure the "
                         "change fixes OR causes; required by --direction introduce")
    ap.add_argument("--out", type=pathlib.Path)
    args = ap.parse_args()
    if args.direction == "introduce" and not args.neutral:
        ap.error("--direction introduce needs --neutral: the plain prompt shows "
                 "the fix's message and asks for the failure the change fixes")
    if args.direction == "introduce" and args.arm == "score":
        ap.error("the gate scores were computed on the fix commits, not on "
                 "their reversals")
    if args.neutral and args.prompt == "strong":
        ap.error("--neutral rewrites the plain prompt; the strong prompt has "
                 "its own system message and examples")
    args.system = NEUTRAL_SYSTEM if args.neutral else SYSTEM

    rows = [json.loads(l) for l in open(args.dataset)]
    if args.limit:
        rows = rows[:args.limit]
    scores = {}
    if args.arm == "score":
        scores = json.loads(args.scores.read_text())
        missing = [r["id"] for r in rows
                   if (scores.get(r["id"]) or {}).get("score") is None]
        if missing:
            print(f"WARNING: {len(missing)} rows have no gate score and are "
                  f"dropped from every arm to keep the comparison paired: "
                  f"{missing[:5]}")
        rows = [r for r in rows
                if (scores.get(r["id"]) or {}).get("score") is not None]

    intro = args.direction == "introduce"
    prompts, shown = [], []
    for r in rows:
        user = r["messages"][1]["content"]
        if args.neutral:
            user = without_message(user)
        if intro:
            user = user.replace(diff_of(user), reverse_diff(diff_of(user)))
        if len(user) > args.max_diff_chars:
            user = user[:args.max_diff_chars] + "\n...(diff truncated)\n```"
        before, after = (r["after"], r["before"]) if intro else (r["before"], r["after"])
        shown.append((before, after))
        user += EXTRA[args.arm].format(
            before=before, after=after,
            score=(scores.get(r["id"], {}) or {}).get("score", 0.0))
        prompts.append(user)

    if args.arm == "copy":
        texts = [json.dumps({"explanation": f"Before this change the test "
                             f"reported: {b}. After it: {a}."}) for b, a in shown]
    elif args.backend == "api":
        texts = generate_api(prompts, args)
    else:
        texts = generate_local(prompts, args)

    n = {"parsed": 0, "exception": 0, "signature": 0, "invented": 0,
         "from_message": 0, "symbol": 0, "grounded": 0, "wrong_direction": 0}
    out_rows = []
    for i, r in enumerate(rows, 1):
        expl = str((first_json(texts[i - 1]) or {}).get("explanation") or "")
        # The failure is the fix's `before`, whichever side the prompt showed it on.
        failure = r["before"]

        exc_ok = bool(expl) and bool(r["exception"]) and r["exception"] in expl
        sig_ok = bool(expl) and quotes_signature(expl, failure)
        inv = invents_exception(expl, r["exception"], failure) if expl else None
        dir_bad = bool(expl) and wrong_direction(expl, args.direction)
        f_ok = bool(expl) and names_symbol(expl, diff_of(r["messages"][1]["content"]))
        msg_ok = bool(inv) and from_commit_message(expl, r.get("subject", ""),
                                                   r["exception"])
        n["parsed"] += bool(expl)
        n["exception"] += exc_ok
        n["signature"] += sig_ok
        n["invented"] += bool(inv)
        n["from_message"] += msg_ok
        n["symbol"] += f_ok
        n["grounded"] += bool((exc_ok or sig_ok) and not inv)
        n["wrong_direction"] += dir_bad
        # `raw` is kept ONLY when nothing parsed. 18 rows of the v3 arm scored
        # "produced no explanation" and the arm file had no way to say whether
        # that was the model or the parser -- it was the parser, and diagnosing
        # it cost a re-run of all 458. Storing the unparsed text makes the same
        # question answerable from the file. It is capped and it is absent on
        # the ~96% of rows that parse, so the file does not grow meaningfully.
        row = {"id": r["id"], "project": r["project"],
               "exception": r["exception"], "before": shown[i - 1][0],
               "after": shown[i - 1][1], "failure": failure,
               "explanation": expl[:800], "names_exception": exc_ok,
               "quotes_signature": sig_ok, "invented": inv,
               "from_message": msg_ok, "names_symbol": f_ok,
               "wrong_direction": dir_bad}
        if not expl:
            row["raw"] = str(texts[i - 1])[:2000]
        out_rows.append(row)

    tot = len(rows)
    pct = lambda a: f"{a}/{tot} ({a / tot:.0%})" if tot else "0/0"
    print(f"\n=== arm {args.arm}  direction={args.direction}"
          f"{'  neutral' if args.neutral else ''}  n={tot}")
    print(f"  produced an explanation      {pct(n['parsed'])}")
    print(f"  names the real exception     {pct(n['exception'])}")
    print(f"  quotes the real message      {pct(n['signature'])}")
    print(f"  names a changed identifier   {pct(n['symbol'])}")
    print(f"  INVENTS a different failure  {pct(n['invented'])}   <- the one that hurts")
    print(f"    ...of those, taken from the commit message: {n['from_message']}")
    print(f"  grounded (right, not invented) {pct(n['grounded'])}")
    print(f"  states the opposite direction  {pct(n['wrong_direction'])}   (verb heuristic)")
    if args.out:
        args.out.write_text(json.dumps({"arm": args.arm, "direction": args.direction,
                                        "neutral": args.neutral, "counts": n,
                                        "n": tot, "rows": out_rows}, indent=1))
        print(f"  wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
