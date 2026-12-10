"""Seam: the statute entries of _meta/sources/connecticut.yml against the reader in src/states/connecticut.py."""
import hashlib
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "connecticut.yml").read_text(encoding="utf-8"))
STATUTES = [s for s in SEED["sources"] if s["doc_type"] == "statute"]
CHAPTER = "https://www.cga.ct.gov/current/pub/chap_164.htm"
SUPPLEMENT = "https://www.cga.ct.gov/2026/sup/chap_164.htm"
# Held from the chapter page (revised to January 1, 2025), in the page's order.
SECTIONS = ["10-18e", "10-20a", "10-20b", "10-20c", "10-20d", "10-20e", "10-21a", "10-21g", "10-21k", "10-21n", "10-21p", "10-64", "10-65",
            "10-65b", "10-95", "10-95a", "10-95e", "10-95h", "10-95i", "10-95j", "10-95k", "10-95l", "10-95n", "10-95o",
            "10-95p", "10-95q", "10-95s", "10-95t", "10-95u", "10-96c", "10-97", "10-97a", "10-97b", "10-98a", "10-99",
            "10-99f", "10-99g", "10-99h", "10-99i"]
# The 2026 Supplement amends three of these (10-21j, 10-95r, 10-98b) and adds two (10-95v, 10-95w, owner ruling 2026-12-05):
# the chapter page's text is not current or does not print them, so each is cut from the Supplement page.
FROM_SUPPLEMENT = ["10-21j", "10-95r", "10-95v", "10-95w", "10-98b"]


# Held by the apprenticeship scope rule alone (_meta/domain.yml, owner decision 2026-12-09); neither prints a term of cte_terms.
HELD_BY_THE_RULE_ALONE = {"10-21k", "10-21p"}


def _number(s):
    return s["citation"].rsplit(" ", 1)[1]


def test_the_sections_are_held_not_stubbed_and_each_is_cut_from_the_page_that_has_its_current_text():
    assert sorted(_number(s) for s in STATUTES) == sorted(SECTIONS + FROM_SUPPLEMENT)
    assert len(STATUTES) == 44
    for s in STATUTES:
        assert not s.get("stub") and "stub_reason" not in s and s["format"] == "html", s["id"]
        assert s["id"] == "ct-statute-" + _number(s)
        assert s["url"] == (SUPPLEMENT if _number(s) in FROM_SUPPLEMENT else CHAPTER), s["id"]


def test_each_slice_opens_at_its_own_heading_and_stops_at_a_different_sections_heading():
    for s in STATUTES:
        number = _number(s)
        assert s["slice"]["section_start"] == f"Sec. {number}."
        end = s["slice"]["section_end_before"]
        # the next heading: a section (`Sec. 10-21b.`), or a printed range of repealed sections (`Secs. 10-95b to 10-95d.`),
        # or, for the Supplement's last section, the end of the page
        assert end == "(end of file)" or (re.fullmatch(r"Secs?\. 10-[0-9a-z]+( to 10-[0-9a-z]+)?\.", end)
                                          and not end.startswith(f"Sec. {number}.")), s["id"]


def test_the_verification_fields_stay_empty():
    assert not any(k in s for s in SEED["sources"] for k in ("last_verified", "verified_by"))


def test_the_header_and_left_out_no_longer_say_the_legislatures_host_refuses():
    text = (ROOT / "_meta" / "sources" / "connecticut.yml").read_text(encoding="utf-8")
    assert "failed the Fetcher's TLS verification" not in text
    assert "could not be fetched through the Fetcher" not in text
    assert "www.cga.ct.gov could not be fetched" not in text


TEXT = (ROOT / "_meta" / "sources" / "connecticut.yml").read_text(encoding="utf-8")
LEFT_OUT = " ".join(" ".join(i["text"].split()) for i in SEED["left_out"])


def test_the_evidence_kept_only_outside_the_repo_is_named_by_its_hash():
    """The 2026 Supplement and titles pages are not documents, so they are not snapshots; their sha256 lets the owner
    check the claims made from them."""
    assert "149e95830ccf848ff20a2c4da824b74237c5229ddb3fac7be82eaec27041a7d0" in TEXT      # Supplement chapter 164 page
    assert "f5ce9d0c8d1a8e3fc4be839304bbad2646fbce4d2807ff3cf42e0a546bfbb5ea" in TEXT      # titles page


def test_the_supplement_page_is_now_a_snapshot_of_the_five_sections_cut_from_it_and_the_hash_still_names_it():
    for n in FROM_SUPPLEMENT:
        raw = (ROOT / "_meta" / "snapshots" / f"ct-statute-{n}.html").read_bytes()
        assert hashlib.sha256(raw).hexdigest() == "149e95830ccf848ff20a2c4da824b74237c5229ddb3fac7be82eaec27041a7d0", n


def test_no_section_cut_from_the_chapter_page_is_one_the_supplement_prints():
    """The Supplement prints only the sections the 2025 sessions amended, repealed or added: a section it prints is not
    current in the chapter page, so it must be cut from the Supplement (the five of FROM_SUPPLEMENT: three it amends, two it adds) or left out."""
    raw = (ROOT / "_meta" / "snapshots" / "ct-statute-10-21j.html").read_bytes().decode("utf-8", "replace")
    printed = set(re.findall(r'class="catchln" id="sec_(10-[0-9a-z]+)"', raw))
    assert printed >= set(FROM_SUPPLEMENT) and len(printed) == 43
    assert not printed & set(SECTIONS)


