"""Seam: the seed list _meta/sources/new-york.yml. New York's official host (www.nysed.gov) is read through the chain supplement
(_meta/tls-chain/www.nysed.gov.pem) since 2026-12-05. These tests keep the list honest: what is a document, what is a stub and
why, what the owner must supply."""
import hashlib
import re
from pathlib import Path
from urllib.parse import urlsplit

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "new-york.yml").read_text(encoding="utf-8"))
SOURCES = SEED["sources"]
DOCS = [s for s in SOURCES if not s.get("stub") and not s.get("watch_only")]
STUBS = [s for s in SOURCES if s.get("stub")]
WATCHED = [s for s in SOURCES if s.get("watch_only")]
SNAP = ROOT / "_meta" / "snapshots"
BY_ID = {s["id"]: s for s in SOURCES}
ROOTS = {"statute": "statutes", "rule": "rules", "executive_order": "executive-orders", "policy": "policies",
         "perkins_plan": "perkins-plans", "procedure": "procedures"}


def test_the_plan_is_five_entries_cut_from_one_pdf_and_each_carries_the_four_levels():
    plan = [s for s in SOURCES if s["doc_type"] == "perkins_plan"]
    assert [s["id"] for s in plan] == [f"ny-perkins-plan-{k}" for k in ("a", "b", "c", "d", "forms")]
    assert len({s["url"] for s in plan}) == 1 and all(s["format"] == "pdf" for s in plan)
    for s in plan:
        assert {"level-secondary", "level-postsecondary", "level-adult", "level-middle-grades"} <= set(s["tags"]), s["id"]
        assert s["slice"]["section_start"] == s["identity_text"], s["id"]
    ends = [s["slice"]["section_end_before"] for s in plan]
    starts = [s["slice"]["section_start"] for s in plan]
    assert starts[1:] == ends[:-1] and ends[-1] == "(end of file)"           # the blocks run on from one another, no gap


def test_blocks_a_b_c_and_the_forms_are_documents_and_block_d_is_a_stub_because_of_a_guide_prompt_in_body_type():
    """Owner decision 2026-12-09 ("Keep the plan"): B and C are held with the plan's heading lines that carry the Guide's wording kept
    as published. D stays a stub: PDF page 67 prints the tail of a removed Guide prompt in 14 pt footnote type, which is not the state's text."""
    assert [s["id"] for s in DOCS if s["doc_type"] == "perkins_plan"] == [f"ny-perkins-plan-{k}" for k in ("a", "b", "c", "forms")]
    assert [s["id"] for s in STUBS if s["doc_type"] == "perkins_plan"] == ["ny-perkins-plan-d"]
    pdf = hashlib.sha256((SNAP / "ny-perkins-plan-a.pdf").read_bytes()).hexdigest()
    for k in "bcd":
        s = BY_ID[f"ny-perkins-plan-{k}"]
        assert (SNAP / f"ny-perkins-plan-{k}.pdf").read_bytes() == (SNAP / "ny-perkins-plan-a.pdf").read_bytes(), k
        assert s["issuing_body"].strip() and s["slice"]["section_start"] == s["identity_text"], k
    d = BY_ID["ny-perkins-plan-d"]["stub_reason"]
    assert f"sha256 {pdf}" in d and "owner decision of 2026-12-09" in d
    assert "27 statutory requirements for consultation on State determined performance levels" in d and "PDF page 67" in d
    assert "D3 b" in d and "kept as published" in d and "(minimum required set-asides, technical assistance)" in d
    assert not (ROOT / "perkins-plans" / "new-york" / "ny-perkins-plan-d.md").exists()
    for k in "bc":
        assert not BY_ID[f"ny-perkins-plan-{k}"].get("stub_reason"), k
        assert (ROOT / "perkins-plans" / "new-york" / f"ny-perkins-plan-{k}.md").is_file(), k


def test_the_d_stub_reason_names_its_heading_line_that_would_be_kept_and_the_body_line_that_is_not_the_states_and_both_are_in_the_cut():
    from src import states
    pdf = (SNAP / "ny-perkins-plan-a.pdf").read_bytes()
    entry = BY_ID["ny-perkins-plan-d"]
    why = " ".join(entry["stub_reason"].split())
    text = states.to_text(pdf, "pdf", "perkins_plan", jurisdiction="new-york", slice_=entry["slice"], host="www.nysed.gov")
    held = {line.strip() for line in text.splitlines()}
    for line in ("D3 b an explanation for the State determined levels of performance that meet each of the",       # H: kept as published
                 "27 statutory requirements for consultation on State determined performance levels under section 113(b)(3)(B) "
                 "of Perkins V) are:"):                                                                           # P: why it stays a stub
        assert line in held, line
        assert line in why, line


