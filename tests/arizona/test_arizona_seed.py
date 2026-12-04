"""Seam: the Arizona seed list (_meta/sources/arizona.yml) against the Arizona hooks: every statute entry is one the
identity check can read, and its id is its section number."""
from pathlib import Path

import yaml

from src.states import arizona

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "arizona.yml").read_text(encoding="utf-8"))["sources"]
STATUTES = [s for s in SEED if s["doc_type"] == "statute" and not s.get("watch_only")]


def test_every_seeded_statute_cites_a_section_and_its_id_and_url_name_the_same_section():
    assert STATUTES
    for s in STATUTES:
        m = arizona._CITE.fullmatch(s["citation"])
        assert m, s["id"]
        number = m.group(1)
        assert s["id"] == "az-ars-" + number.replace(".", "-"), s["id"]
        title, rest = number.split("-")[0], number.split("-")[1]
        sec, _, sub = rest.partition(".")
        assert s["url"] == f"https://www.azleg.gov/ars/{title}/{int(sec):05d}" + (f"-{sub}" if sub else "") + ".htm"


def test_only_a_sliced_entry_cites_below_the_section():
    for s in STATUTES:
        assert bool(arizona._CITE.fullmatch(s["citation"]).group(2)) == ("slice" in s), s["id"]


def test_no_arizona_entry_sets_a_date_that_was_not_read():
    assert all(not s.get("last_verified") and not s.get("verified_by") for s in SEED)
