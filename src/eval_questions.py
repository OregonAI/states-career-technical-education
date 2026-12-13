#!/usr/bin/env python3
"""The expected-documents check for the 24 analyst questions (issue #21), in the shape of
states-government-it's src/eval_questions.py (its PR #63).

  python3 src/eval_questions.py --check             # the gate: offline, keyword leg, no embedder
  python3 src/eval_questions.py --write-baseline    # record both keyword legs per cell (never by hand);
                                                    # refuses a cell that flips pass -> fail unless
                                                    # --accept-regressions is given
  python3 src/eval_questions.py --report [--json F] # keyword leg, and the hybrid leg when it can run

Inputs: `_meta/eval/questions.yml` (the 24 questions, verbatim from docs/research/05-analyst-questions.md,
with tags and level) and `_meta/eval/expected/<state>.yml` for the four pilot states (per question: the
hand-listed expected documents, each with a `where`, a one-line `why` and a verbatim `quote`; or a
`none_kind` and `none_reason` when the corpus holds nothing that answers it).

VALIDATION (a). Every question has an entry in every expected file; each entry has either documents or a
none_kind and none_reason; every id is a real, non-stub, non-watch document of that jurisdiction; every
quote appears in that document's `## Full text` with whitespace collapsed. `none_kind` is one of two claims
about the CORPUS, never about the state's law: `no-provision-in-held-documents` (the held documents of the
state hold nothing that answers) or `not-in-corpus` (the instrument that would answer is a stub, a watch
page or a left-out item of the seed list, cited in `seed`). A reason that says the state itself has no
provision, law or rule is refused. Both checks are heuristics: LAW_CLAIM is a narrow phrase match ("Washington
law is silent" passes it), and a `not-in-corpus` seed reference matches any substring over 12 characters of a left-out
item's text. The reviewer reads the reason; the check only catches the common slips.

RETRIEVAL (b). For each (state, question) with at least one expected document, the question text as typed is
run through CorpusFramework.compare (the code path the MCP `compare` tool uses) for that one jurisdiction.
The cell PASSES when an expected document is among the first CUTOFF hits. CUTOFF is 5, as in
states-government-it.

LEGS (c). `keyword` is the toolkit's BM25 leg alone. It runs with two queries, both reported and neither the
pilot's pass: `question` (the full question as typed; since toolkit v1.41.0 the keyword leg lists documents holding
every word first, then fills the limit with documents holding every non-function word, then some of them, so a
30-word question returns documents; before v1.41.0 it required every word and returned nothing in most cells) and
`heading` (the research note's own short title of the question, verbatim, a sensitivity figure). Misses are split
into "nothing returned" and "other documents returned": only the second
says anything about ranking. `hybrid` fuses BM25 with the semantic index
(an index in _meta/embeddings, never committed: copy the image's /embeddings there, and set
CORPUS_EMBEDDINGS_DIR and CORPUS_SEMANTIC_ENCODER_URL to the static encoder that serves the model corpus.yml names)
and needs that encoder to answer; it is never part of the gate. The image builds its own index (Dockerfile, #130).

THE GATE fails when an expected file is invalid, when the baseline is out of date with the questions or the
expected document ids, or when a cell that passes in `_meta/eval/baseline.json` (either keyword leg) no longer
passes. `--write-baseline` applies the same test to the old baseline and the new run and exits 1 on a flip,
unless `--accept-regressions` is given. It does
not fail because the pass rate is low: the rate is recorded, and that is the result (the same known-failing
baseline states-government-it uses).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CUTOFF = 5
SEMANTIC_MODULE = "corpus_toolkit.semantic.search"
EVAL = Path("_meta") / "eval"
LEGS = {"question": "full question", "heading": "short headings"}
HEADINGS_KEY = "headings_leg"      # in baseline.json; the full-question leg stays at the top level
NONE_KINDS = ("no-provision-in-held-documents", "not-in-corpus")
# A reason is a statement about the corpus. These say the state's law is silent, which the corpus cannot show.
LAW_CLAIM = re.compile(
    r"\b(?:oregon|washington|wisconsin|minnesota|the state|this state)\b[^.;]{0,40}?"
    r"\b(?:has no|have no|holds no|does not (?:regulate|have|provide|address|require)|no (?:law|statute|rule|provision) "
    r"(?:in|on|for|exists))\b", re.I)


def _load_yaml(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _collapse(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def load_questions(root: Path) -> dict[int, str]:
    data = _load_yaml(root / EVAL / "questions.yml")
    return {int(q["number"]): str(q["text"]) for q in data["questions"]}


def load_headings(root: Path) -> dict[int, str]:
    """The note's short title of each question, the query of the second keyword leg."""
    data = _load_yaml(root / EVAL / "questions.yml")
    return {int(q["number"]): str(q.get("heading") or "") for q in data["questions"]}