def test_the_d_stub_records_the_set_asides_phrase_as_an_open_question_and_the_footnote_tail():
    why = " ".join(BY_ID["ny-perkins-plan-d"]["stub_reason"].split())
    assert "(minimum required set-asides, technical assistance)" in why and "page 73" in why and "open question" in why.casefold()
    assert "27 statutory requirements for consultation" in why


def test_the_plan_documents_say_the_edition_in_force_is_unverified_and_say_which_department_and_which_date():
    for s in SOURCES:
        if s["id"].startswith("ny-perkins-plan-"):
            note = " ".join(s["currency_note"].split())
            assert "UNVERIFIED" in note, s["id"]
            assert "U.S. Department of Education" in note and "approved a revised plan" in note, s["id"]
            assert "2024-11-04" in note and "metadata" in note and "2024-12-03" in note, s["id"]
            assert "No page fetched in this run says the Department approved" not in note, s["id"]


def test_every_document_is_read_from_the_departments_host_and_a_stub_is_not_a_document():
    for s in DOCS:
        assert urlsplit(s["url"]).hostname == "www.nysed.gov", s["id"]
    for s in STUBS:
        assert s["stub_reason"].strip() and s["issuing_body"].strip(), s["id"]
        assert not (ROOT / ROOTS[s["doc_type"]] / "new-york" / f"{s['id']}.md").exists(), s["id"]


def test_the_education_law_stub_names_the_refusal_it_got_and_that_nothing_else_was_tried():
    stub = next(s for s in STUBS if s["id"] == "ny-edn-4601")
    assert "Cloudflare managed challenge" in stub["stub_reason"] and "403" in stub["stub_reason"]
    assert "no retry, no other client" in stub["stub_reason"] and "no unofficial copy" in stub["stub_reason"]


def test_the_allocations_table_is_a_document_no_longer_a_stub():
    """It was held back for two defects of the PDF's text layer (26 replacement characters, 23 "tt" glyphs read as "t"); every use is
    now proven and restored by page and count (tests/new-york/test_new_york_allocations.py)."""
    assert "ny-perkins-allocations-2026-27" not in {s["id"] for s in STUBS}
    assert "ny-perkins-allocations-2026-27" in {s["id"] for s in DOCS}
    assert (ROOT / "_meta" / "snapshots" / "ny-perkins-allocations-2026-27.pdf").is_file()


def test_every_form_is_a_stub_by_type_and_names_the_page_that_printed_its_address():
    forms = [s for s in STUBS if s["id"].startswith(("ny-perkins-application-form", "ny-perkins-final-narrative-template",
                                                     "ny-perkins-clna-workbook", "ny-perkins-fund-use", "ny-cte-program-approval-workbook"))]
    assert len(forms) == 7
    for s in forms:
        assert "forms and blank templates" in s["stub_reason"] and "Page:" in s["stub_reason"], s["id"]


def test_a_cut_regulation_names_the_line_it_opens_on_and_the_two_markers():
    rules = [s for s in DOCS if s["doc_type"] == "rule"]
    assert {s["id"] for s in rules} == {"ny-nycrr-100-5-d-6", "ny-nycrr-100-4-c"}
    for s in rules:
        assert s["slice"]["section_start"] == s["identity_text"] and s["slice"]["section_end_before"], s["id"]


def test_the_verification_fields_stay_empty():
    assert not any(k in s for s in SOURCES for k in ("last_verified", "verified_by"))


def test_each_rule_names_the_address_its_bytes_print_and_says_which_address_redirected_to_it():
    # the repo's convention (Ohio, Rhode Island, Wisconsin, Pennsylvania): `url` is the address the bytes were served from, the
    # address that redirected to it is named in the note
    want = {"ny-nycrr-100-5-d-6": ("diploma-requirements-section-1005", "diploma-requirements-part-1005"),
            "ny-nycrr-100-4-c": ("middle-level-grades-5-8-requirements-section-1004", "middle-level-grades-5-8-requirements-part-1004")}
    for sid, (final, printed) in want.items():
        s = BY_ID[sid]
        assert s["url"] == f"https://www.nysed.gov/standards-instruction/{final}", sid
        assert f"https://www.nysed.gov/standards-instruction/{printed}" in s["currency_note"], sid
        assert s["url"] in (SNAP / f"{sid}.html").read_text(encoding="utf-8"), sid        # the page prints its own address
        assert printed in (SNAP / "watch-ny-part-100-index.html").read_text(encoding="utf-8"), sid   # the index printed the other


