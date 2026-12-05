"""Seam: src.ingest.derive (bytes to the committed text, with the identity check) for a General Assembly statute PDF, driven by
North Carolina's real seed entries. tests/fixtures/north-carolina/ holds the unchanged bytes fetched 2026-12-04 through the corpus
Fetcher: Article 6C of Chapter 115C (article-6c.pdf, 6 pages) and G.S. 115C-81.10 (gs-115c-81-10.pdf, 1 page)."""
from pathlib import Path

import pytest
import yaml

from src import ingest

ROOT = Path(__file__).resolve().parent.parent.parent
FIX = ROOT / "tests" / "fixtures" / "north-carolina"
SEED = {s["id"]: s for s in yaml.safe_load((ROOT / "_meta" / "sources" / "north-carolina.yml").read_text(encoding="utf-8"))["sources"]}
ART_6C = (FIX / "article-6c.pdf").read_bytes()
SEC_81_10 = (FIX / "gs-115c-81-10.pdf").read_bytes()


def test_an_article_is_every_section_the_general_assembly_prints_for_it_in_order():
    fmt, text = ingest.derive(SEED["nc-gs-115c-art-6c"], ART_6C)
    assert fmt == "pdf" and text.lstrip().startswith("Article 6C.")
    first, second, third = (text.index(f"§ 115C‑64.{n}.") for n in (15, 16, 17))
    assert first < second < third
    assert text.rstrip().endswith("s. 7.43.)\n\nNC General Statutes - Chapter 115C Article 6C                                                  6")


def test_a_section_pdf_is_the_cited_section_when_it_prints_that_sections_heading_with_its_non_breaking_hyphen():
    _, text = ingest.derive(SEED["nc-gs-115c-81-10"], SEC_81_10)
    assert "§ 115C‑81.10. Career and technical education." in text
    assert "The integration of academic and career and technical education." in text


def test_another_sections_bytes_are_refused_for_the_entry():
    with pytest.raises(ValueError, match="not the cited instrument"):
        ingest.derive(SEED["nc-gs-115c-81-10"], ART_6C)
    with pytest.raises(ValueError, match="not the cited instrument"):
        ingest.derive(SEED["nc-gs-115c-art-6c"], SEC_81_10)


def test_a_statute_gets_no_effective_date_here_because_each_section_prints_its_amending_acts_dates():
    from src import states
    _, text = ingest.derive(SEED["nc-gs-115c-art-6c"], ART_6C)
    assert states.effective_date(text, "statute", "north-carolina") is None


SEC_115D_1 = (FIX / "gs-115d-1.pdf").read_bytes()          # fetched 2026-12-04 (https://www.ncleg.gov/.../Chapter_115D/GS_115D-1.pdf)
SEC_174_25 = (FIX / "gs-115c-174-25.pdf").read_bytes()     # fetched 2026-12-04 (https://www.ncleg.gov/.../Chapter_115C/GS_115C-174.25.pdf)


def test_the_community_colleges_purpose_section_says_their_major_purpose_is_vocational_and_technical_education():
    _, text = ingest.derive(SEED["nc-gs-115d-1"], SEC_115D_1)
    assert "§ 115D‑1. Statement of purpose." in text
    assert "the offering of vocational and technical education" in text
    assert SEED["nc-gs-115d-1"]["doc_type"] == "statute" and "level-postsecondary" in SEED["nc-gs-115d-1"]["tags"]


def test_the_workkeys_section_requires_the_tests_for_students_who_complete_a_cte_concentration():
    _, text = ingest.derive(SEED["nc-gs-115c-174-25"], SEC_174_25)
    assert "all students who complete a concentration in career and technical education courses" in text
    with pytest.raises(ValueError, match="not the cited instrument"):
        ingest.derive(SEED["nc-gs-115c-174-25"], SEC_115D_1)


def test_the_seed_holds_no_stub_for_an_instrument_that_fails_the_inclusion_test_or_is_spent():
    stubs = {i for i, s in SEED.items() if s.get("stub")}
    assert "nc-gs-115c-81-12" not in SEED and "nc-ewic-2023-appropriations" not in SEED
    assert stubs == {"nc-perkins-plan", "nc-sbe-policy-cted-004", "nc-hs-cc-cte-articulation-policies"}
