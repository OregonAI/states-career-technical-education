"""Seam: src.ingest.conversion_notes for New York's pages, regulation cuts and plan blocks: the curator notes say how the text was
read, in words a reader can check against the source."""
from pathlib import Path

from src import ingest, states

ROOT = Path(__file__).resolve().parent.parent.parent


def notes(src, fmt, text):
    return ingest.conversion_notes({"jurisdiction": "new-york", **src}, fmt, text)


def test_a_page_says_which_part_of_the_page_is_held_and_what_is_left_out():
    n = notes({"id": "x", "doc_type": "procedure"}, "html", "Self-Study\n")
    assert "content column" in n and "menus" in n and "footer" in n and "Image" in n


def test_a_regulation_cut_names_its_markers_and_the_pages_unofficial_status():
    n = notes({"id": "x", "doc_type": "rule", "slice": {"section_start": "c. Units of study in grades 7 and 8.",
                                                          "section_end_before": "d. Grade 8 acceleration for diploma credit."}},
              "html", "c. Units\n")
    assert "c. Units of study in grades 7 and 8." in n and "d. Grade 8 acceleration for diploma credit." in n
    assert "unofficial" in n and "8 NYCRR" in n


A = {"section_start": "The University of the State of New York", "section_end_before": "B. PROGRAM ADMINISTRATION AND IMPLEMENTATION"}
C = {"section_start": "C. FISCAL RESPONSIBILITY", "section_end_before": "PART D: ACCOUNTABILITY FOR RESULTS"}
FORMS = {"section_start": "III. ASSURANCES, CERTIFICATIONS, AND OTHER FORMS", "section_end_before": "(end of file)"}


def test_a_plan_block_says_what_kind_of_prompt_lines_are_left_out_and_does_not_claim_a_rule_it_does_not_follow():
    n = notes({"id": "x", "doc_type": "perkins_plan", "slice": A}, "pdf", "The University of the State of New York\n")
    assert "Plan Guide" in n and "prompt" in n and "The University of the State of New York" in n
    assert "italic" in n and "regular" in n and "bold" in n and "page 9" in n
    assert "ending in a" not in n and "citation" not in n          # the lines that go do not all end in a citation, and some that do stay


def test_a_block_whose_headings_carry_guide_wording_says_those_lines_are_kept_as_published_by_the_owners_decision():
    n = notes({"id": "x", "doc_type": "perkins_plan", "slice": C}, "pdf", "C. FISCAL RESPONSIBILITY\n")
    assert "heading type" in n and "Plan Guide" in n and "kept exactly as printed" in n and "owner decision of 2026-12-09" in n
    assert "not removed" not in n and "stays in the text" not in n


def test_the_forms_block_says_no_line_is_left_out_of_it_and_that_pages_81_to_85_are_screenshots():
    n = notes({"id": "x", "doc_type": "perkins_plan", "slice": FORMS}, "pdf", "III.\n")
    assert "Pages 81 to 85" in n and "OCR" in n
    assert "no prompt line is left out" in n.lower() and "statutory assurances" in n.lower()


def test_private_use_characters_are_disclosed_by_code_point_and_count_and_kept_as_extracted():
    n = notes({"id": "x", "doc_type": "policy"}, "pdf", "a \uf0b7 b\n\uf0b7 c \uf0a7\n")
    assert "U+F0B7 x2" in n and "U+F0A7 x1" in n and "as extracted" in n
    assert "private-use" not in notes({"id": "x", "doc_type": "policy"}, "pdf", "plain text\n")


def test_the_regulation_notes_say_the_pages_disclaimer_once():
    import yaml
    seed = yaml.safe_load((ROOT / "_meta" / "sources" / "new-york.yml").read_text(encoding="utf-8"))["sources"]
    for src in (s for s in seed if s["doc_type"] == "rule" and not s.get("watch_only")):
        text = (ROOT / "_meta" / "snapshots" / f"{src['id']}.txt").read_text(encoding="utf-8")
        n = ingest.conversion_notes(src, "html", text)
        assert n.count("Official Compilation of Codes, Rules and Regulations") == 1, src["id"]
        assert "The page prints no effective date." in n


def test_a_currency_note_on_the_entry_is_appended():
    n = notes({"id": "x", "doc_type": "procedure", "currency_note": "The page prints 'as of 2026-12-05'."}, "html", "t\n")
    assert n.endswith("The page prints 'as of 2026-12-05'.")
