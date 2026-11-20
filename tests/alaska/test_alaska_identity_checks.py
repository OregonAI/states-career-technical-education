"""Seam: src.states.check_identity for Alaska, each condition proved by an input that breaks it (src/CLAUDE.md:
a check must be able to fail). Texts here are the minimum the check reads; the real pages are in the other
tests/alaska files."""
from pathlib import Path

import pytest
import yaml

from src import states
from src.states import alaska

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "alaska.yml").read_text(encoding="utf-8"))["sources"]


def stat(cite, heads, url=None):
    src = {"id": "ak-x", "jurisdiction": "alaska", "doc_type": "statute", "citation": cite, "title": "T",
           "identity_text": "body", "url": url}
    return src, "".join(f"Sec. {h}. Title.\nbody\n" for h in heads)


def rule(cite, heads):
    src = {"id": "ak-x", "jurisdiction": "alaska", "doc_type": "rule", "citation": cite, "title": "T",
           "identity_text": "body"}
    return src, "".join(f"{h}. Title.\nbody\n" for h in heads)


def test_a_chapter_page_must_open_on_the_section_the_url_asks_for():
    url = "https://www.akleg.gov/basis/statutes.asp?media=print&secStart=14.35.020&secEnd=14.35.999"
    src, text = stat("AS 14.35", ["14.35.010", "14.35.020"], url)
    with pytest.raises(ValueError, match="not AS 14.35"):
        states.check_identity(src, text, "html")
    src, text = stat("AS 14.35", ["14.35.020", "14.35.030"], url)
    states.check_identity(src, text, "html")


def test_a_statute_range_must_open_on_its_first_section():
    src, text = stat("AS 14.35.020 - 14.35.040", ["14.35.010", "14.35.040"])
    with pytest.raises(ValueError, match="not AS 14.35.020 - 14.35.040"):
        states.check_identity(src, text, "html")
    src, text = stat("AS 14.35.020 - 14.35.040", ["14.35.020", "14.35.040"])
    states.check_identity(src, text, "html")


def test_a_rule_range_must_open_on_its_first_rule():
    src, text = rule("4 AAC 51.210 - 4 AAC 51.390", ["4 AAC 51.200", "4 AAC 51.390"])
    with pytest.raises(ValueError, match="not 4 AAC 51.210"):
        states.check_identity(src, text, "html")


def test_a_rule_range_prints_only_rules_of_one_title():
    """The title is read from the bytes: a page whose headings change title partway is not one range."""
    src, text = rule("4 AAC 51.200 - 4 AAC 51.390", ["4 AAC 51.200", "8 AAC 51.250", "4 AAC 51.390"])
    with pytest.raises(ValueError, match="not 4 AAC 51.200 - 4 AAC 51.390"):
        states.check_identity(src, text, "html")


def test_a_citation_the_state_does_not_parse_is_not_a_crash():
    """Routing is by whole-citation match: a form no branch parses falls to the shared title check and is
    reported as a ValueError, never an AssertionError that the ingester does not catch."""
    src, text = stat("AS 14.17.420(a)", ["14.17.420"])
    states.check_identity(src, text, "html")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**src, "identity_text": "a phrase printed nowhere"}, text, "html")


PLAN_SRC = {"id": "ak-perkins-plan-x", "jurisdiction": "alaska", "doc_type": "perkins_plan", "format": "pdf",
            "citation": "Alaska Perkins V State Plan, FY 2020-23", "slice": {"section_start": "x", "section_end_before": "y"}}


def test_a_block_is_refused_when_the_title_is_only_a_table_of_contents_line():
    toc = ("Table of Contents\nB. Program Administration and Implementation " + "." * 60 + " 7\n"
           "C. Fiscal Responsibility " + "." * 60 + " 25\n")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**PLAN_SRC, "title": "C. Fiscal Responsibility"}, toc, "pdf")
    states.check_identity({**PLAN_SRC, "title": "C. Fiscal Responsibility"}, toc + "C. Fiscal Responsibility\ntext\n", "pdf")


def test_the_blocks_titles_and_page_lists_are_the_one_the_reader_checks():
    """The shared to_text does not pass a seed entry's no_text_pages or identity_text to a PDF-slice hook, so the
    reader holds them as constants; every slice entry must say the same, or the seed would claim pages and a phrase
    the reader never checks."""
    blocks = [s for s in SEED if s.get("slice")]
    assert blocks
    for s in blocks:
        assert s["no_text_pages"] == list(alaska._PLAN_BLANK_PAGES), s["id"]
        assert s["identity_text"] == alaska._PLAN_IDENTITY, s["id"]


def test_a_listed_blank_page_that_has_text_is_refused(monkeypatch):
    from tests.alaska.test_alaska_perkins_plan import BLOCK_B, cut
    monkeypatch.setattr(alaska, "_PLAN_BLANK_PAGES", (4,))
    with pytest.raises(ValueError, match=r"lists page\(s\) 4 .* has text"):
        cut(BLOCK_B)


@pytest.mark.parametrize("sid, own", [("ak-awib-resolution-10-03", "ak-awib-resolution-18-05"),
                                      ("ak-awib-resolution-18-05", "ak-awib-resolution-10-03")])
def test_a_resolution_is_the_one_whose_number_opens_the_page(sid, own):
    src = next(s for s in SEED if s["id"] == sid)
    other = (ROOT / "_meta" / "snapshots" / f"{own}.txt").read_text(encoding="utf-8")
    with pytest.raises(ValueError):
        states.check_identity(src, other, "pdf")
