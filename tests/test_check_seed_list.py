"""Seam: src.check_seed_list.check(manifest, domain) -> list of error strings, check_seed_dir and main().
Each test states one rule the seed list owes the owner who approves it."""
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from src import check_seed_list as c

ROOT = Path(__file__).resolve().parent.parent

DOMAIN = {
    "instrument_types": {"statute": "x", "rule": "y", "perkins_plan": "z"},
    "tags": {"governance": "x", "funding": "y", "level-secondary": "a", "level-postsecondary": "b",
             "level-adult": "c", "level-middle-grades": "d"},
}
LEFT = [{"text": "Nothing else found on the official page."}]


def entry(**kw):
    base = {
        "id": "or-ors-344", "url": "https://example.gov/x", "format": "html",
        "citation": "ORS ch. 344", "title": "Vocational Rehabilitation",
        "doc_type": "statute", "jurisdiction": "oregon", "tags": ["governance", "level-postsecondary"],
        "why_relevant": "State CTE statute.",
    }
    base.update(kw)
    return base


def errs(*entries):
    return c.check({"sources": list(entries)}, DOMAIN)


def write_state(d, state, entries, left_out=LEFT, **extra):
    doc = {"sources": entries, **extra}
    if left_out is not None:
        doc["left_out"] = left_out
    (d / f"{state}.yml").write_text(yaml.safe_dump(doc))


def seed_errs(tmp_path, domain=DOMAIN):
    return c.check_seed_dir(tmp_path, domain)


# ---- the scaffold has zero states: that is a pass, a missing directory is not ----

def test_a_seed_directory_with_no_state_file_passes_with_zero_entries(tmp_path):
    (tmp_path / "README.md").write_text("the key reference")
    manifest, errors = seed_errs(tmp_path)
    assert errors == [] and manifest == {"sources": []}


def test_a_missing_seed_directory_fails_so_a_deleted_one_cannot_pass(tmp_path):
    _, errors = seed_errs(tmp_path / "nope")
    assert errors and "nope" in errors[0]


def test_a_state_file_with_no_entries_fails(tmp_path):
    (tmp_path / "oregon.yml").write_text(yaml.safe_dump({"sources": [], "left_out": LEFT}))
    assert any("oregon.yml" in m and "no entries" in m for m in seed_errs(tmp_path)[1])


