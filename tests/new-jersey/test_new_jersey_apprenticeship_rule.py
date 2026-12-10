"""Seam: the New Jersey seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "new-jersey.yml").read_text(encoding="utf-8"))
SOURCES = {s["id"]: s for s in SEED["sources"]}
LEFT_OUT = " ".join(" ".join(i["text"].split()) for i in SEED["left_out"])
PAGE = (ROOT / "_meta" / "snapshots" / "nj-cte-program-of-study-page.html").read_text(encoding="utf-8")


def test_the_registered_apprenticeship_verification_instructions_are_held_from_the_address_the_held_page_prints():
    s = SOURCES["nj-cte-pos-usdol-ra-verification"]
    assert not s.get("stub") and s["format"] == "pdf" and s["doc_type"] == "procedure"
    assert s["url"].startswith("https://www.nj.gov") and s["url"].endswith("/education/cte/secondary/docs/USDOL_RA_verification_CTE_POS.pdf")
    path = s["url"].split("www.nj.gov", 1)[1]
    assert f'href="{path}"' in PAGE                      # the address is printed on the held CTE Program of Study page
    assert {"program-approval", "work-based-learning", "level-secondary"} <= set(s["tags"])
    assert "apprenticeship scope rule" in s["why_relevant"] and "2026-12-09" in s["why_relevant"]
    text = (ROOT / "_meta" / "snapshots" / "nj-cte-pos-usdol-ra-verification.txt").read_text(encoding="utf-8")
    assert "verify the use of a USDOL Registered Apprenticeship for meeting" in text and "CTE POS" in text


def test_the_left_out_item_for_the_link_no_longer_says_apprenticeship_is_in_no_corpus_and_records_the_request():
    assert "owner decision 2026-12-09" in LEFT_OUT
    assert "Registered Apprenticeship Verification Instructions' (PDF): registered apprenticeship, in no corpus" not in LEFT_OUT
    assert "nj-cte-pos-usdol-ra-verification" in LEFT_OUT
