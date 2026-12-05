"""Seam: Wyoming's committed seed list against its committed snapshots. (1) A cut inside a section cannot print the
section's number, so the number in the citation is checked here against the snapshot: the nearest section heading above
the first line of the cut (a heading is indented; a section number that begins a wrapped line of a sentence is not).
(2) Every entry refuses the committed text of every other entry (docs/spec.md, Corpus rules 10), so a url typo or a
sibling file served at the url is not written."""
import re
from pathlib import Path

import pytest
import yaml

from src import perkins_pdf, states

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = [s for s in yaml.safe_load((ROOT / "_meta" / "sources" / "wyoming.yml").read_text(encoding="utf-8"))["sources"]
        if not s.get("stub") and not s.get("watch_only")]
STATUTES = [s for s in SEED if s["doc_type"] == "statute"]
TEXTS = {s["id"]: (ROOT / "_meta" / "snapshots" / f"{s['id']}.txt").read_text(encoding="utf-8") for s in SEED}
HEADING = re.compile(r"^ {2,}(\d+-\d+-\d+(?:\.\d+)?)\.\s")


def enclosing_section_lines(src):
    """(heading line number, all lines of the file): the section heading above (or inside) the cut."""
    raw = (ROOT / "_meta" / "snapshots" / f"{src['id']}.pdf").read_bytes()
    lines = "\n".join(perkins_pdf.layout_pages(raw)).split("\n")
    start, stop = perkins_pdf.cut_lines(lines, src["slice"])
    if "(" not in src["citation"]:
        return next(i for i in range(start, stop) if HEADING.match(lines[i])), lines
    return next(i for i in range(start, -1, -1) if HEADING.match(lines[i])), lines


def printed_heading(src):
    """The section's heading as printed, wrapped lines joined: from after the number to the first line that ends in a period."""
    i, lines = enclosing_section_lines(src)
    parts = [HEADING.sub("", lines[i], count=1)]
    while not parts[-1].rstrip().endswith("."):
        i += 1
        parts.append(lines[i])
    return " ".join(" ".join(parts).split())


def enclosing_section(src):
    raw = (ROOT / "_meta" / "snapshots" / f"{src['id']}.pdf").read_bytes()
    lines = "\n".join(perkins_pdf.layout_pages(raw)).split("\n")
    start, stop = perkins_pdf.cut_lines(lines, src["slice"])
    if "(" not in src["citation"]:          # a whole section or chapter: the first heading inside the cut
        return next(m.group(1) for l in lines[start:stop] if (m := HEADING.match(l)))
    for i in range(start, -1, -1):          # a paragraph: the heading above it
        if m := HEADING.match(lines[i]):
            return m.group(1)


@pytest.mark.parametrize("src", STATUTES, ids=lambda s: s["id"])
def test_the_citation_names_the_section_that_holds_the_cut(src):
    cited = re.match(r"W\.S\. (\d+-\d+-\d+(?:\.\d+)?)", src["citation"]).group(1)
    assert enclosing_section(src) == cited, src["citation"]


@pytest.mark.parametrize("src", [s for s in STATUTES if re.match(r"\d+-\d+-\d+(?:\.\d+)?\. ", s["title"])],
                         ids=lambda s: s["id"])
def test_a_statute_title_names_the_heading_the_section_prints(src):
    number, rest = src["title"].split(". ", 1)
    heading = printed_heading(src)
    assert number == re.match(r"W\.S\. (\d+-\d+-\d+(?:\.\d+)?)", src["citation"]).group(1)
    assert rest == heading or rest.startswith(heading.rstrip(".") + ","), (src["title"], heading)


def test_the_heading_check_can_fail():
    src = next(s for s in STATUTES if s["id"] == "wy-ws-21-13-309-1-c-iv")
    assert printed_heading(src) == "Education resource block grant model components."
    other = next(s for s in STATUTES if s["id"] == "wy-ws-21-3-110-a-xxviii")
    assert printed_heading(other) == "Duties of boards of trustees."


def test_the_section_check_can_fail():
    src = next(s for s in STATUTES if s["id"] == "wy-ws-21-3-110-a-xxviii")
    assert enclosing_section(src) == "21-3-110"
    assert enclosing_section({**src, "slice": next(s for s in STATUTES if s["id"] == "wy-ws-21-2-203-c-viii")["slice"],
                              "id": src["id"]}) != "21-3-110"      # the 21-2-203 cut read from the 21-3-110 snapshot: same file, other section


@pytest.mark.parametrize("src", SEED, ids=lambda s: s["id"])
def test_an_entry_accepts_its_own_text_and_refuses_every_other_entrys(src):
    states.check_identity(src, TEXTS[src["id"]], src["format"])
    for other in SEED:
        if other["id"] == src["id"]:
            continue
        with pytest.raises(ValueError):
            states.check_identity(src, TEXTS[other["id"]], src["format"])


RULE_CUTS = [s for s in SEED if s["doc_type"] == "rule" and s.get("slice")]
CITED_REFERENCE = re.compile(r"Reference Number (\d+\.\d+\.\d+\.\d+)")


def whole_print(src):
    raw = (ROOT / "_meta" / "snapshots" / f"{src['id']}.pdf").read_bytes()
    return "\n".join(perkins_pdf.layout_pages(raw)).split("\n")


def rule_cut_problem(src):
    """None when the cut's citation names the print's version, section and last paragraph label; else what is off."""
    lines = whole_print(src)
    whole = " ".join(" ".join(lines).split())
    if not (m := CITED_REFERENCE.search(src["citation"])) or f"Reference Number: {m.group(1)}" not in whole:
        return "Reference Number is not the print's"
    section, labels = re.search(r"Section (\d+)((?:\([A-Za-z0-9]+\))+)$", src["citation"]).groups()
    start, _ = perkins_pdf.cut_lines(lines, src["slice"])
    if lines[start].split()[0] != f"({re.findall(r'[A-Za-z0-9]+', labels)[-1]})":
        return "the cut does not open on the cited paragraph"
    heading = next(l for l in reversed(lines[:start]) if re.match(r"\s+Section \d+\.", l))
    if heading.split()[1] != f"{section}.":
        return "the cut is not in the cited section"
    return None


@pytest.mark.parametrize("src", RULE_CUTS, ids=lambda s: s["id"])
def test_a_rule_cut_cites_the_version_and_provision_the_whole_print_holds(src):
    """A cut cannot print the Reference Number or effective date; the print's first page does."""
    assert rule_cut_problem(src) is None


def test_the_rule_check_can_fail():
    src = next(s for s in RULE_CUTS if s["id"].endswith("3-e-vi"))
    assert rule_cut_problem({**src, "citation": src["citation"].replace("206.0002.10.07162025", "206.0002.10.01012027")})
    assert rule_cut_problem({**src, "citation": src["citation"].replace("Section 3(e)(vi)", "Section 2(e)(vi)")})
    assert rule_cut_problem({**src, "citation": src["citation"].replace("(vi)", "(vii)")})