def test_the_repos_own_seed_directory_passes_whatever_states_it_holds():
    # The count is not pinned: the first state's PR adds a seed file and must not have to edit this test.
    r = subprocess.run([sys.executable, "-m", "src.check_seed_list", "--check"],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
    n = sum(len(yaml.safe_load(f.read_text())["sources"]) for f in (ROOT / "_meta" / "sources").glob("*.yml"))
    assert f"seed list ok: {n} entries" in r.stdout


# ---- one entry ----

def test_valid_entry_passes():
    assert errs(entry()) == []


def test_missing_or_empty_required_field_is_named():
    for f in ("id", "url", "format", "citation", "title", "doc_type", "jurisdiction", "tags", "why_relevant"):
        bad = entry()
        del bad[f]
        assert any(f in m for m in errs(bad)), f
    assert any("title" in m for m in errs(entry(title=" ")))
    assert errs(entry(tags=[]))


def test_doc_type_outside_domain_fails_and_the_new_type_is_allowed():
    assert any("doc_type" in m for m in errs(entry(doc_type="agreement")))
    all_levels = ["governance", "level-secondary", "level-postsecondary", "level-adult", "level-middle-grades"]
    assert errs(entry(doc_type="perkins_plan", tags=all_levels)) == []


def test_unknown_tag_fails():
    assert any("'nope'" in m for m in errs(entry(tags=["nope", "level-secondary"])))


def test_a_document_must_carry_a_level_tag_but_a_watched_index_page_need_not():
    assert any("level" in m for m in errs(entry(tags=["governance"])))
    assert errs(entry(tags=["governance"], watch_only=True)) == []


LEVELS = ["level-secondary", "level-postsecondary", "level-adult", "level-middle-grades"]


def test_a_perkins_plan_carries_all_four_level_tags_and_a_watched_plan_page_need_not():
    plan = dict(doc_type="perkins_plan")
    for missing in LEVELS:
        tags = ["governance"] + [lv for lv in LEVELS if lv != missing]
        assert any(missing in m for m in errs(entry(tags=tags, **plan))), missing
    assert errs(entry(tags=["governance", *LEVELS], **plan)) == []
    assert errs(entry(tags=["governance", "level-secondary"], watch_only=True, **plan)) == []
    assert errs(entry(tags=["governance", "level-secondary"])) == []     # other types: one level is enough


def test_a_stub_needs_a_reason_and_still_names_its_level():
    assert any("stub_reason" in m for m in errs(entry(stub=True)))
    assert errs(entry(stub=True, stub_reason="Not public.", issuing_body="State Board")) == []
    assert any("level" in m for m in errs(entry(tags=["funding"], stub=True, stub_reason="Not public.",
                                                issuing_body="State Board")))


def test_a_stub_names_its_issuing_body_and_other_entries_need_not():
    assert any("issuing_body" in m for m in errs(entry(stub=True, stub_reason="Not public.")))
    assert any("issuing_body" in m for m in errs(entry(stub=True, stub_reason="Not public.", issuing_body="  ")))
    assert not any("issuing_body" in m for m in errs(entry()))


def test_stub_and_watch_only_are_true_booleans_and_exclusive():
    assert errs(entry(watch_only="yes"))
    assert errs(entry(stub=False, stub_reason="x"))
    assert any("exclusive" in m for m in errs(entry(stub=True, stub_reason="x", watch_only=True)))


def test_bad_url_and_undeclared_format_fail():
    assert any("http" in m for m in errs(entry(url="ftp://x")))
    assert any("format" in m for m in errs(entry(format="rtf")))
    assert errs(entry(format="doc", stub=True, stub_reason="Word-only source",
                      issuing_body="State Board")) == []


def test_duplicate_id_and_duplicate_url_fail():
    other = entry(id="or-other")
    assert any("duplicate id" in m for m in errs(entry(), entry(url="https://example.gov/y")))
    assert any("duplicate url" in m for m in errs(entry(), other))


def test_stubs_may_share_a_url_that_holds_every_states_record():
    """ED's Perkins Web Portal is one log-in page for every state's cover page, assurances and budget,
    so each state stubs the same url. A stub has no document, so two stubs cannot put one instrument in
    the corpus twice, which is what the duplicate-url rule prevents."""
    portal = dict(url="https://perkins.ed.gov/", stub=True, stub_reason="log-in portal",
                  issuing_body="U.S. Department of Education")
    assert errs(entry(id="or-portal", **portal), entry(id="mn-portal", **portal)) == []


def test_a_url_shared_by_a_stub_and_a_document_is_still_a_duplicate():
    stub = entry(id="or-stub", stub=True, stub_reason="refused", issuing_body="State Board")
    assert any("duplicate url" in m for m in errs(stub, entry(id="or-doc")))
    assert any("duplicate url" in m for m in errs(entry(id="or-doc"), stub))


# ---- the one slice shape the shared check knows: a section range ----

RNG = {"section_start": "12", "section_end_before": "13"}


def test_a_section_range_slice_is_allowed_and_keeps_its_rules():
    assert errs(entry(slice=RNG)) == []
    for bad in ({"section_start": "12"}, {"section_end_before": "13"},
                {"section_start": "12", "section_end_before": ""},
                {"section_start": 12, "section_end_before": "13"},
                {"section_start": "12", "section_end_before": "13", "article": "1"},
                {"article": "73"}, {"code": "GOV", "section": "1"}):
        assert any("slice" in m for m in errs(entry(slice=bad))), bad


def test_slices_of_one_file_need_different_ranges_and_an_unsliced_entry_shares_no_url():
    a = entry(url="https://example.gov/t.htm", slice={"section_start": "1", "section_end_before": "2"})
    b = dict(a, id="other", slice={"section_start": "2", "section_end_before": "3"})
    assert errs(a, b) == []
    assert any("duplicate url" in m for m in errs(a, dict(b, slice=a["slice"])))
    assert any("duplicate url" in m for m in errs(a, dict(b, slice=None)))


# ---- the directory: one file per state ----

def test_the_states_are_the_files_in_the_seed_directory(tmp_path):
    write_state(tmp_path, "oregon", [entry()])
    write_state(tmp_path, "washington", [entry(id="wa-rcw-28c", url="https://example.gov/w",
                                               jurisdiction="washington")])
    manifest, errors = seed_errs(tmp_path)
    assert errors == []
    assert [e["id"] for e in manifest["sources"]] == ["or-ors-344", "wa-rcw-28c"]


def test_domain_yml_does_not_list_states_and_a_stale_list_is_ignored(tmp_path):
    write_state(tmp_path, "wisconsin", [entry(jurisdiction="wisconsin", id="wi-1")])
    assert seed_errs(tmp_path, {**DOMAIN, "states": ["oregon"]})[1] == []


def test_a_state_file_holds_only_its_own_states_entries(tmp_path):
    write_state(tmp_path, "oregon", [entry(jurisdiction="washington")])
    assert any("oregon.yml" in m and "washington" in m for m in seed_errs(tmp_path)[1])


def test_an_id_or_url_may_not_repeat_across_state_files(tmp_path):
    write_state(tmp_path, "oregon", [entry()])
    write_state(tmp_path, "washington", [entry(jurisdiction="washington")])
    _, errors = seed_errs(tmp_path)
    assert any("duplicate id" in m for m in errors) and any("duplicate url" in m for m in errors)


def test_a_state_file_must_record_what_it_left_out(tmp_path):
    for bad in (None, [], [{"text": " "}], ["a bare string"]):
        write_state(tmp_path, "oregon", [entry()], left_out=bad)
        assert any("left_out" in m for m in seed_errs(tmp_path)[1]), bad


def test_an_instrument_cannot_be_both_seeded_and_left_out(tmp_path):
    write_state(tmp_path, "oregon", [entry()],
                left_out=[{"text": "Seen at https://example.gov/x and left out."}])
    assert any("https://example.gov/x" in m and "left out" in m for m in seed_errs(tmp_path)[1])


# ---- #110: a page that holds many sections is seeded once per section (a slice); a sibling left out may print it ----
# Fixtures are the real entries and the real left_out items, read from the seed files (the first build
# reworded Maryland's item to get past the check). Only SLICE and the tiny prose strings are written here.

SEEDS = ROOT / "_meta" / "sources"
SLICE = {"section_start": "Sec. 10-20a.", "section_end_before": "Sec. 10-21."}


def real(state, entry_id):
    """(the seeded url of a real entry, the real left_out items of its state file that print it)."""
    doc = c.load_yaml_text((SEEDS / f"{state}.yml").read_text())
    url = next(e["url"] for e in doc["sources"] if e["id"] == entry_id)
    return url, [i for i in doc["left_out"] if url in i["text"]]


def left_errs(tmp_path, entries, text):
    write_state(tmp_path, "oregon", entries, left_out=[{"text": text}])
    return [m for m in seed_errs(tmp_path)[1] if "left out" in m]


def refused(url, text):
    return c.check_left_out("x.yml", [{"text": text}], {url})


@pytest.mark.parametrize("state, entry_id", [
    ("connecticut", "ct-statute-10-20a"), ("illinois", "il-ilcs-105-5-27-610"), ("maryland", "md-ed-18-1801-to-18-1809")])
def test_a_left_out_item_may_print_the_whole_address_of_a_seeded_page_that_carries_a_slice(tmp_path, state, entry_id):
    url, items = real(state, entry_id)
    assert items, (state, "no real left_out item prints this address")
    assert all(refused(url, i["text"]) for i in items), "an item must print the address whole, or the exemption is not what lets it through"
    write_state(tmp_path, "oregon", [entry(url=url, slice=SLICE)], left_out=items)
    assert [m for m in seed_errs(tmp_path)[1] if "left out" in m] == []


def test_a_sliced_south_carolina_chapter_pdf_whose_address_has_a_space_is_exempt_too(tmp_path):
    # SHORTENED: no real South Carolina item prints the address, so the prose is written here; the url is the real one
    url, _ = real("south-carolina", "sc-reg-43-63")
    assert " " in url
    text = "43-999 (not CTE) is in the same file, " + url + ", kept out."
    assert len(refused(url, text)) == 1
    assert left_errs(tmp_path, [entry(url=url, slice=SLICE)], text) == []


@pytest.mark.parametrize("state, entry_id", [("connecticut", "ct-statute-10-20a"), ("illinois", "il-ilcs-105-5-27-610"),
                                             ("maryland", "md-ed-18-1801-to-18-1809")])
def test_the_same_real_item_is_refused_when_the_seeded_entry_carries_no_slice(tmp_path, state, entry_id):
    url, items = real(state, entry_id)
    got = left_errs(tmp_path, [entry(url=url)], items[0]["text"])
    assert len(got) == 1 and "seeded and also left out" in got[0] and url in got[0]


def test_the_exemption_is_for_the_sliced_entrys_own_address_only(tmp_path):
    ct, _ = real("connecticut", "ct-statute-10-20a")
    entries = [entry(url=ct, slice=SLICE), entry(id="or-other", url="https://example.gov/other")]
    got = left_errs(tmp_path, entries, "Both " + ct + " and https://example.gov/other were read.")
    assert len(got) == 1 and "https://example.gov/other is seeded" in got[0]


@pytest.mark.parametrize("state, entry_id", [
    ("arkansas", "ar-adhe-workforce-pell-plan"),      # spaces in the path
    ("illinois", "il-ilcs-105-5-27-610"),             # spaces in the query string
    ("louisiana", "la-lctcs-policy-1-024"),           # parentheses and %20
    ("tennessee", "tn-clna-guide"),                   # parentheses
    ("ohio", "oh-sboe-ctwd-licenses"),                # ends with `(CTWD)-licenses`
    ("pennsylvania", "pa-public-school-code-art-18"),  # the address itself ends with a full stop
])
@pytest.mark.parametrize("text", [
    "kept out: {u}", "printed at {u}, kept out", "printed at {u}. Kept out", "({u}) is the page", "see {u}: kept out",
    "see <{u}>; kept out", '"{u}"', "at {u}\n  second line"])
def test_a_seeded_address_is_found_whole_wherever_it_sits_in_the_prose(state, entry_id, text):
    url, _ = real(state, entry_id)
    got = refused(url, text.format(u=url))
    assert len(got) == 1 and url in got[0], url


@pytest.mark.parametrize("tail", ["/more", "?a=1", "#part", "x", "-2", "%20x", ".pdf", "&b=2"])
def test_a_longer_address_that_begins_with_a_seeded_one_is_a_different_address_and_is_not_refused(tail):
    # boundary rule: the seeded address must end the text, meet whitespace or one of ) ' " , ; >, or be followed
    # by . or : and then one of those; `/`, `?`, `#`, `&`, `%` and any further path character mean a longer address
    url = "https://example.gov/x"
    assert refused(url, "printed at " + url + tail + ", kept out") == []
    assert len(refused(url, "printed at " + url + ", kept out")) == 1


def test_an_address_in_prose_that_only_resembles_a_seeded_one_is_not_refused():
    url = "https://example.gov/x"
    assert refused(url, "see https://example.gov/xy and https://other.gov/https://example.gov/x2") == []
    assert refused(url, "see https://example.gov/x.html: kept out") == []


def test_a_watched_index_page_may_be_cited_in_the_left_out_prose(tmp_path):
    write_state(tmp_path, "oregon", [entry(watch_only=True)],
                left_out=[{"text": "No rules: see the index page https://example.gov/x, watched."}])
    assert seed_errs(tmp_path)[1] == []


def test_left_out_text_may_not_look_like_a_key_the_toolkit_rewrites(tmp_path):
    # corpus_toolkit.sources.manifest edits `id:` and `sha256:` lines by regex
    for bad in ("id: or-ors-344\nmore", "note\n- sha256: abc"):
        write_state(tmp_path, "oregon", [entry()], left_out=[{"text": bad}])
        assert any("id:" in m or "sha256:" in m for m in seed_errs(tmp_path)[1]), bad


# ---- a duplicate key must not silently drop approved entries ----

TWO_SOURCES_BLOCKS = """\
sources:
  - id: a
    url: https://example.gov/a
sources:
  - id: b
    url: https://example.gov/b
"""


def test_loader_rejects_a_second_sources_block_and_a_duplicate_key_at_any_level():
    with pytest.raises(c.DuplicateKeyError, match="sources"):
        c.load_yaml_text(TWO_SOURCES_BLOCKS)
    with pytest.raises(c.DuplicateKeyError, match="url"):
        c.load_yaml_text("sources:\n  - id: a\n    url: x\n    url: y\n")


def test_cli_fails_on_two_sources_blocks_and_on_a_broken_manifest(tmp_path):
    (tmp_path / "oregon.yml").write_text(TWO_SOURCES_BLOCKS)
    r = subprocess.run([sys.executable, "-m", "src.check_seed_list", "--seed-dir", str(tmp_path)],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 1 and "sources" in r.stdout
    write_state(tmp_path, "oregon", [entry(tags=["nope"])])
    r = subprocess.run([sys.executable, "-m", "src.check_seed_list", "--seed-dir", str(tmp_path)],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 1 and "nope" in r.stdout


# ---- every id carries its state's code (#80): parallel states cannot collide ----

def prefix_errs(tmp_path, state, *ids, **kw):
    entries = [entry(id=i, jurisdiction=state, url=f"https://example.gov/{n}", **kw) for n, i in enumerate(ids)]
    write_state(tmp_path, state, entries)
    return [m for m in seed_errs(tmp_path)[1] if "prefix" in m]


def test_an_id_may_start_with_the_state_code_or_watch_and_the_state_code(tmp_path):
    assert prefix_errs(tmp_path, "oregon", "or-ors-344", "watch-or-ors-329") == []


def test_every_state_in_the_repo_has_a_code_and_the_codes_are_unique():
    for state in ("alabama", "alaska", "idaho", "indiana", "minnesota", "oregon", "washington", "wisconsin"):
        assert state in c.STATE_CODES, state
    assert len(set(c.STATE_CODES.values())) == len(c.STATE_CODES)
    # DC and the territories are states for this purpose; a new state's PR edits no shared file
    for state, code in (("district-of-columbia", "dc"), ("puerto-rico", "pr"), ("guam", "gu")):
        assert c.STATE_CODES[state] == code


def test_an_unprefixed_id_fails_naming_the_file_the_id_and_the_expected_prefix(tmp_path):
    (msg,) = prefix_errs(tmp_path, "oregon", "watch-plan-page")
    assert "oregon.yml" in msg and "watch-plan-page" in msg and "or-" in msg and "watch-or-" in msg


def test_an_id_with_a_bare_prefix_but_no_state_code_fails(tmp_path):
    assert prefix_errs(tmp_path, "oregon", "ors-344")


def test_an_id_carrying_another_states_code_fails(tmp_path):
    assert prefix_errs(tmp_path, "oregon", "wa-rcw-28a")
    assert prefix_errs(tmp_path, "oregon", "watch-wa-rcw-28a")


def test_a_code_is_a_whole_token_not_a_prefix_of_a_longer_word(tmp_path):
    # `in-` is Indiana's; `indiana-...` and `info-...` merely begin with the same letters
    assert prefix_errs(tmp_path, "indiana", "in-ic-20-19") == []
    assert prefix_errs(tmp_path, "indiana", "indiana-ic-20-19")
    assert prefix_errs(tmp_path, "indiana", "info-ic-20-19")
    assert prefix_errs(tmp_path, "indiana", "watch-indiana-ic", "watch-info-ic")
    assert prefix_errs(tmp_path, "idaho", "idaho-code-33")


def test_the_code_must_lead_the_id_not_appear_later(tmp_path):
    assert prefix_errs(tmp_path, "oregon", "x-or-ors-344")
    assert prefix_errs(tmp_path, "oregon", "watch-x-or-ors-344")


def test_a_state_with_no_registered_code_fails_rather_than_passing_unchecked(tmp_path):
    (msg,) = prefix_errs(tmp_path, "atlantis", "at-1")
    assert "atlantis" in msg and "code" in msg


def test_the_repos_own_ids_all_carry_their_code():
    for f in (ROOT / "_meta" / "sources").glob("*.yml"):
        code = c.STATE_CODES[f.stem]
        for e in yaml.safe_load(f.read_text())["sources"]:
            assert e["id"].startswith((f"{code}-", f"watch-{code}-")), (f.name, e["id"])
