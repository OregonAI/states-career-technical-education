"""Seam: src.states.to_text and check_identity for a bundled part of the Code of Arkansas Rules (6 CAR pt. 106, real bytes
fetched 2026-12-03; the bundle is what the `snapshot` hook writes)."""
import json
import re
import subprocess

import pytest

import car_fixtures as car
from seedutil import make_corpus, make_fetcher
from src import states

SRC = {"id": "ar-car-6-pt-106", "url": car.PART_URL, "format": "html", "jurisdiction": "arkansas",
       "doc_type": "rule", "citation": "6 CAR pt. 106",
       "title": "Part 106. Rule Governing Career-Ready Pathways to Diploma", "tags": ["level-secondary"], "why_relevant": "x"}


@pytest.fixture(scope="module")
def bundle(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("car")
    cfg = make_corpus(tmp, [SRC])
    raw, _ = states.hook("arkansas", "snapshot")(SRC, make_fetcher(cfg, car.routes()), tmp / "b.html", True)
    return raw


def part(raw):
    return states.to_text(raw, "html", "rule", jurisdiction="arkansas", host="codeofarrules.arkansas.gov")


def test_a_part_opens_on_its_title_and_the_codification_note_the_page_prints(bundle):
    lines = part(bundle).splitlines()
    assert lines[0] == "Part 106. Rule Governing Career-Ready Pathways to Diploma"
    assert lines[1] == "Codification Notes:"
    assert any(l.startswith("1.1 This rule is enacted pursuant to the State Board of Education’s authority") for l in lines)


def test_each_subpart_heading_precedes_its_sections_and_every_section_is_in_the_sites_order(bundle):
    lines = part(bundle).splitlines()
    heads = [l for l in lines if re.match(r"6 CAR § 106-\d+\.", l)]
    assert [h.split(".")[0] for h in heads] == [f"6 CAR § 106-10{n}" for n in range(1, 8)]
    assert lines.index("Subpart 1. Generally") < lines.index(heads[0])
    assert heads[5] == "6 CAR § 106-106. Workers’ compensation insurance premium reimbursements."


def test_a_section_is_its_paragraphs_then_the_authority_the_page_prints(bundle):
    lines = part(bundle).splitlines()
    at = lines.index("6 CAR § 106-106. Workers’ compensation insurance premium reimbursements.")
    assert lines[at + 3].startswith("(b) Subject to legislative appropriation, the Department of Education shall reimburse")
    assert lines[at + 4] == ("Authorities: Arkansas Code § 6-11-105; Arkansas Code § 6-15-2907; Arkansas Code § 6-15-2911; "
                             "Arkansas Code § 6-16-1803")


def test_the_pages_style_sheet_hidden_copy_and_empty_notes_are_not_text(bundle):
    text = part(bundle)
    assert ".csEF4784E7" not in text and "font-family" not in text
    assert "No notes are currently available" not in text
    assert "Skip to" not in text
    assert text.count("6 CAR § 106-106.") == 1          # the page repeats the section in a hidden <pre>


def test_a_part_whose_title_is_not_the_cited_one_is_refused(bundle):
    text = part(bundle)
    states.check_identity(SRC, text, "html")
    with pytest.raises(ValueError, match="not the cited instrument"):
        states.check_identity({**SRC, "title": "Part 300. Career and Technical Education Rules"}, text, "html")


def test_a_part_with_a_section_of_another_part_is_refused(bundle):
    text = part(bundle).replace("6 CAR § 106-104.", "6 CAR § 300-104.")
    with pytest.raises(ValueError, match="section"):
        states.check_identity(SRC, text, "html")


def test_a_page_that_is_a_challenge_page_is_refused(bundle):
    with pytest.raises(ValueError, match="no Code of Arkansas Rules"):
        part(b"<!-- car-record: https://codeofarrules.arkansas.gov/x -->\n<html><title>Just a moment...</title></html>\n")


def test_the_documents_curator_note_says_how_the_bundle_was_read(bundle):
    note = states.hook("arkansas", "notes")(SRC, "html", part(bundle))
    assert "Code of Arkansas Rules" in note and "one section per page" in note and "hidden copy" in note


@pytest.fixture(scope="module")
def bundle_with_appendix(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("car-app")
    cfg = make_corpus(tmp, [SRC])
    routes = car.routes()
    nodes = json.loads(routes[car.SUBPARTS_URL][1])
    nodes.append({**nodes[0], "nodeType": "APPENDIX", "subpartID": None, "appendixID": 20,
                  "nodeCitation": "6 CAR pt. 106, Appendix A",
                  "nodeTextFull": "Appendix A. Minimum Professional Standards for Technical Instructional Personnel"})
    routes[car.SUBPARTS_URL] = (200, json.dumps(nodes).encode())
    routes[car.APPENDIX_URL] = (200, car.APPENDIX_PDF.read_bytes())
    raw, _ = states.hook("arkansas", "snapshot")(SRC, make_fetcher(cfg, routes), tmp / "b.html", True)
    return raw


def test_an_appendix_is_its_heading_then_every_word_of_its_pdf_after_the_last_section(bundle_with_appendix):
    lines = part(bundle_with_appendix).splitlines()
    at = lines.index("Appendix A. Minimum Professional Standards for Technical Instructional Personnel")
    assert lines[at - 1].startswith("Authorit")  # the last section's authority line comes just before
    pdf = subprocess.run(["pdftotext", "-layout", str(car.APPENDIX_PDF), "-"], capture_output=True, text=True).stdout
    assert "\n".join(lines[at + 1:]).split() == pdf.split()
    assert "Bachelor's degree with an area of specialization" in "\n".join(lines[at + 1:])


def test_a_part_without_an_appendix_has_no_appendix_heading(bundle):
    assert "Appendix" not in part(bundle)
