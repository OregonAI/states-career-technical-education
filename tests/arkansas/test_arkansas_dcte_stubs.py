"""Seam: the seed list _meta/sources/arkansas.yml, the two stubs on dcte.ade.arkansas.gov. After PR #90 (the TLS chain
supplements) the host answers the Fetcher (HTTP 200 on 2026-12-04), so a stub's reason may no longer say the host
refuses. The pages are indexes: the plan and the division's manuals are links to Google Drive and Issuu files, which are
not on the five hosts the supplements cover and are not requested."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
SEED = yaml.safe_load((ROOT / "_meta" / "sources" / "arkansas.yml").read_text(encoding="utf-8"))
BY_ID = {s["id"]: s for s in SEED["sources"]}
TEXT = " ".join(" ".join(s["text"].split()) for s in SEED["left_out"])


def test_the_two_dcte_stubs_no_longer_say_the_host_refuses_and_say_where_the_documents_are():
    for sid in ("ar-perkins-plan-dcte", "ar-dcte-policies-procedures"):
        entry = BY_ID[sid]
        reason = " ".join(entry["stub_reason"].split())
        assert entry["stub"] is True and entry["issuing_body"], sid
        assert "refused an honest fetch" not in reason, sid
        assert "answered" in reason and "2026-12-04" in reason, sid
        assert "drive.google.com" in reason, sid


def test_the_page_that_answered_is_not_held_as_the_plan():
    """The Perkins and Accountability page lists the State Plan as a Google Drive link; the page's own text is a menu
    and a fraud-reporting notice, not the plan, so the entry stays a stub (spec, Corpus rules 6: no other copy)."""
    reason = " ".join(BY_ID["ar-perkins-plan-dcte"]["stub_reason"].split())
    assert "State Plan" in reason and "Perkins Manual" in reason and "not the plan" in reason


def test_the_off_host_documents_the_dcte_pages_link_are_named_in_left_out_with_the_reason_they_were_not_fetched():
    for name in ("2026-2027 Operational Guide", "CTE Policies & Procedures", "Perkins Manual", "WBL Manual",
                 "Career Coach Manual", "JAG Manual"):
        assert name in TEXT, name
    assert "not on the five hosts" in TEXT or "not one of the hosts" in TEXT


def test_the_ade_home_page_is_recorded_as_read_and_holding_no_cte_instrument():
    assert "https://ade.arkansas.gov/" in TEXT and "dese.ade.arkansas.gov" in TEXT
    assert "refuses the hosts' TLS chain" not in TEXT


def test_left_out_records_the_printed_addresses_of_the_off_host_files_the_owner_would_approve():
    """Copied from the hrefs the DCTE pages printed on 2026-12-04, so the owner can approve an address."""
    for address in ("https://drive.google.com/file/d/1-_UwLfVCFDJV5tYL_Y0JLcoZlEUvOSZ5/view?usp=sharing",
                    "https://drive.google.com/file/d/1unwyjLMWHh_T70Pwx0hpH3VCtZSM6GUg/view?usp=drive_link",
                    "https://drive.google.com/file/d/1od3ma5Q9yP6hb7A7I2OaPv1We_dmThOb/view",
                    "https://drive.google.com/file/d/1FvQR41hWjxikYMiVUe659ec6epjjMvzh/view?usp=sharing",
                    "https://drive.google.com/file/d/1aLstBWYggCE3eJ1SonEfb11flziEi7Wx/view?usp=sharing",
                    "https://issuu.com/ardcte/docs/24-25_dcte_operational_guide",
                    "https://issuu.com/ardcte/docs/v11-10.11.23_dcte_operational_guide_2023-2024?fr=xKAE9_zU1NQ",
                    "https://dcte-admin.ade.arkansas.gov/docs/Resources/Arkansas%20CTE%20NonTrad%20Programs%202023[32].pdf"):
        assert address in TEXT, address
