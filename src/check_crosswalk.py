#!/usr/bin/env python3
"""Check the Perkins plan crosswalk (_meta/perkins-crosswalk.yml) against the documents it points at.

  python3 src/check_crosswalk.py --check     # exit 1 and list every problem

The crosswalk has one row per Plan Guide item (keyed by its Perkins V citation) and, per pilot state,
whether that state's held plan answers it (`answered`, `partial` or `none`), and where: the document
id, the heading and a short quote of the passage. `problems()` keeps the file tied to the text:

- the rows are exactly the expected Guide items, each once, and every state is in every row;
- every document id exists, is a perkins_plan, and belongs to the state it is listed under;
- every heading and every quote is found in that document's `## Full text` (white space collapsed),
  and the quote comes at or after a place where the heading is printed;
- a `related` passage (one that looks like an answer, or points at one held elsewhere, and is not) is
  checked the same way and says why;
- `answered` carries answers and no gap; `partial` carries answers and a gap saying what is missing;
  `none` carries a gap and no answers; a gap is either `no-passage` (the plan has no such passage) or
  `stub` (the part that would hold it is a stub of that state's seed list, named by id).

Nothing here reads the federal Plan Guide: the repo holds none. The item list comes from
docs/research/07-plan-structure.md section 1.1.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CROSSWALK = ROOT / "_meta" / "perkins-crosswalk.yml"
STATES = ["oregon", "washington", "wisconsin", "minnesota"]
COVERAGE = ("answered", "partial", "none")
GAP_KINDS = ("no-passage", "stub")

# The Perkins V citation of each Plan Guide item, in the Guide's order (note 07, section 1.1). III.B
# and III.C print no statutory citation, so they are keyed by their Guide number.
GUIDE_KEYS = [
    "3(18)", "122(c)", "122(e)", "122(d)(14)", "122(d)(1)", "122(d)(2)", "122(d)(3)", "122(d)(7)",
    "122(d)(4)(A)", "122(d)(4)(B)", "122(d)(4)(C)", "122(d)(4)(D)", "122(d)(12)", "134(b)", "134(c)",
    "135(b)", "122(d)(9)", "122(d)(6)", "122(d)(5)", "122(d)(8)", "131(a)(3)", "131(b)", "132(b)",
    "112(c)", "211(b)(1)(D)", "113(b)(2)(A)(iv)", "113(b)(3)(A)(i)(I)", "122(d)(10)",
    "113(b)(3)(B)(iii)", "122(d)(11)", "122(a)(4), 122(d)(13)", "Guide III.B", "Guide III.C", "112",
    "113(b)",
]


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
    docs = {}
    for path in sorted((root / "perkins-plans" / state).glob("*.md")):
        raw = path.read_text()
        meta = _frontmatter(raw)
        docs[meta.get("id", path.stem)] = (meta, full_text(raw))
    return docs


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
    passages = [(f"{label} answer {n}", ans) for n, ans in enumerate(answers, 1)]
    for n, rel in enumerate(entry.get("related") or [], 1):
        passages.append((f"{label} related {n}", rel))
        if not norm(rel.get("why", "")):
            errs.append(f"{label} related {n}: no why (say what the passage is and why it is not an answer)")
    for a, ans in passages:
        doc = ans.get("doc")
        if doc not in docs:
            others = f" (it is not one of the {state} perkins-plans documents)"
            errs.append(f"{a}: document id {doc!r} does not exist{others}")
            continue
        meta, text = docs[doc]
        if meta.get("jurisdiction") != state or meta.get("doc_type") != "perkins_plan":
            errs.append(f"{a}: {doc} is not a {state} perkins_plan document")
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
    return errs


def summary(cw: dict) -> dict:
    """Per state, how many rows are answered, partial and none."""
    out = {}
    for state in cw.get("states") or []:
        counts = {k: 0 for k in COVERAGE}
        for item in cw.get("items") or []:
            counts[item["states"][state]["coverage"]] += 1
        out[state] = counts
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="exit 1 and list every problem")
    ap.parse_args(argv)
    cw = yaml.safe_load(CROSSWALK.read_text())
    errs = problems(cw)
    if cw.get("coverage") != summary(cw):
        errs.append("declared coverage counts differ from the counts of the rows")
    for e in errs:
        print(e)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
