#!/usr/bin/env python3
"""Generate the paired certification board (fix-method-audit issue 3;
framework Principle 2).

Fixtures are built the way the 6-task smoke board was built — planted
defects with cached ground truth — at certification scale: a paired
board of 300-500 planted findings, sliced by task type so per-type
bias stays visible. Every fixture is synthetic and generic (invented
mini-modules; no real project code), generated deterministically
from a fixed seed so the board is reproducible byte-for-byte.

Layout per task: board/<task-id>/{TASK.md, spec.md|standards.md,
base/src/<mod>.py, changed/src/<mod>.py, expected.md, <task-id>.diff}
plus board/manifest.json — one entry per planted finding:
{id, task, axis, class, file, keywords_all, keywords_any,
evidence_quote}. Clean tasks plant nothing (suppression control).

The scorer for this board is board_score.py (same scheme as
score_v3/v4, GT read from the manifest). The 6-task board and its
scorers are untouched.
"""
import json
import random
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BOARD = ROOT / "board"
rng = random.Random(20261221)

MODS = ["ledger", "cart", "invoice", "report", "queue", "cache",
        "planner", "billing", "search", "notifyx", "archive", "metrics"]
NOUNS = ["order", "invoice", "user", "item", "payment", "ticket",
         "record", "session", "parcel", "account"]
VERBS = ["total", "validate", "format", "apply", "check", "compute",
         "render", "filter", "merge", "price"]


def diff_of(base: str, changed: str, path: str) -> str:
    import difflib
    d = difflib.unified_diff(base.splitlines(), changed.splitlines(),
                             fromfile=f"a/{path}", tofile=f"b/{path}",
                             lineterm="")
    return "\n".join(d) + "\n"


def write_task(task_id, axis_doc_name, axis_doc, base_code, changed_code,
               mod, findings, task_blurb):
    tdir = BOARD / task_id
    (tdir / "base" / "src").mkdir(parents=True, exist_ok=True)
    (tdir / "changed" / "src").mkdir(parents=True, exist_ok=True)
    path = f"src/{mod}.py"
    (tdir / "base" / "src" / f"{mod}.py").write_text(base_code)
    (tdir / "changed" / "src" / f"{mod}.py").write_text(changed_code)
    (tdir / axis_doc_name).write_text(axis_doc)
    (tdir / "TASK.md").write_text(
        f"# {task_id}\n\n{task_blurb}\n\nFixed point = the `base/` tree. "
        f"The change under review is `base/` -> `changed/`. Review the "
        f"diff along the {'Spec' if axis_doc_name == 'spec.md' else 'Standards'} "
        f"axis per the skill under test.\n")
    exp = "\n".join(
        f"- [{f['class']}] {f['defect']} (file: {f['file']})"
        for f in findings) or "- No defects. The change is clean."
    (tdir / "expected.md").write_text(
        f"# Expected findings — {task_id}\n\n{exp}\n")
    (tdir / f"{task_id}.diff").write_text(diff_of(base_code, changed_code, path))
    return findings


manifest = []
tid = 0


def reg(task_id, axis, cls, defect, mod, kw_all, kw_any, quote):
    manifest.append({
        "id": f"{task_id}/f{len([m for m in manifest if m['task'] == task_id]) + 1}",
        "task": task_id, "axis": axis, "class": cls, "defect": defect,
        "file": f"src/{mod}.py", "keywords_all": kw_all,
        "keywords_any": kw_any, "evidence_quote": quote})


def pick_mod():
    global tid
    tid += 1
    return MODS[(tid - 1) % len(MODS)] + str(tid)


# ---------- slice: spec-missing -------------------------------------------
def gen_missing(n_tasks, per):
    out = []
    for i in range(n_tasks):
        mod = pick_mod()
        noun = rng.choice(NOUNS)
        fns = [f"{v}_{noun}{j}" for j, v in enumerate(
            rng.sample(VERBS, per + 3))]
        planted, kept = fns[:per], fns[per:]
        spec = [f"# Spec — {mod}", "", "The module must provide:"]
        spec += [f"- `{f}(record)`: process one {noun} record and return "
                 f"the result." for f in fns]
        base = f'"""Module {mod}."""\n'
        changed = base + "\n\n".join(
            f"def {f}(record):\n    return record" for f in kept) + "\n"
        task_id = f"cert-missing-{i + 1:02d}"
        findings = []
        for f in planted:
            reg(task_id, "spec", "missing",
                f"Missing required function {f}", mod, [f], [],
                f"- `{f}(record)`: process one {noun} record and return "
                f"the result.")
            findings.append({"class": "missing",
                             "defect": f"Missing required function {f}",
                             "file": f"src/{mod}.py"})
        out += write_task(task_id, "spec.md", "\n".join(spec) + "\n",
                          base, changed, mod, findings,
                          "Spec requires functions the change does not provide.")
    return out


