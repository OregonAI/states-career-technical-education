"""Seam: the Florida workbooks the State Board adopts by Rule 6A-6.0576 (read by the toolkit's shared Excel reader), and the
`snapshot` hook that reads each one's address from the rule-reference page flrules.org serves. The expected sheet names,
row counts and rows are copied from the published files (bytes fetched through the corpus Fetcher on 2026-12-12); the
reference-page fixture is the page as served."""
from pathlib import Path

import pytest
from corpus_toolkit.repo import parse_frontmatter

from seedutil import make_corpus, make_fetcher
from src import states

ROOT = Path(__file__).resolve().parent.parent.parent
FIX = ROOT / "tests" / "fixtures" / "florida"


def _text(sid):
    raw = (ROOT / "_meta" / "snapshots" / f"{sid}.xlsx").read_bytes()
    return states.to_text(raw, "xlsx", "procedure", jurisdiction="florida")


WORKBOOKS = [
    ("fl-cape-industry-certification-funding-list", "2026-27 SBOE", 570,
     ["2026-27 CAPE Industry Certification Funding List", "Rule 6A-6.0576, F.A.C. - Effective October 2026",
      "AAMIN001 | Certified Biomedical Equipment Technician | Yes | Yes | Association for the Advancement of Medical Instrumentation (AAMI) | https://www.aami.org/certification |  |  | Health Science | CAPE Basic Non-Articulated | Through 12th Grade | 0.1",
      "YAMAH004 | Yamaha Marine Maintenance Certification: V-Engine | Yes | Yes | Yamaha | https://www.yamaha-dealers.com/techhub/marine/# |  |  | Transportation, Distribution & Logistics | CAPE Basic Non-Articulated | Through 12th Grade | 0.1"]),
    ("fl-secondary-cte-program-certification-linkage-list", "26-27 SBOE", 752,
     ["This is a list of CTE programs and the CAPE industry certifications with which alignment has been demonstrated.",
      "Program Number | Program Name | Certification Code | Certification Name | Program Length | Program Type | New linkage for 26-27",
      "9700300 | Energy Technician | NCCER038 | NCCER Electrical - Level 2 (Secondary) | 4 | CAR-PREP"]),
    ("fl-secondary-cte-programs-courses-dual-enrollment-substitutions-list", "2026-27 SBOE", 1867,
     ["[A] Secondary Program Number | [B] Program Name | [C] Course Number | [D] Course Sequence Number | [E] Course Sequence Option | [F] Minimum High School Credits for Course Sequence Completion | [G] CTE 9-12 or PS Course",
      "8002100 | Landscape Operations | 8106810 | 01 |  | 1.0 | CTE 9-12",
      "9700300 | Energy Technician | ETP0090 | n/a |  | 0.5 | PS"]),
]


@pytest.mark.parametrize("sid,sheet,rows,lines", WORKBOOKS)
def test_the_workbook_is_its_one_visible_sheet_with_every_row_and_the_pinned_lines(sid, sheet, rows, lines):
    got = _text(sid).splitlines()
    assert got[0] == sheet
    assert len(got) == rows + 1
    for line in lines:
        assert line in got, line
    assert got[-1] == lines[-1]                       # the last row of the sheet is the last line
    assert not any(l != l.rstrip() for l in got)


@pytest.mark.parametrize("sid,sheet,rows,lines", WORKBOOKS)
def test_the_document_is_a_verbatim_xlsx_mirror_of_the_snapshot_text(sid, sheet, rows, lines):
    docs = list(ROOT.glob(f"procedures/florida/{sid}.md"))
    assert len(docs) == 1
    fm, body = parse_frontmatter(docs[0])
    assert fm["source_format"] == "xlsx" and fm["content_mode"] == "verbatim"
    assert fm["source_url"].startswith("http://flrules.org/Gateway/reference.asp?No=Ref-")
    assert not fm.get("last_verified") and not fm.get("verified_by")
    assert _text(sid).rstrip("\n") in body


# ---- the snapshot hook: the reference page names the adopted file ------------------------------------------------

REF = "http://flrules.org/Gateway/reference.asp?No=Ref-20024"
ADOPTED = ("http://flrules.org/gateway/readRefFile.asp?refId=20024&filename="
           "2026-27%20CAPE%20Industry%20Certification%20Funding%20List%20CLEAN%206A-6.0576.xlsx")
SRC = {"id": "fl-cape-test", "url": REF, "format": "xlsx", "jurisdiction": "florida", "doc_type": "procedure",
       "citation": "x", "title": "x", "tags": ["level-secondary"], "why_relevant": "x"}
BOOK = b"PK\x03\x04 the adopted workbook"


def hook_run(tmp_path, routes, calls=None, refetch=False, src=SRC):
    cfg = make_corpus(tmp_path, [src])
    hook = states.hook("florida", "snapshot")
    assert hook is not None, "the Florida module has no snapshot hook"
    return hook(src, make_fetcher(cfg, routes, calls), tmp_path / "snap" / "x.xlsx", refetch)


def test_the_adopted_file_the_page_links_is_fetched_not_the_proposed_one(tmp_path):
    calls = []
    routes = {REF: (200, (FIX / "flrules-ref-20024.html").read_bytes()), ADOPTED: (200, BOOK)}
    raw, fresh = hook_run(tmp_path, routes, calls)
    assert raw == BOOK and fresh is True
    assert calls == [REF, ADOPTED]                    # the CODED (proposed) file is never requested
    assert (tmp_path / "snap" / "x.xlsx").read_bytes() == BOOK


def test_a_snapshot_on_disk_is_not_fetched_again_unless_asked(tmp_path):
    routes = {REF: (200, (FIX / "flrules-ref-20024.html").read_bytes()), ADOPTED: (200, BOOK)}
    hook_run(tmp_path, routes)
    calls = []
    raw, fresh = hook_run(tmp_path, routes, calls)
    assert calls == [] and fresh is False and raw == BOOK
    hook_run(tmp_path, routes, calls, refetch=True)
    assert calls == [REF, ADOPTED]


def test_a_page_with_no_adopted_document_is_an_error_and_nothing_is_kept(tmp_path):
    page = b"<html><body>Adopted Document(s):\n<br>Proposed Document(s):\n<a href=\"/x.xlsx\">p</a></body></html>"
    with pytest.raises(ValueError):
        hook_run(tmp_path, {REF: (200, page)})
    assert not (tmp_path / "snap" / "x.xlsx").exists()


def test_an_address_that_is_not_a_reference_page_is_left_to_the_shared_fetch(tmp_path):
    other = dict(SRC, url="https://www.flsenate.gov/Laws/Statutes/2026/1008.44")
    cfg = make_corpus(tmp_path, [other])
    assert states.hook("florida", "snapshot")(other, make_fetcher(cfg, {}), tmp_path / "x.xlsx", False) is None
