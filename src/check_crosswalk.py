#!/usr/bin/env python3
"""Check the Perkins plan crosswalk (_meta/perkins-crosswalk.yml) against the documents it points at.

  python3 src/check_crosswalk.py --check     # exit 1 and list every problem
  python3 src/check_crosswalk.py --stamp     # re-record the document hashes AFTER re-reviewing the rows

The crosswalk has one row per Plan Guide item (keyed by its Perkins V citation) and, per pilot state,
whether that state's held plan answers it (`answered`, `partial` or `none`), and where: the document
id, the heading and a short quote of the passage. `problems()` keeps the file tied to the text:

- the rows are exactly the expected Guide items, each once, and every state is in every row;
- every document id exists, is a perkins_plan, and belongs to the state it is listed under;
- every heading and every quote is found in that document's `## Full text` (white space collapsed),
  and the quote comes at or after a place where the heading is printed;
- the `documents:` block at the end of the file records the sha256 of the `## Full text` of every plan
  document of the four states and of every other document the crosswalk cites; when a document's text
  differs (a re-fetch), the check fails and says to re-review that state's rows, because a changed plan can
  turn a `none` into an answer without touching any quoted passage. `--stamp` records the new hashes; run it
  only after the re-review;
- a `related` passage (one that looks like an answer, or points at one held elsewhere, and is not) is
  checked the same way and says why;
- `answered` carries answers and no gap; `partial` carries answers and a gap saying what is missing;
  `none` carries a gap and no answers; a gap is either `no-passage` (the plan has no such passage) or
  `stub` (the part that would hold it is a stub of that state's seed list, named by id).

The heading rule is weak where a plan prints no label for the item: the heading is then the first line of
the block, and any quote after it passes. The check also does not look for the end of a passage: a quote
may run into the next answer (review the quotes by eye). Keys are matched exactly, never by prefix:
`112` and `113(b)` are rows of their own, not prefixes of `112(c)` or `113(b)(...)`.

Nothing here reads the federal Plan Guide: the repo holds none. The one list of items, GUIDE, comes from
docs/research/07-plan-structure.md section 1.1.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CROSSWALK = ROOT / "_meta" / "perkins-crosswalk.yml"
STATES = ["oregon", "washington", "wisconsin", "minnesota"]
COVERAGE = ("answered", "partial", "none")
GAP_KINDS = ("no-passage", "stub")

# The Plan Guide's rows in its order, as (key, Guide number): note 07, section 1.1. The key is the Perkins V
# citation the Guide prints for the row. Two rows have no single statutory citation: III.B is keyed by the
# regulation note 07 prints for it (34 CFR 76.104, EDGAR certifications), and III.C (four forms) by its Guide
# number. This is the one copy of the list; the tests pin its size and the rows that matter.
GUIDE = [
    ("3(18)", "I"),
    ("122(c)", "II.A.1"), ("122(e)", "II.A.2"), ("122(d)(14)", "II.A.3"),
    ("122(d)(1)", "II.B.1.a"), ("122(d)(2)", "II.B.1.b"), ("122(d)(3)", "II.B.1.c"),
    ("122(d)(7)", "II.B.1.d"),
    ("122(d)(4)(A)", "II.B.2.a"), ("122(d)(4)(B)", "II.B.2.b"), ("122(d)(4)(C)", "II.B.2.c"),
    ("122(d)(4)(D)", "II.B.2.d"), ("122(d)(12)", "II.B.2.e"), ("134(b)", "II.B.2.f"),
    ("134(c)", "II.B.2.g"), ("135(b)", "II.B.2.h"),
    ("122(d)(9)", "II.B.3.a"), ("122(d)(6)", "II.B.4.a"),
    ("122(d)(5)", "II.C.1"), ("122(d)(8)", "II.C.2"), ("131(a)(3)", "II.C.3"), ("131(b)", "II.C.4"),
    ("132(b)", "II.C.5"), ("112(c)", "II.C.6"), ("211(b)(1)(D)", "II.C.7"),
    ("113(b)(2)(A)(iv)", "II.D.1"), ("113(b)(3)(A)(i)(I)", "II.D.2"), ("122(d)(10)", "II.D.3"),
    ("113(b)(3)(B)(iii)", "II.D.4"), ("122(d)(11)", "II.D.5"),
    ("122(a)(4), 122(d)(13)", "III.A"), ("34 CFR 76.104", "III.B"), ("Guide III.C", "III.C"),
    ("112", "IV"), ("113(b)", "V"),
]
GUIDE_KEYS = [key for key, _ in GUIDE]


def norm(text: str) -> str:
    return " ".join(str(text).split())


def _frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    return yaml.safe_load(parts[1]) or {} if len(parts) > 2 else {}


def full_text(text: str) -> str:
    """The `## Full text` section of a document, white space collapsed."""
    lines, keep = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            keep = line.strip() == "## Full text"
            continue
        if keep:
            lines.append(line)
    return norm(" ".join(lines))


def _documents(root: Path, state: str) -> dict[str, tuple[dict, str]]:
    """Every held document of the state that an answer or a `related` passage may name: its Perkins plan
    documents and its procedures. (Whether an answer is a perkins_plan is checked from the front matter.)"""
    docs = {}
    for folder in ("perkins-plans", "procedures"):
        for path in sorted((root / folder / state).glob("*.md")):
            raw = path.read_text()
            meta = _frontmatter(raw)
            docs[meta.get("id", path.stem)] = (meta, full_text(raw))
    return docs


def _plan_ids(root: Path, state: str) -> set[str]:
    """The ids of the state's documents in perkins-plans/ (whatever their front matter says)."""
    out = set()
    for path in sorted((root / "perkins-plans" / state).glob("*.md")):
        out.add(_frontmatter(path.read_text()).get("id", path.stem))
    return out


