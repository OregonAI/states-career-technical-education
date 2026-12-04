"""Seam: src.states.to_text for a Michigan statute page (the Legislature's per-section page at
legislature.mi.gov/Laws/MCL?objectName=mcl-<chapter>-<section>, or the whole act's RenderDoc page). Fixtures in
tests/fixtures/michigan are the real pages fetched through the Fetcher on 2026-12-04."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "michigan"


def read(name: str) -> bytes:
    return (FIX / name).read_bytes()


def to_text(name):
    return states.to_text(read(name), "html", "statute", jurisdiction="michigan", host="www.legislature.mi.gov")


def test_a_section_page_is_its_act_heading_section_heading_and_one_line_per_paragraph():
    assert to_text("mcl-388-805.html") == (
        "FEDERAL GRANTS TO SCHOOLS (EXCERPT)\n"
        "Act 16 of 1942 (1st Ex. Sess.)\n"
        "388.805 Grants for vocational education and rehabilitation.\n"
        "Sec. 5.\n"
        "All funds made available to the state by federal appropriations for the purpose and operation of vocational "
        "education and vocational rehabilitation, including vocational training for defense workers, shall be "
        "received and administered by the state board of control for vocational education.\n"
        "History: 1942, 1st Ex. Sess., Act 16, Imd. Eff. Jan. 28, 1942 ;-- CL 1948, 388.805\n"
        "Compiler's Notes: For transfer of powers of department of labor and economic growth regarding career and "
        "technical education program for secondary students to department of education by type II transfer, see "
        "E.R.O. No. 2007-1, compiled at MCL 388.998.\n")


def test_a_whole_act_is_its_heading_long_title_and_history_then_every_section_in_order():
    lines = to_text("mcl-act-258-of-2000.html").splitlines()
    assert lines[:2] == ["CAREER AND TECHNICAL PREPARATION ACT", "Act 258 of 2000"]
    assert lines[2].startswith("AN ACT to establish career and technical preparation enrollment options")
    assert lines[3] == "History: 2000, Act 258, Eff. Apr. 1, 2001 ;-- Am. 2012, Act 133, Eff. July 1, 2012"
    assert lines[4] == "The People of the State of Michigan enact:"
    headings = [ln.split(" ", 1)[0] for ln in lines if ln.startswith("388.")]
    assert headings == ["388.1901", "388.1902", "388.1903", "388.1903a", "388.1904", "388.1905", "388.1906", "388.1907",
                        "388.1908", "388.1909", "388.1910", "388.1911", "388.1912", "388.1913"]
    assert lines[-5:-2] == ["388.1913 Effective date; payment of charges.", "Sec. 13.",
                            "This act takes effect April 1, 2001. Payment of all or part of eligible charges under this "
                            "act for eligible courses shall begin in the state fiscal year beginning on October 1, 2001."]


def test_a_page_with_no_statute_text_is_refused():
    """A landing page, a firewall page or a soft 404 answers 200 (spec, Corpus rules 10)."""
    page = b"<html><head><title>Not found</title></head><body><main><p>The page you requested was not found.</p></main></body></html>"
    with pytest.raises(ValueError, match="no statute or section text"):
        states.to_text(page, "html", "statute", jurisdiction="michigan", host="www.legislature.mi.gov")


def src(citation, title, doc_type="statute"):
    return {"id": "mi-x", "jurisdiction": "michigan", "doc_type": doc_type, "format": "html", "citation": citation,
            "title": title}


def test_a_section_page_must_print_the_section_number_the_entry_cites():
    text = to_text("mcl-388-805.html")
    states.check_identity(src("MCL 388.805", "Grants for vocational education and rehabilitation"), text)
    with pytest.raises(ValueError, match="is not MCL 388.80"):          # a prefix is not the section
        states.check_identity(src("MCL 388.80", "Grants for vocational education and rehabilitation"), text)
    with pytest.raises(ValueError, match="is not MCL 380.681"):
        states.check_identity(src("MCL 380.681", "Grants for vocational education and rehabilitation"), text)


def test_a_whole_act_must_print_the_act_the_entry_cites():
    text = to_text("mcl-act-258-of-2000.html")
    states.check_identity(src("Act 258 of 2000 (MCL 388.1901 to 388.1913)", "Career and Technical Preparation Act"), text)
    with pytest.raises(ValueError, match="is not Act 259 of 2000"):
        states.check_identity(src("Act 259 of 2000 (MCL 388.1901 to 388.1913)", "Career and Technical Preparation Act"), text)
