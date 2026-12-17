"""Seam: the seed files and the held documents of Maryland and the District of Columbia. By the owner's ruling of 2026-12-16
no page of regs.maryland.gov or code.dccouncil.gov is a source or a watch entry: the regulations, the order and the Code
sections are read from the official bulk downloads, each file pinned to a full commit."""
import re
from pathlib import Path
from urllib.parse import urlsplit

import yaml

ROOT = Path(__file__).resolve().parent.parent
SCRAPED = {"regs.maryland.gov", "code.dccouncil.gov"}
MD_COMMIT = "24036759808448b5626880d37ff6ab49d16b06e8"      # the commit whose license.md dedicates the content to the public domain from 2026-12-16
DC_COMMIT = "16f4863fb21ba899769dd630c2f2c3747a599c16"


def entries(state):
    return yaml.safe_load((ROOT / "_meta" / "sources" / f"{state}.yml").read_text(encoding="utf-8"))["sources"]


def test_no_seed_entry_or_watch_entry_of_either_state_is_on_a_site_that_asks_not_to_be_scraped():
    for state in ("maryland", "district-of-columbia"):
        bad = [e["id"] for e in entries(state) if urlsplit(e["url"]).hostname in SCRAPED]
        assert bad == [], f"{state}: entries still on a scraped host: {bad}"


def test_every_regulation_order_and_code_section_is_a_file_of_the_bulk_repository_pinned_to_its_full_commit():
    md = [e for e in entries("maryland") if e["doc_type"] in ("rule", "executive_order")]
    dc = [e for e in entries("district-of-columbia") if e["id"].startswith("dc-code-")]
    assert len(md) >= 13 and len(dc) >= 11
    for e in md:
        assert re.fullmatch(rf"https://raw\.githubusercontent\.com/maryland-dsd/law-xml-codified/{MD_COMMIT}/us/md/exec/comar/[\dA]+/\d\d/\d+\.xml",
                            e["url"]), e["id"]
        assert e["format"] == "xml" and set(e["slice"]) == {"section_start", "section_end_before"}, e["id"]
    for e in dc:
        assert re.fullmatch(rf"https://raw\.githubusercontent\.com/DCCouncil/law-xml-codified/{DC_COMMIT}/us/dc/council/code/titles/38/sections/[\d.-]+\.xml",
                            e["url"]), e["id"]
        assert e["format"] == "xml", e["id"]


def test_no_held_document_of_either_state_has_a_source_url_on_those_sites_and_no_html_snapshot_of_them_is_kept():
    for path in list((ROOT / "rules" / "maryland").glob("*.md")) + list((ROOT / "executive-orders" / "maryland").glob("*.md")) \
            + list((ROOT / "statutes" / "district-of-columbia").glob("*.md")):
        url = re.search(r"(?m)^source_url: (\S+)", path.read_text(encoding="utf-8")).group(1)
        assert urlsplit(url).hostname not in SCRAPED, path.name
    for sid in [e["id"] for e in entries("maryland") + entries("district-of-columbia") if e["url"].endswith(".xml") and "githubusercontent" in e["url"]]:
        assert not (ROOT / "_meta" / "snapshots" / f"{sid}.html").exists(), sid
        assert (ROOT / "_meta" / "snapshots" / f"{sid}.xml").is_file(), sid


def test_the_seed_headers_and_left_out_items_record_the_ruling_and_the_hand_check_that_replaces_the_watch_entries():
    md = (ROOT / "_meta" / "sources" / "maryland.yml").read_text(encoding="utf-8")
    dc = (ROOT / "_meta" / "sources" / "district-of-columbia.yml").read_text(encoding="utf-8")
    assert "checked for by hand" in md and "2026-12-16" in md
    assert "checked for by hand" in dc and "2026-12-16" in dc
