"""Seams: src.states.to_text and src.states.check_identity for a Perkins block on the DOL WIOA State Plan Portal.
Catches: the federal prompt left in (printed by the portal or pasted into the answer), the state's own words lost, a
page that is another plan or another block accepted as the cited one. Misses: the portal's layout changing (the
shared reader's own tests, tests/test_dol_portal.py, own that).

The fixtures are real bytes fetched on 2026-12-04: the span from the plan title to the end of the article on
https://wioaplans.dol.gov/node/689141 (block d) and /node/688286 (block a) of 'South Dakota PYs 2026-2027 (Mod)'."""
from pathlib import Path

import pytest

from src import states

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "south-dakota"
BLOCK_D = (FIX / "dol-plan-d.html").read_bytes()
BLOCK_A = (FIX / "dol-plan-a.html").read_bytes()

SRC_D = {"id": "sd-perkins-plan-d", "jurisdiction": "south-dakota", "doc_type": "perkins_plan",
         "url": "https://wioaplans.dol.gov/node/689141", "title": "d. Accountability for Results", "identity_text": "Plan: South Dakota PYs 2026-2027 (Mod)"}


def plan(raw):
    return states.to_text(raw, "html", "perkins_plan", jurisdiction="south-dakota", host="wioaplans.dol.gov")


def test_a_block_is_the_names_the_page_prints_then_the_states_narrative():
    lines = plan(BLOCK_D).splitlines()
    assert lines[:5] == ["Plan: South Dakota PYs 2026-2027 (Mod)",
                         "Section: Perkins Career and Technical Education Program",
                         "Narrative: d.", "d. Accountability for Results", "1. Accountability for Results"]
    assert lines[5].startswith("South Dakota will measure the percent of students graduating from high school who have participated in work-based learning")


def test_the_federal_prompt_is_left_out_whether_the_portal_prints_it_or_the_state_pasted_it():
    text = plan(BLOCK_D)
    assert "Identify and include at least one (1) of the following indicators" not in text
    assert "Provide the eligible agency’s measurement definition" not in text
    assert "Describe the procedure the eligible agency adopted for determining State determined levels" not in text
    assert "Located in:" not in text


def test_the_states_own_text_is_kept_whole_including_a_table_and_a_public_comment():
    text = plan(BLOCK_D)
    assert "Indicator | State Indicator Level of Performance 2022-2023 | Average Performance for 2022 and 2023 | 2024 - 2025 Proposed Targets" in text
    assert "1S1 On-Time Graduation | 84.2 | 94.86 | 94.87" in text
    assert "The department appreciates Ms. Keffeler’s comment on the proposed trajectories." in text
    assert "Public comments were taken via email at DOECTE@state.sd.us or via mail at the SD DOE address." in text


def test_a_prompt_the_state_pasted_into_its_answer_is_dropped_and_its_answer_kept():
    lines = plan(BLOCK_A).splitlines()
    assert not any(l.startswith("1. Describe how the State plan was developed in consultation") for l in lines)
    assert not any("Consistent with section 122(e)(1) of Perkins V, each eligible agency must develop" in l for l in lines)
    assert "The South Dakota Department of Education (SD DOE) conducted stakeholder consultation in several stages." in lines


def test_a_block_is_the_cited_one_when_it_prints_the_plan_the_letter_and_the_title():
    text = plan(BLOCK_D)
    assert states.check_identity(SRC_D, text, "html") is None


def test_another_block_is_refused_as_the_cited_one():
    with pytest.raises(ValueError, match="narrative: d\\."):
        states.check_identity(SRC_D, plan(BLOCK_A), "html")


def test_another_plan_is_refused_as_the_cited_one():
    other = plan(BLOCK_D).replace("South Dakota PYs 2026-2027 (Mod)", "South Dakota PYs 2024-2027", 1)
    with pytest.raises(ValueError, match="plan: south dakota pys 2026-2027 \\(mod\\)"):
        states.check_identity(SRC_D, other, "html")


def test_a_page_without_the_cited_title_is_refused_even_when_plan_section_and_letter_match():
    text = plan(BLOCK_D)
    without_title = "\n".join(l for l in text.splitlines() if l != SRC_D["title"])
    assert "Narrative: d." in without_title
    with pytest.raises(ValueError, match="accountability for results"):
        states.check_identity(SRC_D, without_title, "html")


# The Department of Education's CTE teacher certification page (https://doe.sd.gov/cte/CTEcertification.aspx),
# fetched whole on 2026-12-04: a page of routes with ARSD citations, wrapped in site navigation.
CERT = (FIX / "doe-cte-certification.html").read_bytes()


def cert(raw=CERT):
    return states.to_text(raw, "html", "procedure", jurisdiction="south-dakota", host="doe.sd.gov")


def test_the_certification_page_is_the_routes_text_without_the_site_chrome():
    lines = cert().splitlines()
    assert lines[0] == "South Dakota CTE Teacher Certification Routes"
    assert "CTE DEGREE Program ARSD 24:28:06:10" in lines
    assert "- 4,000 hours of validated work experience within the previous five calendar years" in lines
    assert "- 3 credits of South Dakota Indian Studies (SDCL 13-1-48)" in lines
    assert lines[-1] == "To apply for ALL Certificates, go to: doe.sd.gov/certification."
    text = "\n".join(lines)
    assert "A-Z Index" not in text and "Related Sites" not in text and "Open SD" not in text


def test_a_page_that_is_not_the_certification_routes_is_refused():
    with pytest.raises(ValueError, match="South Dakota CTE Teacher Certification Routes"):
        cert(CERT.replace(b"South Dakota CTE Teacher Certification Routes", b"Something else"))
