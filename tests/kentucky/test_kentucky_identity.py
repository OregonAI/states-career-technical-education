"""Seam: src.states.check_identity for Kentucky, each condition proved by an input that breaks it (src/CLAUDE.md: a
check must be able to fail). Rule texts are the real reads of the fixture pages."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "kentucky"


def rule_text(name):
    return states.to_text((FIX / name).read_bytes(), "html", "rule", jurisdiction="kentucky", host="apps.legislature.ky.gov")


def rule(cite, title):
    return {"id": "ky-x", "jurisdiction": "kentucky", "doc_type": "rule", "citation": cite, "title": title}


def test_a_regulation_page_must_open_on_the_cited_regulation_number():
    text = rule_text("kar-705-4-041.html")
    states.check_identity(rule("705 KAR 4:041", "Work-based learning program standards."), text, "html")
    with pytest.raises(ValueError, match="not 705 KAR 4:04"):
        states.check_identity(rule("705 KAR 4:04", "Work-based learning program standards."), text, "html")
    with pytest.raises(ValueError, match="not 705 KAR 4:081"):
        states.check_identity(rule("705 KAR 4:081", "Work-based learning program standards."), text, "html")


def test_the_regulation_must_print_the_seed_title():
    text = rule_text("kar-705-4-041.html")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(rule("705 KAR 4:041", "FFA Leadership Training Center."), text, "html")


def statute_text(name):
    return states.to_text((FIX / name).read_bytes(), "pdf", "statute", jurisdiction="kentucky", host="apps.legislature.ky.gov")


def statute(cite, title):
    return {"id": "ky-x", "jurisdiction": "kentucky", "doc_type": "statute", "citation": cite, "title": title}


S802 = "Office of Career and Technical Education -- Kentucky Board of Education."


def test_a_statute_pdf_must_open_on_the_cited_section_number():
    text = statute_text("krs-156-802.pdf")
    states.check_identity(statute("KRS 156.802", S802), text, "pdf")
    with pytest.raises(ValueError, match="not KRS 156.80:"):
        states.check_identity(statute("KRS 156.80", S802), text, "pdf")
    with pytest.raises(ValueError, match="not KRS 156.8022"):
        states.check_identity(statute("KRS 156.8022", S802), text, "pdf")
    with pytest.raises(ValueError, match="not KRS 158.6455"):
        states.check_identity(statute("KRS 158.6455", S802), text, "pdf")


def test_a_lettered_section_number_is_read_whole():
    text = statute_text("krs-151b-138.pdf")
    title = "Eligible workforce training programs -- Approval and implementation under federal Workforce Pell Grants."
    states.check_identity(statute("KRS 151B.138", title), text, "pdf")
    with pytest.raises(ValueError, match="not KRS 151.138"):
        states.check_identity(statute("KRS 151.138", title), text, "pdf")


def test_the_statute_must_print_the_seed_caption():
    text = statute_text("krs-156-802.pdf")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity(statute("KRS 156.802", "Medical and accident insurance for students."), text, "pdf")