def load_expected(root: Path) -> dict[str, dict[int, dict]]:
    """{state: {question number: entry}} from `_meta/eval/expected/*.yml`, the state being the file's
    `jurisdiction`."""
    out: dict[str, dict[int, dict]] = {}
    for path in sorted((root / EVAL / "expected").glob("*.yml")):
        data = _load_yaml(path)
        out[str(data.get("jurisdiction") or path.stem)] = {
            int(q["number"]): q for q in data.get("questions") or []}
    return out


def _content_roots(root: Path) -> list[str]:
    cfg = _load_yaml(root / "_meta" / "corpus.yml")
    return [r["path"] for r in cfg["content_roots"]]


def _documents(root: Path, state: str) -> dict[str, dict]:
    """{id: {"mode": content_mode, "text": the `## Full text` section, whitespace collapsed}}."""
    docs: dict[str, dict] = {}
    for folder in _content_roots(root):
        for path in sorted((root / folder / state).rglob("*.md")):
            raw = path.read_text(encoding="utf-8")
            if not raw.startswith("---\n"):
                continue
            head, _, body = raw[4:].partition("\n---\n")
            fm = yaml.safe_load(head) or {}
            if not fm.get("id"):
                continue
            full = body.partition("\n## Full text\n")[2].partition("\n## Curator notes\n")[0]
            docs[str(fm["id"])] = {"mode": fm.get("content_mode"), "text": _collapse(full)}
    return docs


def _seed(root: Path, state: str) -> dict:
    """The state's seed file: ids that are stubs, ids that are watch pages, and the left-out items' text."""
    path = root / "_meta" / "sources" / f"{state}.yml"
    data = (_load_yaml(path) or {}) if path.exists() else {}
    entries = data.get("sources") or []
    return {"stubs": {str(e["id"]) for e in entries if e.get("stub") is True},
            "watch": {str(e["id"]) for e in entries if e.get("watch_only") is True},
            "left_out": [_collapse(str(x.get("text") if isinstance(x, dict) else x))
                         for x in data.get("left_out") or []]}


def _validate_none(state: str, n: int, entry: dict, seed: dict) -> list[str]:
    errors: list[str] = []
    kind = str(entry.get("none_kind") or "").strip()
    reason = str(entry.get("none_reason") or "").strip()
    where = f"{state}: question {n}"
    if not reason:
        errors.append(f"{where}: no expected documents and no none_reason")
    if kind not in NONE_KINDS:
        errors.append(f"{where}: none_kind must be one of {', '.join(NONE_KINDS)}, not {kind!r}")
    if LAW_CLAIM.search(reason):
        errors.append(f"{where}: none_reason makes a claim about the state's law; say what the corpus holds")
    if kind == "not-in-corpus":
        refs = [str(r) for r in entry.get("seed") or []]
        if not refs:
            errors.append(f"{where}: not-in-corpus must cite the seed entry in `seed`")
        for ref in refs:
            known = ref in seed["stubs"] or ref in seed["watch"] or (
                len(ref) > 12 and any(_collapse(ref).lower() in item.lower() for item in seed["left_out"]))
            if not known:
                errors.append(f"{where}: seed {ref!r} is not a stub, a watch page or a left-out item of the "
                              f"{state} seed list")
    return errors