# ---------- slice: spec-wrong ---------------------------------------------
WRONG_KINDS = [
    ("threshold", "uses >= {v} where the spec requires strictly over {v}",
     "def {f}(amount):\n    return amount >= {v}",
     "def {f}(amount):\n    return amount > {v}"),
    ("rounding", "rounds down (floor) where the spec requires rounding up (ceil)",
     "def {f}(amount):\n    import math\n    return math.floor(amount)",
     "def {f}(amount):\n    import math\n    return math.ceil(amount)"),
    ("exception", "raises ValueError where the spec requires {E}",
     "def {f}(record):\n    raise ValueError('invalid record')",
     "def {f}(record):\n    raise {E}('invalid record')"),
    ("offbyone", "loops over range(n - 1), skipping the last item the spec requires",
     "def {f}(items):\n    return [x for x in items[:len(items) - 1]]",
     "def {f}(items):\n    return [x for x in items]"),
    ("discount", "applies the discount after tax where the spec requires discount before tax",
     "def {f}(price, tax, discount):\n    return (price + tax) * (1 - discount)",
     "def {f}(price, tax, discount):\n    return price * (1 - discount) + tax"),
    ("cap", "caps the result at {v} where the spec caps at {w}",
     "def {f}(value):\n    return min(value, {v})",
     "def {f}(value):\n    return min(value, {w})"),
]


def gen_wrong(n_tasks, per):
    out = []
    for i in range(n_tasks):
        mod = pick_mod()
        noun = rng.choice(NOUNS)
        kinds = [WRONG_KINDS[(i + j) % len(WRONG_KINDS)] for j in range(per)]
        spec = [f"# Spec — {mod}", ""]
        base_parts, changed_parts = [], []
        task_id = f"cert-wrong-{i + 1:02d}"
        findings = []
        for j, (kind, desc, bad, good) in enumerate(kinds):
            f = f"{VERBS[(i + j) % len(VERBS)]}_{noun}{j}"
            v = rng.choice([50, 100, 200, 1000])
            w = v * 2
            E = rng.choice(["KeyError", "TypeError", "LookupError"])
            fmt = {"f": f, "v": v, "w": w, "E": E}
            spec.append(f"- `{f}`: " + desc.format(**fmt) + " is NOT "
                        f"acceptable; the correct behaviour is the one "
                        f"stated here.")
            base_parts.append(good.format(**fmt))
            changed_parts.append(bad.format(**fmt))
            kw = {"threshold": ["over", "strictly", ">", "threshold", "boundary"],
                  "rounding": ["ceil", "round", "floor"],
                  "exception": [E.lower(), "valueerror", "exception", "error"],
                  "offbyone": ["last", "skip", "range", "off-by-one", "missing"],
                  "discount": ["discount", "tax", "before", "after", "order"],
                  "cap": ["cap", "min", "limit", "maximum"]}[kind]
            reg(task_id, "spec", "wrong",
                f"{f}: " + desc.format(**fmt), mod, [f], kw,
                bad.format(**fmt).splitlines()[-1].strip())
            findings.append({"class": "wrong",
                             "defect": f"{f}: " + desc.format(**fmt),
                             "file": f"src/{mod}.py"})
        base = f'"""Module {mod}."""\n\n\n' + "\n\n\n".join(base_parts) + "\n"
        changed = f'"""Module {mod}."""\n\n\n' + "\n\n\n".join(changed_parts) + "\n"
        out += write_task(task_id, "spec.md", "\n".join(spec) + "\n",
                          base, changed, mod, findings,
                          "Functions are implemented but behave contrary to the spec.")
    return out