def test_every_held_section_prints_a_cte_term_in_its_own_text_not_only_in_its_history_note():
    """The inclusion test (_meta/domain.yml): a provision counts as CTE when it uses a term of cte_terms."""
    terms = yaml.safe_load((ROOT / "_meta" / "domain.yml").read_text(encoding="utf-8"))["cte_terms"]
    for s in STATUTES:
        if _number(s) in HELD_BY_THE_RULE_ALONE:   # owner decision 2026-12-09: the apprenticeship rule alone decides, not the term test
            continue
        if s["id"] == "ct-statute-10-65":      # seeded 2026-12-04 (#99): its body names "agricultural science and technology
            continue                           # education centers" and prints "vocational" only in its History note; the owner's call
        text = (ROOT / "_meta" / "snapshots" / f"{s['id']}.txt").read_text(encoding="utf-8")
        body = "\n".join(l for l in text.splitlines() if not l.startswith("History:") and not l.startswith("Cited"))
        assert any(t in body if t.isupper() else t.lower() in body.lower() for t in terms), s["id"]


def test_a_cut_that_ends_at_a_range_of_repealed_sections_does_not_print_the_range():
    for n, end in [("10-95a", "Secs. 10-95b to 10-95d."), ("10-95u", "Secs. 10-96 to 10-96b."),
                   ("10-99", "Secs. 10-99a to 10-99d."), ("10-99i", "Secs. 10-100 to 10-108.")]:
        text = (ROOT / "_meta" / "snapshots" / f"ct-statute-{n}.txt").read_text(encoding="utf-8")
        assert "repealed" not in text.splitlines()[-1] and "Secs. " not in text, n


def test_left_out_counts_the_other_chapter_sections_as_remeasured_and_names_the_sections_not_seeded():
    assert "57 other sections" in LEFT_OUT and "10-16p" in LEFT_OUT
    assert "34 of the 57" in LEFT_OUT                       # seeded 2026-12-05 by owner decision; the other 23 stay left out
    for n in ["10-15d", "10-55", "10-76q", "10-94e"]:         # passing mentions, not CTE instruments
        assert n in LEFT_OUT
    for n in ["10-21", "10-95f", "10-98"]:                   # repealed, or a name substitution
        assert n in LEFT_OUT
    assert not re.search(r"seeded later, they need the Supplement", LEFT_OUT)


def test_the_two_sections_new_in_the_supplement_are_held_by_owner_ruling_and_cut_from_the_supplement_page():
    held = {_number(s): s for s in STATUTES}
    for n, end in [("10-95v", "Sec. 10-95w."), ("10-95w", "Sec. 10-98b.")]:
        s = held[n]
        assert s["url"] == SUPPLEMENT and s["slice"] == {"section_start": f"Sec. {n}.", "section_end_before": end}
        assert "Technical Education and Career System" in (ROOT / "_meta" / "snapshots" / f"{s['id']}.txt").read_text(encoding="utf-8")
    assert "owner ruling 2026-12-05" in LEFT_OUT and "10-95v" in LEFT_OUT and "10-95w" in LEFT_OUT
    assert "not seeded because the owner's approval named the 57 sections" not in LEFT_OUT


def test_10_76q_stays_out_by_owner_ruling_with_the_address_of_the_page_that_prints_it():
    item = next(" ".join(i["text"].split()) for i in SEED["left_out"] if "10-76q" in i["text"] and "owner ruling 2026-12-05" in i["text"])
    assert "/current/pub/chap_164.htm" in item and "special education" in item


def test_the_apprenticeship_scope_open_question_is_closed_by_the_rule_and_cites_it():
    assert "OPEN QUESTION FOR THE OWNER: the apprenticeship scope" not in LEFT_OUT
    assert "apprenticeship scope rule" in LEFT_OUT and "_meta/domain.yml" in LEFT_OUT
    assert {"10-21j", "10-21n"} <= {_number(s) for s in STATUTES}
    flat = " ".join(LEFT_OUT.split())
    assert "left out on the term test" not in flat and "owner to confirm" not in flat
    assert "Left out under it" not in flat


def test_10_21k_and_10_21p_are_held_by_the_rule_alone_each_cut_from_the_held_chapter_page_with_the_deciding_sentence():
    held = {_number(s): s for s in STATUTES}
    for n, end, sentence in [
            ("10-21k", "Sec. 10-21l.", "on-site and apprenticeship training, and (iii) course credit"),
            ("10-21p", "Sec. 10-21q.", "incorporates a preapprenticeship program in the curriculum for grades nine to twelve")]:
        s = held[n]
        assert s["url"] == CHAPTER and s["slice"] == {"section_start": f"Sec. {n}.", "section_end_before": end}
        assert "work-based-learning" in s["tags"] and "level-secondary" in s["tags"]
        assert "apprenticeship scope rule" in s["why_relevant"] and "2026-12-09" in s["why_relevant"]
        assert sentence in (ROOT / "_meta" / "snapshots" / f"{s['id']}.txt").read_text(encoding="utf-8")
        assert " ".join(s["why_relevant"].split()).count(sentence) == 1, n
    assert "10-21k" in LEFT_OUT and "10-21p" in LEFT_OUT and "owner decision 2026-12-09" in LEFT_OUT