def validate(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    try:
        questions = load_questions(root)
        expected = load_expected(root)
    except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError) as e:
        return [f"cannot read the questions or expected files: {type(e).__name__}: {e}"]
    if not questions:
        return ["_meta/eval/questions.yml holds no questions"]
    for n, h in sorted(load_headings(root).items()):
        if not h.strip():
            errors.append(f"questions.yml: question {n} has no heading")
    if not expected:
        return ["_meta/eval/expected/ holds no expected files"]
    for state, entries in expected.items():
        docs, seed = _documents(root, state), _seed(root, state)
        for n in sorted(set(entries) - set(questions)):
            errors.append(f"{state}: question {n} is not one of the questions in questions.yml")
        for n in sorted(questions):
            entry = entries.get(n)
            if entry is None:
                errors.append(f"{state}: question {n} has no entry")
                continue
            listed = entry.get("expected") or []
            has_none = bool(str(entry.get("none_reason") or "").strip())
            if listed and (has_none or entry.get("none_kind")):
                errors.append(f"{state}: question {n} has both expected documents and a none_reason")
            if not listed:
                errors.extend(_validate_none(state, n, entry, seed))
            for item in listed:
                doc_id, quote = str(item.get("id") or ""), _collapse(str(item.get("quote") or ""))
                where = f"{state}: question {n}, {doc_id or '(no id)'}"
                if doc_id in seed["stubs"] or (doc_id in docs and docs[doc_id]["mode"] == "stub"):
                    errors.append(f"{where}: is a stub, which holds no text")
                    continue
                if doc_id in seed["watch"]:
                    errors.append(f"{where}: is a watch page (an index), which holds no document")
                    continue
                if doc_id not in docs:
                    other = [s for s in expected if s != state and doc_id in _documents(root, s)]
                    errors.append(f"{where}: unknown id for {state}"
                                  + (f" (it is a {other[0]} document)" if other else ""))
                    continue
                for field in ("why", "where"):
                    if not str(item.get(field) or "").strip():
                        errors.append(f"{where}: no {field}")
                if not quote:
                    errors.append(f"{where}: no quote")
                elif quote not in docs[doc_id]["text"]:
                    errors.append(f"{where}: quote not found verbatim in the document's full text: {quote[:80]!r}")
    return errors


def _framework(root: Path, semantic: bool):
    from corpus_toolkit import config as config_mod
    from corpus_toolkit.mcp.framework import CorpusFramework
    cfg = config_mod.load(root / "_meta" / "corpus.yml")
    cfg.semantic_search_module = SEMANTIC_MODULE if semantic else None
    return CorpusFramework(cfg)


def _summary(cells: dict) -> dict:
    per_state: dict = {}
    per_question: dict = {}
    for state, qs in cells.items():
        for n, cell in qs.items():
            for bucket, key in ((per_state, state), (per_question, n)):
                b = bucket.setdefault(key, {"passed": 0, "cells": 0})
                b["cells"] += 1
                b["passed"] += bool(cell["passed"])
    overall = {"passed": sum(v["passed"] for v in per_state.values()),
               "cells": sum(v["cells"] for v in per_state.values())}
    per_question = {k: per_question[k] for k in sorted(per_question, key=int)}
    return {"overall": overall, "per_state": per_state, "per_question": per_question}


def _split(cells: dict) -> dict:
    """Hits, misses that returned nothing, and misses that returned other documents."""
    out = {"hit": 0, "nothing_returned": 0, "other_returned": 0}
    for qs in cells.values():
        for cell in qs.values():
            out["hit" if cell["passed"] else "nothing_returned" if not cell["top"] else "other_returned"] += 1
    return out