def test_every_memo_names_the_office_its_head_prints_not_the_departments_cte_office_by_default():
    printed = {
        "ny-memo-design-drawing-production-2003": ["OFFICE OF ELEMENTARY, MIDDLE, SECONDARY AND CONTINUING EDUCATION",
                                                   "ASSISTANT COMMISSIONER FOR CURRICULUM AND INSTRUCTIONAL SUPPORT"],
        "ny-memo-credit-for-approved-programs-2005": ["Office for Elementary, Middle, Secondary and Continuing Education"],
        "ny-memo-cte-data-collection-2019": ["Information and Reporting Services", "Director of Educational Data and Research",
                                             "Director of Curriculum and Instruction"],
        "ny-memo-nurse-aide-clinical-hours-2026": ["OFFICE OF STANDARDS AND INSTRUCTIONAL PROGRAMS"],
        "ny-memo-who-can-teach-cte-2018": ["Office of Curriculum and Instruction", "Office of Career and Technical Education (CTE)"],
        "ny-memo-cte-pathway-assessments-2018": ["Office of Curriculum and Instruction", "Office of Career and Technical Education (CTE)"],
    }
    squash = lambda t: " ".join(t.split()).casefold()
    for sid, phrases in printed.items():
        head = squash("\n".join((SNAP / f"{sid}.txt").read_text(encoding="utf-8").splitlines()[:25]))
        body = BY_ID[sid]["issuing_body"]
        assert body.startswith("New York State Education Department, "), sid
        for phrase in phrases:
            assert squash(phrase) in head, (sid, phrase)              # the memo prints it
            assert phrase in body, (sid, phrase)                      # and the entry says it as printed
    assert "Office of Career and Technical Education" not in BY_ID["ny-memo-design-drawing-production-2003"]["issuing_body"]


def test_the_pages_the_review_relied_on_are_watched_with_their_snapshots_tied_to_the_bytes_fetched():
    ids = {"watch-ny-cte-policy-and-guidance": "cte-policy-and-guidance", "watch-ny-part-100-index": "part-100-regulations-commissioner-education",
           "watch-ny-technology-education-regulations": "commissioners-regulations-relating-technology-education",
           "watch-ny-terms-of-use": "terms-of-use", "watch-ny-cte-program-approval-guidelines": "guidelines-cte-program-approval",
           "watch-ny-perkins-archived": "archived-perkins-materials"}
    assert {s["id"] for s in WATCHED} == set(ids)
    for sid, tail in ids.items():
        s = BY_ID[sid]
        raw = (SNAP / f"{sid}.html").read_bytes()
        assert s["url"].endswith("/" + tail) and urlsplit(s["url"]).hostname == "www.nysed.gov", sid
        assert hashlib.sha256(raw).hexdigest() in s["currency_note"] and f"{len(raw):,}" in s["currency_note"], sid
        assert not (SNAP / f"{sid}.txt").exists() and "stub" not in s, sid
        assert s["recheck"] and s["issuing_body"].strip(), sid
        assert not list(ROOT.glob(f"*/new-york/{sid}.md")), sid


def test_pages_that_are_only_an_index_are_watched_and_pages_with_text_of_their_own_stay_documents():
    for sid in ("ny-cte-program-approval-guidelines", "ny-perkins-archived"):
        assert sid not in BY_ID, sid                                    # each became a watched page, not a document
    for sid in ("ny-cte-career-plan", "ny-perkins-page"):
        assert sid in BY_ID and not BY_ID[sid].get("watch_only"), sid


def test_left_out_names_what_the_owner_must_supply_and_what_was_not_fetched():
    text = " ".join(item["text"] for item in SEED["left_out"])
    assert "The owner must supply" in text and "Education Law" in text and "Executive orders" in text
    assert "regents.nysed.gov" in text and "No index page is watched" not in text and "watch-ny-" in text
    assert "COVID-19" in text and "NOCTI cut score lists" in text and "instructional modules" in text


def test_data_fields_carry_no_caveat_that_belongs_in_a_currency_note():
    for s in SOURCES:
        for key in ("title", "citation"):
            assert "UNVERIFIED" not in s[key] and "ticket" not in s[key].lower(), (s["id"], key)
