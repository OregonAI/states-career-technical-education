"""Seam: the Virginia seed list against the apprenticeship scope rule (_meta/domain.yml, applied 2026-12-09)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "virginia.yml").read_text(encoding="utf-8"))
SOURCES = {s["id"]: s for s in SEED["sources"]}
LEFT_OUT = " ".join(" ".join(i["text"].split()) for i in SEED["left_out"])
CHAPTER_PAGE_LINK = "/vacode/title23.1/chapter29/section23.1-2907.2/"


def test_23_1_2907_2_is_held_as_a_whole_section_at_the_address_the_chapter_page_printed():
    s = SOURCES["va-code-23-1-2907-2"]
    assert not s.get("stub") and s["format"] == "html" and s["doc_type"] == "statute"
    assert s["url"] == "http://law.lis.virginia.gov" + CHAPTER_PAGE_LINK and "slice" not in s
    assert {"work-based-learning", "level-postsecondary"} <= set(s["tags"])
    assert "apprenticeship scope rule" in s["why_relevant"] and "2026-12-09" in s["why_relevant"]
    text = (ROOT / "_meta" / "snapshots" / "va-code-23-1-2907-2.txt").read_text(encoding="utf-8")
    assert text.startswith("§ 23.1-2907.2. Registered apprenticeships; uniform instruction.")
    assert "shall develop and deliver uniform, related instruction for registered apprenticeships" in text


def test_the_left_out_item_no_longer_says_the_section_is_out_on_the_term_test():
    assert "was held in the first build and is out" not in LEFT_OUT
    assert "The owner may add a term" not in LEFT_OUT
    assert "va-code-23-1-2907-2" in LEFT_OUT and "owner decision 2026-12-09" in LEFT_OUT
