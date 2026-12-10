#!/usr/bin/env python3
"""Check the seed list (_meta/sources/<state>.yml, one file per state) against the domain pack
(_meta/domain.yml).

  python3 src/check_seed_list.py --check     # exit 1 and list every problem

The states are the files in the seed directory (domain.yml does not list them). The directory may
hold no state file yet (the scaffold has zero documents); a missing directory fails. A state file
holds only that state's entries and a non-empty `left_out` record (a list of `text:` items: what
was found on an official page and not seeded, and why). An instrument's url may not be both seeded
and left out, and left-out prose may not begin a line with `id:` or `sha256:` (corpus-toolkit
edits those lines by regex when it records a baseline). The url of a seeded entry that carries a
`slice` (one section of a page or file that holds many) is exempt: a left-out section of the same page
may print it whole. On such a page the check cannot tell one section from another, so a section both
seeded and left out is caught at review, not here.

Rules: a key written twice anywhere in the file (e.g. two `sources:` blocks) fails; every entry has the required fields, non-empty; `doc_type` and
`tags` take only values from domain.yml, and a document (not a watched index page) carries at least one
`level-*` tag (docs/spec.md, Corpus rules 1), a perkins_plan all of them (spec, Levels); `format` is declared from a known set; ids and
urls are unique, an id starts with its state's code (`<code>-` or `watch-<code>-`, #80), except that stubs may share one (ED's Perkins portal); a stub carries `stub_reason` and `issuing_body`; `stub` and `watch_only` are true booleans
and never both. A state file with no entries fails.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = ("id", "url", "format", "citation", "title", "doc_type", "jurisdiction", "tags",
            "why_relevant")
# A state file is named for its jurisdiction (`oregon.yml`); every id in it starts with the USPS code,
# `<code>-` or, for a watched index page, `watch-<code>-`, so states built in parallel cannot collide
# (#80). The table holds every state, DC and the territories so a new state's PR edits no shared file.
STATE_CODES = {
    "alabama": "al", "alaska": "ak", "arizona": "az", "arkansas": "ar", "california": "ca",
    "colorado": "co", "connecticut": "ct", "delaware": "de", "florida": "fl", "georgia": "ga",
    "hawaii": "hi", "idaho": "id", "illinois": "il", "indiana": "in", "iowa": "ia", "kansas": "ks",
    "kentucky": "ky", "louisiana": "la", "maine": "me", "maryland": "md", "massachusetts": "ma",
    "michigan": "mi", "minnesota": "mn", "mississippi": "ms", "missouri": "mo", "montana": "mt",
    "nebraska": "ne", "nevada": "nv", "new-hampshire": "nh", "new-jersey": "nj", "new-mexico": "nm",
    "new-york": "ny", "north-carolina": "nc", "north-dakota": "nd", "ohio": "oh", "oklahoma": "ok",
    "oregon": "or", "pennsylvania": "pa", "rhode-island": "ri", "south-carolina": "sc",
    "south-dakota": "sd", "tennessee": "tn", "texas": "tx", "utah": "ut", "vermont": "vt",
    "virginia": "va", "washington": "wa", "west-virginia": "wv", "wisconsin": "wi", "wyoming": "wy",
    "district-of-columbia": "dc", "puerto-rico": "pr", "guam": "gu", "american-samoa": "as",
    "northern-mariana-islands": "mp", "us-virgin-islands": "vi",
}
FORMATS = {"html", "pdf", "doc", "docx", "xlsx", "json", "xml", "txt"}


class DuplicateKeyError(ValueError):
    """A mapping key written twice. PyYAML keeps the last one silently, which drops every
    entry under an earlier `sources:` block while the check still passes."""


class _UniqueKeyLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        seen = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=True)
            if key in seen:
                raise DuplicateKeyError(
                    f"duplicate key {key!r} at line {key_node.start_mark.line + 1}")
            seen.add(key)
        return super().construct_mapping(node, deep)


def load_yaml_text(text: str):
    """yaml.safe_load, except that a duplicate mapping key at any level raises."""
    return yaml.load(text, Loader=_UniqueKeyLoader)  # noqa: S506 -- SafeLoader subclass


def _blank(v) -> bool:
    return v is None or (isinstance(v, (str, list)) and not (v.strip() if isinstance(v, str) else v))


def check(manifest: dict, domain: dict) -> list[str]:
    sources = (manifest or {}).get("sources") or []
    types = set(domain["instrument_types"])
    tags = set(domain["tags"])
    errors: list[str] = []
    ids: set = set()
    urls: set = set()   # (url, slice) pairs
    stub_urls: set = set()  # urls held only by unsliced stubs so far
    doc_urls: set = set()   # urls held by any other entry
    for i, e in enumerate(sources):
        if not isinstance(e, dict):
            errors.append(f"entry #{i}: not a mapping")
            continue
        eid = e.get("id") or f"#{i}"
        bad = lambda msg: errors.append(f"{eid}: {msg}")  # noqa: E731
        for f in REQUIRED:
            if _blank(e.get(f)):
                bad(f"missing or empty required field {f}")
        if e.get("id") in ids:
            bad("duplicate id")
        ids.add(e.get("id"))
        # Several documents may be slices of one source file (a Colorado title file): the unit
        # that must be unique is the url plus the slice, and a url shared with an unsliced entry
        # is still a duplicate.
        # Stubs may share a url with each other and nothing else: a stub has no document, so two
        # stubs cannot put one instrument in the corpus twice. Every state stubs ED's Perkins Web
        # Portal (one log-in page for every state's cover page, assurances and budget) at one url.
        sl = e.get("slice")
        key = (e.get("url"), tuple(sorted(sl.items())) if isinstance(sl, dict) else None)
        is_stub = e.get("stub") is True and key[1] is None
        if not (is_stub and e.get("url") in stub_urls and e.get("url") not in doc_urls) and (
                key in urls or (e.get("url"), None) in urls or (key[1] is None and any(
                    u == e.get("url") for u, _ in urls))):
            bad("duplicate url")
        urls.add(key)
        (stub_urls if is_stub else doc_urls).add(e.get("url"))
        if "slice" in e and e["slice"] is not None:
            # a section range of one file (a title PDF, a chapter page): the printed number of the first
            # section and of the section whose heading ends the slice (that section is not in it); a state's
            # to_text hook cuts it, and the ingester refuses a state whose hook does not (src/states).
            # Any other shape is that state's own and arrives with its hook and this check, test-first.
            if not (isinstance(sl, dict) and set(sl) == {"section_start", "section_end_before"}
                    and all(isinstance(v, str) and v for v in sl.values())):
                bad("slice must be a mapping with section_start and section_end_before, both non-empty strings")
        url = e.get("url")
        if isinstance(url, str) and not url.startswith(("http://", "https://")):
            bad(f"url is not http(s): {url}")
        if e.get("format") and e["format"] not in FORMATS:
            bad(f"format {e['format']!r} not one of {sorted(FORMATS)}")
        if e.get("doc_type") and e["doc_type"] not in types:
            bad(f"doc_type {e['doc_type']!r} not in domain.yml instrument_types")
        t = e.get("tags")
        if isinstance(t, list):
            for x in t:
                if x not in tags:
                    bad(f"tags: {x!r} not in domain.yml tags")
            if not e.get("watch_only") and not any(isinstance(x, str) and x.startswith("level-") for x in t):
                bad("tags: a document carries at least one level-* tag")
            if e.get("doc_type") == "perkins_plan" and not e.get("watch_only"):
                for lv in sorted(x for x in tags if x.startswith("level-") and x not in t):
                    bad(f"tags: a perkins_plan carries every level (spec, Levels); {lv} is missing")
        elif t is not None:
            bad("tags must be a list")
        for flag in ("stub", "watch_only"):
            if flag in e and e[flag] is not True:
                bad(f"{flag} must be true when present (omit it otherwise)")
        if e.get("stub") is True and _blank(e.get("stub_reason")):
            bad("stub: true requires stub_reason")
        if e.get("stub") is True and _blank(e.get("issuing_body")):
            bad("stub: true requires issuing_body (a stub is title, issuer, citation, link, reason)")
        if e.get("stub") is True and e.get("watch_only") is True:
            bad("stub and watch_only are exclusive")
    return errors


# Seeded addresses are not parsed out of prose: the seed files print them with spaces in the path
# (Arkansas, South Carolina) or the query string (Illinois), with parentheses (Louisiana, Tennessee, Ohio)
# and, once, a final full stop (Pennsylvania), so no pattern can tell where an address in prose ends.
# Instead each seeded url is looked for as written. It counts as printed whole when what follows it is the
# end of the text, whitespace, one of ) ' " , ; >, or a `.` or `:` then one of those. Anything else
# (`/`, `?`, `#`, `&`, `%`, a letter or any further path character) makes it a longer, different address.
_END = r"""(?=$|[\s)'",;>]|[.:](?:$|[\s)'",;>]))"""
_TOOLKIT_KEY = re.compile(r"^[ \t]*(?:-[ \t]+)?(id|sha256):")


def check_left_out(name: str, left_out, seeded_urls: set) -> list[str]:
    """The left-out record of one state file: a non-empty list of `{text: <non-empty string>}`."""
    if not isinstance(left_out, list) or not left_out:
        return [f"{name}: left_out is missing or empty: record what was found and left out, with the reason"]
    errors: list[str] = []
    for i, item in enumerate(left_out):
        text = item.get("text") if isinstance(item, dict) else None
        if not isinstance(text, str) or not text.strip():
            errors.append(f"{name}: left_out item #{i} must be a mapping with a non-empty text")
            continue
        for line in text.splitlines():
            if _TOOLKIT_KEY.match(line):
                errors.append(f"{name}: left_out item #{i} has a line starting {line.strip()[:30]!r}: "
                              f"the toolkit's baseline editor reads lines beginning id: or sha256: as an "
                              f"entry's keys; reword it")
        for url in sorted(u for u in seeded_urls if isinstance(u, str) and re.search(re.escape(u) + _END, text)):
            errors.append(f"{name}: {url} is seeded and also left out (left_out item #{i})")
    return errors


def check_id_prefixes(f: Path, entries: list) -> list[str]:
    """Every id in state file `f` starts `<code>-` or `watch-<code>-` (the code is a whole token: `in-`
    is not met by `indiana-...` or `info-...`)."""
    code = STATE_CODES.get(f.stem)
    if code is None:
        return [f"{f.name}: no state code is registered for {f.stem!r} in STATE_CODES, so its id prefix "
                f"cannot be checked: add it to src/check_seed_list.py"]
    ok = (f"{code}-", f"watch-{code}-")
    return [f"{f.name}: id {e['id']!r} must start with the state prefix {ok[0]!r} or {ok[1]!r}"
            for e in entries if isinstance(e, dict) and isinstance(e.get("id"), str)
            and not e["id"].startswith(ok)]


def check_seed_dir(seed_dir, domain: dict) -> tuple[dict, list[str]]:
    """(the combined manifest `{"sources": [...]}`, problems) for a directory of per-state seed files."""
    seed_dir = Path(seed_dir)
    if not seed_dir.is_dir():
        return {"sources": []}, [f"{seed_dir} is not a directory: the seed directory must exist (empty is fine)"]
    files = sorted(seed_dir.glob("*.yml"))
    errors: list[str] = []
    sources: list = []
    left: list[tuple[Path, list, object]] = []
    for f in files:
        try:
            doc = load_yaml_text(f.read_text()) or {}
        except (DuplicateKeyError, yaml.YAMLError) as e:
            errors.append(f"{f.name}: cannot be loaded: {e}")
            continue
        entries = doc.get("sources") or []
        if not entries:
            errors.append(f"{f.name}: no entries in sources")
        for e in entries:
            if isinstance(e, dict) and e.get("jurisdiction") != f.stem:
                errors.append(f"{f.name}: entry {e.get('id')!r} has jurisdiction {e.get('jurisdiction')!r}: "
                              f"a state file holds only {f.stem!r} entries")
        errors += check_id_prefixes(f, entries)
        sources += entries
        left.append((f, entries, doc.get("left_out")))
    errors += check({"sources": sources}, domain)
    for f, entries, left_out in left:
        # an index page to watch may be cited in the left-out prose ("watched below"): it is not an instrument
        # and a page cut into slices may be printed whole by a sibling section that was left out (#110)
        urls = {e.get("url") for e in entries if isinstance(e, dict) and not e.get("watch_only")}
        urls -= {e.get("url") for e in entries if isinstance(e, dict) and e.get("slice")}
        errors += check_left_out(f.name, left_out, urls)
    return {"sources": sources}, errors


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="the default; accepted for gates")
    ap.add_argument("--seed-dir", default=str(ROOT / "_meta" / "sources"))
    ap.add_argument("--domain", default=str(ROOT / "_meta" / "domain.yml"))
    a = ap.parse_args()
    try:
        domain = load_yaml_text(Path(a.domain).read_text())
    except (DuplicateKeyError, yaml.YAMLError) as e:
        print(f"seed list cannot be loaded: {e}")
        return 1
    manifest, errors = check_seed_dir(a.seed_dir, domain)
    for m in errors:
        print(m)
    if errors:
        print(f"{len(errors)} seed-list problem(s)")
        return 1
    print(f"seed list ok: {len(manifest['sources'])} entries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