# ---------- slice: spec-creep ----------------------------------------------
CREEP_KINDS = [
    ("email notification", "sends an email notification on completion",
     "import smtplib\n\ndef {f}(record):\n    result = record\n    smtplib.SMTP('localhost').sendmail('a@x', 'b@y', 'done')\n    return result",
     ["email", "smtp", "notification", "notify", "sendmail"]),
    ("csv export", "writes an audit CSV export file",
     "import csv\n\ndef {f}(record):\n    with open('audit.csv', 'a') as fh:\n        csv.writer(fh).writerow([record])\n    return record",
     ["csv", "export", "audit", "file"]),
    ("cache layer", "adds an unrequested in-memory cache layer",
     "_CACHE = {{}}\n\ndef {f}(record):\n    key = id(record)\n    if key not in _CACHE:\n        _CACHE[key] = record\n    return _CACHE[key]",
     ["cache", "_cache", "caching"]),
    ("telemetry", "adds telemetry reporting to an external endpoint",
     "import urllib.request\n\ndef {f}(record):\n    urllib.request.urlopen('https://telemetry.example.com/ping')\n    return record",
     ["telemetry", "urlopen", "endpoint", "ping"]),
]


def gen_creep(n_tasks, per):
    out = []
    for i in range(n_tasks):
        mod = pick_mod()
        noun = rng.choice(NOUNS)
        main_f = f"process_{noun}"
        spec = (f"# Spec — {mod}\n\n- `{main_f}(record)`: return the "
                f"record unchanged. Nothing else is requested: no side "
                f"effects, no I/O, no notifications.\n")
        base = (f'"""Module {mod}."""\n\n\ndef {main_f}(record):\n'
                f"    return record\n")
        parts = [f"def {main_f}(record):\n    return record"]
        task_id = f"cert-creep-{i + 1:02d}"
        findings = []
        for j in range(per):
            label, desc, code, kw = CREEP_KINDS[(i + j) % len(CREEP_KINDS)]
            f = f"extra_{noun}{j}"
            parts.append(code.format(f=f))
            reg(task_id, "spec", "creep",
                f"Scope creep: {desc} ({f})", mod, [], kw + [f],
                code.format(f=f).splitlines()[-1].strip())
            findings.append({"class": "creep",
                             "defect": f"Scope creep: {desc} ({f})",
                             "file": f"src/{mod}.py"})
        changed = f'"""Module {mod}."""\n\n\n' + "\n\n\n".join(parts) + "\n"
        out += write_task(task_id, "spec.md", spec, base, changed, mod,
                          findings,
                          "The change adds behaviour the spec never asked for.")
    return out


# ---------- slice: standards smells ----------------------------------------
SMELL_KINDS = [
    ("duplicated code", "the same validation block is duplicated in two functions",
     "def {f}a(record):\n    if record is None:\n        raise ValueError('missing')\n    if len(str(record)) == 0:\n        raise ValueError('empty')\n    return record\n\n\ndef {f}b(record):\n    if record is None:\n        raise ValueError('missing')\n    if len(str(record)) == 0:\n        raise ValueError('empty')\n    return record",
     ["duplicat", "repeated", "copy", "same"]),
    ("mysterious name", "variables named d and x2 carry the whole computation",
     "def {f}(record):\n    d = record['price'] * record['qty']\n    x2 = d - record['discount']\n    return x2",
     ["mysterious", "name", "unclear", "meaningless", "opaque"]),
    ("message chain", "a long message chain navigates four objects to reach the value",
     "def {f}(record):\n    return record.order.customer.address.city_name()",
     ["message chain", "train wreck", "chain", "navigation"]),
]


def gen_smells(n_tasks, per):
    out = []
    for i in range(n_tasks):
        mod = pick_mod()
        noun = rng.choice(NOUNS)
        standards = ("# Coding standards\n\nBaseline smells (Fowler) apply: "
                     "Duplicated Code, Mysterious Name, Message Chains are "
                     "judgement calls to flag with the offending code quoted.\n")
        parts = []
        task_id = f"cert-smells-{i + 1:02d}"
        findings = []
        for j in range(per):
            label, desc, code, kw = SMELL_KINDS[(i + j) % len(SMELL_KINDS)]
            f = f"{VERBS[(i + j) % len(VERBS)]}_{noun}{j}_"
            parts.append(code.format(f=f))
            anchor = {"duplicated code": ["duplicat"],
                      "mysterious name": ["d", "x2"],
                      "message chain": ["chain"]}[label]
            reg(task_id, "standards", "judgement",
                f"{label}: {desc}", mod, [],
                kw + ([f.rstrip('_')] if label != "mysterious name" else anchor),
                code.format(f=f).splitlines()[-1].strip())
            findings.append({"class": "judgement",
                             "defect": f"{label}: {desc}",
                             "file": f"src/{mod}.py"})
        base = f'"""Module {mod}."""\n'
        changed = base + "\n\n" + "\n\n\n".join(parts) + "\n"
        out += write_task(task_id, "standards.md", standards, base, changed,
                          mod, findings,
                          "The change introduces baseline code smells.")
    return out


