"""Seam: src.states.check_identity and src.states.to_text over the committed Virginia seed list and snapshots.
An identity check that accepts another seeded document's text checks nothing for a URL typo or a sibling page served at
the URL (docs/spec.md, Corpus rules 10); and a stub held for a shared-reader gap must keep showing that gap, so the
test fails (and the stub can be lifted) when the shared reader is fixed."""
from pathlib import Path

import pytest
import yaml

from src import states

ROOT = Path(__file__).resolve().parent.parent.parent
ENTRIES = yaml.safe_load((ROOT / "_meta" / "sources" / "virginia.yml").read_text(encoding="utf-8"))["sources"]
SEED = [s for s in ENTRIES if not s.get("stub") and not s.get("watch_only")]
SNAP = ROOT / "_meta" / "snapshots"
TEXTS = {s["id"]: (SNAP / f"{s['id']}.txt").read_text(encoding="utf-8") for s in SEED}


def siblings(src, other):
    """The three slices of Standard 1 print the same section heading: the cut, not the heading, tells them apart."""
    return src.get("slice") and other.get("slice") and src["url"] == other["url"]


@pytest.mark.parametrize("src", SEED, ids=lambda s: s["id"])
def test_an_entry_accepts_its_own_text_and_no_other_document(src):
    states.check_identity(src, TEXTS[src["id"]], src.get("format"))
    accepted = []
    for other in SEED:
        if other["id"] == src["id"] or siblings(src, other):
            continue
        try:
            states.check_identity(src, TEXTS[other["id"]], src.get("format"))
            accepted.append(other["id"])
        except ValueError:
            pass
    assert accepted == []


def _plan_text(block):
    return states.to_text((SNAP / f"va-perkins-plan-{block}.html").read_bytes(), "html", "perkins_plan",
                          jurisdiction="virginia", host="wioaplans.dol.gov")


@pytest.mark.parametrize("block", "bcd")
def test_a_stubbed_plan_block_keeps_its_snapshot(block):
    entry = next(s for s in ENTRIES if s["id"] == f"va-perkins-plan-{block}")
    assert entry["stub"] is True and (SNAP / f"va-perkins-plan-{block}.html").is_file()


def test_blocks_b_and_c_still_leave_plan_guide_prompt_lines_in_the_text():
    b, c = _plan_text("b").splitlines(), _plan_text("c").splitlines()
    assert "II.B.2.c. Describe how the eligible agency will-" in b
    assert any(l.startswith("II.C.4. Provide the specific dollar allocations") for l in c)
    assert any(l.startswith("II.C.8. If the eligible agency will award reserve funds") for l in c)


def test_block_d_still_loses_a_line_that_is_virginias_own():
    raw = (SNAP / "va-perkins-plan-d.html").read_text(encoding="utf-8")
    line = "The percentage of CTE concentrators graduating from high school having participated in work-based learning."
    assert line in raw                       # the state printed it under Core Indicator 5S3 ...
    assert line not in _plan_text("d")       # ... and the shared reader drops it as a repeat of the Plan Guide's wording


def test_block_b_still_cuts_words_from_a_bullet_that_is_virginias_own():
    raw = (SNAP / "va-perkins-plan-b.html").read_text(encoding="utf-8")
    assert "Preparation for nontraditional fields in current and emerging professions" in raw
    assert "Preparation for nontraditional fields in current and emerging professions" not in _plan_text("b")


def test_block_a_keeps_every_word_of_virginias_answer():
    # the block that is a document: every line the reader leaves out is a Plan Guide prompt line (II.A.1 to II.A.3)
    from src import dol_portal
    raw = (SNAP / "va-perkins-plan-a.html").read_bytes()
    all_lines = dol_portal.portal_to_text(raw, None).splitlines()
    kept = set(_plan_text("a").splitlines())
    dropped = [l for l in all_lines if l not in kept]
    assert [l[:7] for l in dropped] == ["II.A.1.", "II.A.2.", "II.A.3."]
