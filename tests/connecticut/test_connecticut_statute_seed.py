"""Seam: the statute entries of _meta/sources/connecticut.yml against the reader in src/states/connecticut.py."""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "connecticut.yml").read_text(encoding="utf-8"))
STATUTES = [s for s in SEED["sources"] if s["doc_type"] == "statute"]
SECTIONS = ["10-20a", "10-21a", "10-21g", "10-64", "10-65", "10-65b"]


def test_the_six_sections_are_held_not_stubbed_and_are_cut_from_one_chapter_page():
    assert [s["citation"].rsplit(" ", 1)[1] for s in STATUTES] == SECTIONS
    for s in STATUTES:
        assert not s.get("stub") and "stub_reason" not in s and s["format"] == "html", s["id"]
        assert s["url"] == "https://www.cga.ct.gov/current/pub/chap_164.htm", s["id"]


def test_each_slice_opens_at_its_own_heading_and_stops_at_a_different_sections_heading():
    for s in STATUTES:
        number = s["citation"].rsplit(" ", 1)[1]
        assert s["slice"]["section_start"] == f"Sec. {number}."
        end = re.fullmatch(r"Sec\. (10-[0-9a-z]+)\.", s["slice"]["section_end_before"])
        assert end and end.group(1) != number, s["id"]


def test_the_verification_fields_stay_empty():
    assert not any(k in s for s in SEED["sources"] for k in ("last_verified", "verified_by"))


def test_the_header_and_left_out_no_longer_say_the_legislatures_host_refuses():
    text = (ROOT / "_meta" / "sources" / "connecticut.yml").read_text(encoding="utf-8")
    assert "failed the Fetcher's TLS verification" not in text
    assert "could not be fetched through the Fetcher" not in text
    assert "www.cga.ct.gov could not be fetched" not in text