def run_leg(root: Path = ROOT, mode: str = "keyword", cutoff: int = CUTOFF, query: str = "question") -> dict:
    """Run one leg. `cells` holds a pass/fail per (state, question) with expected documents; `tops` holds the
    top ids for every (state, question), expected or not. `query` is `question` (the full text as typed) or
    `heading` (the note's short title)."""
    if query not in LEGS:
        raise ValueError(f"query must be one of {', '.join(LEGS)}")
    base = {"mode": mode, "cutoff": cutoff, "query": query}
    if mode == "hybrid":
        if not (root / "_meta" / "embeddings" / "meta.json").exists():
            return {**base, "available": False, "reason": "no _meta/embeddings (the semantic index is not built)"}
        fw = _framework(root, True)
        if not (fw._semantic and fw._semantic.available()):
            return {**base, "available": False, "reason": "the embeddings could not be loaded (see stderr; "
                    "check the encoder URL, the embeddings folder and the model pin in _meta/corpus.yml)"}
    else:
        fw = _framework(root, False)
    questions = load_questions(root) if query == "question" else load_headings(root)
    expected = load_expected(root)
    cells: dict = {}
    tops: dict = {}
    for state, entries in expected.items():
        cells[state], tops[state] = {}, {}
        for n in sorted(questions):
            res = fw.compare(questions[n], [state], limit_per_jurisdiction=cutoff, mode=mode)
            if "error" in res:
                raise RuntimeError(res["error"])
            top = [h["id"] for h in res["groups"][0]["hits"]][:cutoff]
            tops[state][str(n)] = top
            ids = [i["id"] for i in (entries.get(n) or {}).get("expected") or []]
            if ids:
                cells[state][str(n)] = {"passed": any(t in ids for t in top), "top": top, "expected": ids}
    return {**base, "available": True, "cells": cells, "tops": tops, "split": _split(cells), **_summary(cells)}


def _fingerprint(root: Path) -> str:
    """Hash of what decides the cells: the question texts and the expected ids per cell. A changed quote does
    not change it (the quote is validated, not run)."""
    expected = load_expected(root)
    payload = {"questions": {str(n): t for n, t in sorted(load_questions(root).items())},
               "headings": {str(n): t for n, t in sorted(load_headings(root).items())},
               "expected": {s: {str(n): sorted(i["id"] for i in e.get("expected") or [])
                                for n, e in sorted(es.items())} for s, es in sorted(expected.items())}}
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def _leg_record(res: dict) -> dict:
    return {"query": res["query"], "overall": res["overall"], "per_state": res["per_state"],
            "split": res["split"], "cells": res["cells"]}


def build_baseline(root: Path = ROOT) -> dict:
    res = run_leg(root, "keyword", CUTOFF, "question")
    heads = run_leg(root, "keyword", CUTOFF, "heading")
    return {"mode": "keyword", "cutoff": CUTOFF,
            "query": "question: the question text as typed, one jurisdiction at a time",
            "expected_fingerprint": _fingerprint(root), "overall": res["overall"],
            "per_state": res["per_state"], "split": res["split"], "cells": res["cells"],
            HEADINGS_KEY: {**_leg_record(heads), "query": "heading"}}


def regressions(old_cells: dict, now_cells: dict, query: str, how: str) -> list[str]:
    """Cells that pass in `old_cells` and do not pass in `now_cells`."""
    out = []
    for state, qs in old_cells.items():
        for n, was in qs.items():
            now = now_cells.get(state, {}).get(n)
            if was["passed"] and not (now and now["passed"]):
                out.append(f"regression ({LEGS[query]} leg): {state} question {n} passed {how} and no longer "
                           f"does (expected {was['expected']}, top now {now['top'] if now else None})")
    return out


def baseline_regressions(old: dict, new: dict) -> list[str]:
    out = regressions(old.get("cells", {}), new["cells"], "question", "in the old baseline")
    if HEADINGS_KEY in old:
        out += regressions(old[HEADINGS_KEY]["cells"], new[HEADINGS_KEY]["cells"], "heading",
                           "in the old baseline")
    return out