def _cited(cw: dict) -> set[str]:
    out = set()
    for item in cw.get("items") or []:
        for entry in (item.get("states") or {}).values():
            if isinstance(entry, dict):
                for ans in list(entry.get("answers") or []) + list(entry.get("related") or []):
                    out.add(ans.get("doc"))
    return out


def tracked(cw: dict, root: Path = None, states=None) -> dict[str, str]:
    """{document id: state} for every document whose text the crosswalk depends on: all plan documents of
    each state (a `none` can be undone by any of them, quoted or not) and every other document cited."""
    root = ROOT if root is None else root
    states = STATES if states is None else states
    cited, out = _cited(cw), {}
    for state in states:
        held = _documents(root, state)
        for doc_id in _plan_ids(root, state) | (cited & set(held)):
            out[doc_id] = state
    return out


def document_hashes(cw: dict, root: Path = None, states=None) -> dict[str, str]:
    """{document id: sha256 of its `## Full text`, white space collapsed}, for the tracked documents."""
    root = ROOT if root is None else root
    states = STATES if states is None else states
    held = {s: _documents(root, s) for s in states}
    return {doc_id: hashlib.sha256(held[state][doc_id][1].encode()).hexdigest()
            for doc_id, state in sorted(tracked(cw, root, states).items())}


def stamp_text(text: str, hashes: dict[str, str]) -> str:
    """The crosswalk text with its `documents:` block (the last block of the file) set to `hashes`."""
    body = re.split(r"(?m)^documents:.*\n(?:[ \t].*\n?)*", text)
    head = body[0] if body else text
    if head and not head.endswith("\n"):
        head += "\n"
    lines = "".join(f"  {doc_id}: {digest}\n" for doc_id, digest in sorted(hashes.items()))
    return head + "documents:\n" + lines