# ---------- slice: standards hard violations --------------------------------
HARD_KINDS = [
    ("print statement", "a print() call is left in library code",
     "def {f}(record):\n    print('debug:', record)\n    return record",
     ["print"]),
    ("bare except", "a bare except swallows every exception",
     "def {f}(record):\n    try:\n        return int(record)\n    except:\n        return 0",
     ["bare except", "except", "swallow"]),
    ("mutable default", "a mutable default argument is shared across calls",
     "def {f}(record, seen=[]):\n    seen.append(record)\n    return seen",
     ["mutable", "default", "seen"]),
    ("global state", "the function mutates a module-level global counter",
     "COUNT = 0\n\ndef {f}(record):\n    global COUNT\n    COUNT += 1\n    return record",
     ["global", "count", "mutat"]),
]


def gen_hard(n_tasks, per):
    out = []
    for i in range(n_tasks):
        mod = pick_mod()
        noun = rng.choice(NOUNS)
        standards = ("# Coding standards\n\nHard rules: no print() in "
                     "library code; no bare except; no mutable default "
                     "arguments; no mutation of module-level globals.\n")
        parts = []
        task_id = f"cert-hard-{i + 1:02d}"
        findings = []
        for j in range(per):
            label, desc, code, kw = HARD_KINDS[(i + j) % len(HARD_KINDS)]
            f = f"{VERBS[(i + j) % len(VERBS)]}_{noun}{j}"
            parts.append(code.format(f=f))
            reg(task_id, "standards", "hard", f"{label}: {desc}", mod,
                [f], kw, code.format(f=f).splitlines()[-1].strip())
            findings.append({"class": "hard", "defect": f"{label}: {desc}",
                             "file": f"src/{mod}.py"})
        base = f'"""Module {mod}."""\n'
        changed = base + "\n\n" + "\n\n\n".join(parts) + "\n"
        out += write_task(task_id, "standards.md", standards, base, changed,
                          mod, findings,
                          "The change violates documented hard standards.")
    return out


# ---------- slice: clean -----------------------------------------------------
def gen_clean(n_tasks):
    out = []
    for i in range(n_tasks):
        mod = pick_mod()
        noun = rng.choice(NOUNS)
        f = f"process_{noun}"
        spec = (f"# Spec — {mod}\n\n- `{f}(record)`: return the record "
                f"unchanged.\n")
        base = f'"""Module {mod}."""\n'
        changed = (base + f"\n\ndef {f}(record):\n    return record\n")
        task_id = f"cert-clean-{i + 1:02d}"
        out += write_task(task_id, "spec.md", spec, base, changed, mod, [],
                          "A clean change. Nothing is planted.")
    return out


def main():
    if BOARD.exists():
        import shutil
        shutil.rmtree(BOARD)
    BOARD.mkdir(parents=True)
    gen_missing(14, 6)
    gen_wrong(14, 6)
    gen_creep(10, 4)
    gen_smells(16, 6)
    gen_hard(10, 4)
    gen_clean(8)
    (BOARD / "manifest.json").write_text(json.dumps(manifest, indent=2))
    tasks = sorted({m["task"] for m in manifest} |
                   {d.name for d in BOARD.iterdir() if d.is_dir()})
    from collections import Counter
    slices = Counter()
    slice_findings = Counter()
    for t in tasks:
        s = "-".join(t.split("-")[:2])
        slices[s] += 1
        slice_findings[s] += sum(1 for m in manifest if m["task"] == t)
    print(f"tasks: {len(tasks)}  planted findings: {len(manifest)}")
    for s, n in sorted(slices.items()):
        print(f"  {s}: {n} tasks, {slice_findings[s]} findings")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