def check(root: Path = ROOT) -> tuple[list[str], dict]:
    errors = validate(root)
    if errors:
        return errors, {}
    path = root / EVAL / "baseline.json"
    if not path.exists():
        return [f"{EVAL / 'baseline.json'} is missing: run python3 src/eval_questions.py --write-baseline"], {}
    base = json.loads(path.read_text(encoding="utf-8"))
    if (base.get("cutoff") != CUTOFF or base.get("expected_fingerprint") != _fingerprint(root)
            or HEADINGS_KEY not in base):
        return ["the baseline is out of date with the questions or the expected files: "
                "run python3 src/eval_questions.py --write-baseline and commit it"], {}
    res = run_leg(root, "keyword", CUTOFF, "question")
    heads = run_leg(root, "keyword", CUTOFF, "heading")
    errors += regressions(base["cells"], res["cells"], "question", "in the baseline")
    errors += regressions(base[HEADINGS_KEY]["cells"], heads["cells"], "heading", "in the baseline")
    return errors, {**res, "headings_result": heads}


def _fmt(r: dict) -> str:
    return f"{r['passed']}/{r['cells']}"


def _print_leg(res: dict) -> None:
    label = LEGS.get(res.get("query", "question"), "full question")
    print(f"== {res['mode']} leg, {label} query, cut-off {res['cutoff']}")
    if not res["available"]:
        print(f"   not run: {res['reason']}")
        return
    sp = res["split"]
    print(f"   overall {_fmt(res['overall'])}: {sp['hit']} hit, {sp['nothing_returned']} nothing returned, "
          f"{sp['other_returned']} other documents returned")
    for s, v in res["per_state"].items():
        print(f"   {s}: {_fmt(v)}")
    print("   per question: " + ", ".join(f"{n}={_fmt(v)}" for n, v in res["per_question"].items()))


def _print_legs(res: dict) -> None:
    _print_leg(res)
    _print_leg(res["headings_result"])
    print("== neither keyword leg is the pilot's pass. The hybrid leg the issue asks for is not gated "
          "(it needs the image-built index and the shared encoder; run --report); spec Done item 1 is the owner's call.")


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true", help="the gate: offline, keyword leg only")
    g.add_argument("--write-baseline", action="store_true", help="record the keyword leg per cell")
    g.add_argument("--report", action="store_true", help="keyword leg, and the hybrid leg when it can run")
    ap.add_argument("--accept-regressions", action="store_true",
                    help="with --write-baseline: record cells that passed in the old baseline and now fail")
    ap.add_argument("--json", metavar="FILE", help="with --report: write both legs in full")
    args = ap.parse_args(argv)

    if args.check:
        errors, res = check(root)
        for e in errors:
            print(f"FAIL: {e}")
        if res:
            _print_legs(res)
        return 1 if errors else 0
    if args.write_baseline:
        errors = validate(root)
        if errors:
            for e in errors:
                print(f"FAIL: {e}")
            return 1
        base = build_baseline(root)
        old_path = root / EVAL / "baseline.json"
        if old_path.exists() and not args.accept_regressions:
            flips = baseline_regressions(json.loads(old_path.read_text(encoding="utf-8")), base)
            if flips:
                for f in flips:
                    print(f"FAIL: {f}")
                print("FAIL: the baseline was not written. Re-run with --accept-regressions only if each flip is "
                      "a change you mean to record.")
                return 1
        (root / EVAL / "baseline.json").write_text(json.dumps(base, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {EVAL / 'baseline.json'}: keyword legs: full question {_fmt(base['overall'])}, "
              f"short headings {_fmt(base[HEADINGS_KEY]['overall'])}")
        return 0
    errors = validate(root)
    for e in errors:
        print(f"FAIL: {e}")
    if errors:
        return 1
    legs = {"keyword": run_leg(root, "keyword", CUTOFF, "question"),
            "keyword_headings": run_leg(root, "keyword", CUTOFF, "heading"),
            "hybrid": run_leg(root, "hybrid", CUTOFF, "question")}
    for leg in legs.values():
        _print_leg(leg)
    print("== neither keyword leg is the pilot's pass; the hybrid leg is the one the issue asks for.")
    if args.json:
        Path(args.json).write_text(json.dumps(legs, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