def _hash_problems(cw: dict, root: Path, states) -> list[str]:
    recorded = cw.get("documents") or {}
    errs = []
    now_all = document_hashes(cw, root, states)
    for doc_id, state in sorted(tracked(cw, root, states).items()):
        now = now_all[doc_id]
        if doc_id not in recorded:
            errs.append(f"documents: {doc_id} ({state}) has no recorded hash: re-review the {state} rows "
                        f"that cite or concern it, then run python3 src/check_crosswalk.py --stamp")
        elif recorded[doc_id] != now:
            errs.append(f"documents: the text of {doc_id} ({state}) has changed since the crosswalk was "
                        f"reviewed: re-review the {state} rows that cite or concern it (a new passage can "
                        f"turn a none or partial into an answer), then run python3 src/check_crosswalk.py --stamp")
    live = set(tracked(cw, root, states))
    for doc_id in sorted(set(recorded) - live):
        errs.append(f"documents: a hash is recorded for {doc_id}, which the crosswalk no longer tracks "
                    f"(run python3 src/check_crosswalk.py --stamp)")
    return errs


def _stubs(root: Path, state: str) -> set[str]:
    path = root / "_meta" / "sources" / f"{state}.yml"
    if not path.exists():
        return set()
    data = yaml.safe_load(path.read_text()) or {}
    return {e["id"] for e in data.get("sources") or [] if e.get("stub") is True}


def _positions(haystack: str, needle: str) -> list[int]:
    out, at = [], haystack.find(needle)
    while at != -1:
        out.append(at)
        at = haystack.find(needle, at + 1)
    return out


def _check_state(label, entry, state, docs, stubs):
    errs = []
    cov = entry.get("coverage")
    if cov not in COVERAGE:
        return [f"{label}: coverage {cov!r} is not one of {', '.join(COVERAGE)}"]
    answers = entry.get("answers") or []
    gap = entry.get("gap")
    if cov == "none" and answers:
        errs.append(f"{label}: coverage none but answers are listed")
    if cov in ("answered", "partial") and not answers:
        errs.append(f"{label}: coverage {cov} but no answers listed")
    if cov == "answered" and gap:
        errs.append(f"{label}: coverage answered but a gap is given")
    if cov in ("partial", "none"):
        if not isinstance(gap, dict) or gap.get("kind") not in GAP_KINDS or not norm(gap.get("text", "")):
            errs.append(f"{label}: coverage {cov} needs a gap with kind ({'/'.join(GAP_KINDS)}) and text")
        elif gap["kind"] == "stub" and gap.get("stub") not in stubs:
            errs.append(f"{label}: gap stub {gap.get('stub')!r} is not a stub of the {state} seed list")
    passages = [(f"{label} answer {n}", ans, True) for n, ans in enumerate(answers, 1)]
    for n, rel in enumerate(entry.get("related") or [], 1):
        passages.append((f"{label} related {n}", rel, False))
        if not norm(rel.get("why", "")):
            errs.append(f"{label} related {n}: no why (say what the passage is and why it is not an answer)")
    for a, ans, is_answer in passages:
        doc = ans.get("doc")
        if doc not in docs:
            others = f" (it is not one of the {state} perkins-plans or procedures documents)"
            errs.append(f"{a}: document id {doc!r} does not exist{others}")
            continue
        meta, text = docs[doc]
        if meta.get("jurisdiction") != state:
            errs.append(f"{a}: {doc} is not a {state} document (jurisdiction {meta.get('jurisdiction')!r})")
        elif is_answer and meta.get("doc_type") != "perkins_plan":
            errs.append(f"{a}: {doc} is not a {state} perkins_plan document (an answer must be the plan)")
        heading, quote = norm(ans.get("heading", "")), norm(ans.get("quote", ""))
        if not heading:
            errs.append(f"{a}: no heading")
        if not quote:
            errs.append(f"{a}: no quote")
        h_at = _positions(text, heading) if heading else []
        q_at = _positions(text, quote) if quote else []
        if heading and not h_at:
            errs.append(f"{a}: heading not found in {doc}: {heading!r}")
        if quote and not q_at:
            errs.append(f"{a}: quote not found in {doc}: {quote!r}")
        if h_at and q_at and not any(h <= q for h in h_at for q in q_at):
            errs.append(f"{a}: quote comes before the heading in {doc}: {quote!r}")
    return errs


