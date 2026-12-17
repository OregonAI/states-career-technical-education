"""Reader of the Open Law library XML that Maryland's Division of State Documents and the Council of the District of
Columbia publish as their bulk downloads (`law-xml-codified` repositories: one file per COMAR chapter or executive-order
year, one file per D.C. Code section). A section or regulation number goes in; the section's legal text comes out, every
word in document order, one line per paragraph with its numbering first. Shared by `src/states/maryland.py` and
`src/states/district-of-columbia.py`.

What it writes that is not literal file text, each a rule of the markup and nothing else:
  * a paragraph's line is its `num`, a space, then its `text`. A paragraph with no text of its own (only a number and
    sub-paragraphs) hands its number to the first line below it, joined with no space: `(e)(1) The money ...`.
  * the whitespace inside a text is squashed to single spaces (the files wrap and indent).
  * an amendment the file records only as attributes of an empty History annotation is written from them, as the file
    has them: `<prefix> <eff>, <doc>, <path>`. The volume and page of its register cite are not in the file and are not
    supplied.

An element or an annotation type the reader has no ruling for raises `ValueError`: nothing is dropped silently.
Annotations the corpus has always left out (editors' notes, cross references, effect of amendments, temporary and
emergency legislation, section references, short titles, applicability) are named in `LEFT_OUT`; History and Authority
annotations are returned (`Section.annotations`), except those the file marks `display="false"`.
"""
from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import NamedTuple

INLINE = frozenset({"cite", "u", "strong"})       # markup inside a text: its words are the text's
SHOWN = frozenset({"History", "Authority"})
LEFT_OUT = frozenset({"Applicability", "Cross References", "Editor's Notes", "Effect of Amendments",
                      "Emergency Legislation", "Section References", "Short Title", "Temporary Legislation"})


class Annotation(NamedTuple):
    kind: str
    subtype: str
    text: str


class Section(NamedTuple):
    container: str            # the chapter or year the section sits in ("Chapter 02 ...", "Executive Orders 2023"), or ""
    prefix: str               # "Regulation", "Executive Order", or ""
    number: str
    heading: str
    lines: list
    annotations: list


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _squash(s: str) -> str:
    return " ".join(s.split())


def _text(el) -> str:
    """The words of a `text` element, with its inline markup's words in place."""
    parts = [el.text or ""]
    for child in el:
        name = _local(child.tag)
        if name not in INLINE:
            raise ValueError(f"element <{name}> inside a text is not one the reader knows")
        parts.append(_text(child))
        parts.append(child.tail or "")
    return _squash("".join(parts))


def _parse(raw: bytes):
    try:
        return ET.fromstring(raw)
    except ET.ParseError as e:
        raise ValueError(f"not the XML of a section: {e}") from None


def _child(el, name):
    found = [c for c in el if _local(c.tag) == name]
    return _squash("".join(found[0].itertext())) if found else ""


def _sections(root):
    if _local(root.tag) == "section":
        return [root]
    return [c for c in root if _local(c.tag) == "section"]


def _find(root, number: str):
    if _local(root.tag) not in ("section", "container"):
        raise ValueError(f"the file's root is <{_local(root.tag)}>, not a section or a container of sections")
    hits = [s for s in _sections(root) if _child(s, "num") == number]
    if len(hits) != 1:
        raise ValueError(f"the file holds {len(hits)} sections numbered {number!r}, not one")
    return hits[0]


class _Lines:
    def __init__(self):
        self.out: list[str] = []
        self.carry = ""

    def add(self, text: str):
        self.out.append((self.carry + " " + text) if self.carry else text)
        self.carry = ""


def _no_loose(el, where: str, tail: bool = False):
    """Words set directly in an element between its children (or after a child, `tail`) belong to no element the reader
    reads: refuse them rather than drop them."""
    if (el.tail if tail else el.text) and (el.tail if tail else el.text).strip():
        raise ValueError(f"loose text {(el.tail if tail else el.text).strip()[:40]!r} in {where} is not one the reader reads")


def _para(el, acc: _Lines):
    num, used = "", False
    _no_loose(el, "a paragraph")
    for child in el:
        _no_loose(child, "a paragraph", tail=True)
        name = _local(child.tag)
        if name == "num":
            num = _squash("".join(child.itertext()))
            acc.carry += num
        elif name == "text":
            acc.add(_text(child))
            used = True
        elif name == "para":
            _para(child, acc)
            used = True
        elif name == "aftertext":
            acc.add(_text(child))
            used = True
        else:
            raise ValueError(f"element <{name}> inside a paragraph is not one the reader knows")
    if not used and acc.carry:
        acc.add("")                                   # a paragraph that is only its number
        acc.out[-1] = acc.out[-1].rstrip()


def _annotation(el):
    kind, subtype = el.get("type") or "", el.get("subtype") or ""
    if el.get("display") == "false":
        return None
    if kind in LEFT_OUT:
        return None
    if kind not in SHOWN:
        raise ValueError(f"annotation type {kind!r} is not one the reader has a ruling for")
    text = _text(el)
    if not text and el.get("prefix"):
        when, doc, path = el.get("eff") or el.get("app"), el.get("doc"), el.get("path")
        if not (when and doc and path):
            raise ValueError(f"a History annotation with no words lacks its date, doc or path attribute: {dict(el.attrib)}")
        text = ", ".join([f"{el.get('prefix')} {when}", doc, path])
    return Annotation(kind, subtype, text) if text else None


def read_section(raw: bytes, number: str) -> Section:
    root = _parse(raw)
    sec = _find(root, number)
    prefix = heading = ""
    acc, notes = _Lines(), []
    _no_loose(sec, f"section {number}")
    for child in sec:
        _no_loose(child, f"section {number}", tail=True)
        name = _local(child.tag)
        if name == "num":
            continue
        if name == "prefix":
            prefix = _squash("".join(child.itertext()))
        elif name == "heading":
            heading = _squash("".join(child.itertext()))
        elif name in ("text", "aftertext"):
            acc.add(_text(child))
        elif name == "para":
            _para(child, acc)
        elif name == "annotations":
            _no_loose(child, "the annotations")
            for a in child:
                _no_loose(a, "the annotations", tail=True)
                aname = _local(a.tag)
                if aname not in ("annotation", "text"):   # a `text` with a type is how the Council files carry notes
                    raise ValueError(f"element <{aname}> inside the annotations is not one the reader knows")
                if (n := _annotation(a)) is not None:
                    notes.append(n)
        else:
            raise ValueError(f"element <{name}> in section {number} is not one the reader knows")
    container = ""
    if root is not sec:
        container = " ".join(p for p in (_child(root, "prefix"), _child(root, "num"), _child(root, "heading")) if p)
    return Section(container, prefix, number, heading, acc.out, notes)


def following_number(raw: bytes, number: str) -> str | None:
    """The number of the section after `number` in the file, or None when it is the last (or the file is one section)."""
    root = _parse(raw)
    _find(root, number)
    nums = [_child(s, "num") for s in _sections(root)]
    i = nums.index(number)
    return nums[i + 1] if i + 1 < len(nums) else None


def sole_number(raw: bytes) -> str:
    """The number of the one section a file holds (a D.C. Code section file's root is the section)."""
    root = _parse(raw)
    if _local(root.tag) != "section":
        raise ValueError(f"the file's root is <{_local(root.tag)}>, a container of sections, not one section")
    return _child(root, "num")
