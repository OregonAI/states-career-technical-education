"""Seam: the committed seed list `_meta/sources/missouri.yml`. A statute entry's id, citation and url must name the
same section (the ingester's identity check then proves the page is that section), and a stub must say why."""
from pathlib import Path

import yaml

SEED = Path(__file__).resolve().parent.parent.parent / "_meta" / "sources" / "missouri.yml"


def entries():
    return yaml.safe_load(SEED.read_text(encoding="utf-8"))["sources"]


def section_problems(sources):
    out = []
    for s in sources:
        if s["doc_type"] != "statute" or s.get("watch_only") or s.get("stub"):
            continue
        number = s["citation"].removeprefix("RSMo ")
        if s["id"] != "mo-rsmo-" + number.replace(".", "-"):
            out.append(f"{s['id']}: id does not name {number}")
        if s["url"] != f"https://revisor.mo.gov/main/OneSection.aspx?section={number}":
            out.append(f"{s['id']}: url does not name {number}")
        if not s["title"].startswith(number + ". "):
            out.append(f"{s['id']}: title does not open on {number}")
    return out


def test_every_statute_entry_names_one_section_in_its_id_citation_url_and_title():
    assert section_problems(entries()) == []


def test_the_check_fails_on_an_entry_whose_url_names_another_section():
    broken = [dict(e) for e in entries() if e["id"] == "mo-rsmo-178-420"]
    broken[0]["url"] = "https://revisor.mo.gov/main/OneSection.aspx?section=178.430"
    assert section_problems(broken) == ["mo-rsmo-178-420: url does not name 178.420"]


def test_every_stub_gives_a_reason_and_an_issuer_and_has_no_document():
    root = SEED.parent.parent.parent
    for s in entries():
        if s.get("stub"):
            assert s["stub_reason"].strip() and s["issuing_body"].strip(), s["id"]
            assert not list(root.glob(f"*/missouri/{s['id']}.md")), s["id"]