def problems(cw: dict, root: Path = ROOT, expected_keys=None, states=None) -> list[str]:
    expected_keys = GUIDE_KEYS if expected_keys is None else expected_keys
    states = STATES if states is None else states
    errs = []
    seen: dict[str, int] = {}
    for item in cw.get("items") or []:
        seen[item.get("key")] = seen.get(item.get("key"), 0) + 1
    for key in expected_keys:
        if key not in seen:
            errs.append(f"Guide item {key!r} is missing from the crosswalk")
    for key, n in seen.items():
        if key not in expected_keys:
            errs.append(f"crosswalk row {key!r} is not a Guide item")
        elif n > 1:
            errs.append(f"Guide item {key!r} appears twice")
    if expected_keys is GUIDE_KEYS:
        numbers = dict(GUIDE)
        for item in cw.get("items") or []:
            if item.get("key") in numbers and item.get("guide") != numbers[item["key"]]:
                errs.append(f"item {item['key']!r}: guide number {item.get('guide')!r} is not {numbers[item['key']]!r}")
    docs = {s: _documents(root, s) for s in states}
    stubs = {s: _stubs(root, s) for s in states}
    for state, listed in (cw.get("stubs") or {}).items():
        for sid in listed or {}:
            if state not in stubs or sid not in stubs[state]:
                errs.append(f"stubs: {sid!r} is not a stub of the {state} seed list")
    for item in cw.get("items") or []:
        for state in states:
            label = f"item {item.get('key')!r} {state}"
            entry = (item.get("states") or {}).get(state)
            if not isinstance(entry, dict):
                errs.append(f"{label}: state missing from the row")
                continue
            errs += _check_state(label, entry, state, docs[state], stubs[state])
    errs += _hash_problems(cw, root, states)
    return errs


def summary(cw: dict) -> dict:
    """Per state, how many rows are answered, partial and none (a row that lacks the state is not counted)."""
    out = {}
    for state in cw.get("states") or []:
        counts = {k: 0 for k in COVERAGE}
        for item in cw.get("items") or []:
            entry = (item.get("states") or {}).get(state)
            if isinstance(entry, dict) and entry.get("coverage") in COVERAGE:
                counts[entry["coverage"]] += 1
        out[state] = counts
    return out


def coverage_problems(cw: dict) -> list[str]:
    declared = cw.get("coverage") or {}
    got = summary(cw)
    errs = []
    for state in sorted(set(declared) | set(got)):
        if declared.get(state) != got.get(state):
            errs.append(f"declared coverage counts for {state} ({declared.get(state)}) differ from the "
                        f"counts of the rows ({got.get(state)})")
    return errs


def check(cw: dict, root: Path = ROOT, expected_keys=None, states=None) -> list[str]:
    """Every problem of the crosswalk. The declared counts are compared only when the rows are sound, so a
    row that lacks a state is reported as that and not as a crash or a second, derived mismatch."""
    errs = problems(cw, root, expected_keys, states)
    return errs if errs else coverage_problems(cw)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="exit 1 and list every problem")
    ap.add_argument("--stamp", action="store_true",
                    help="record the hashes of the documents in the crosswalk (after re-reviewing the rows)")
    args = ap.parse_args(argv)
    text = CROSSWALK.read_text()
    cw = yaml.safe_load(text)
    if args.stamp:
        CROSSWALK.write_text(stamp_text(text, document_hashes(cw)))
        print("document hashes recorded in", CROSSWALK.relative_to(ROOT))
        return 0
    errs = check(cw)
    for e in errs:
        print(e)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
