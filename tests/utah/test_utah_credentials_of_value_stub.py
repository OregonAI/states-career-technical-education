"""Seam: the Utah seed list. The Credentials of Value PDF was fetched again on 2026-12-11 and is now copy-protected
(owner password, copy:no), which the shared reader refuses; it stays a stub and its reason records that."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent


def test_the_list_stays_a_stub_and_records_the_copy_protection_the_second_fetch_found():
    entries = {e["id"]: e for e in yaml.safe_load((ROOT / "_meta" / "sources" / "utah.yml").read_text())["sources"]}
    e = entries["ut-cte-credentials-of-value"]
    assert e["stub"] is True
    for needle in ("2026-12-11", "copy:no", "2ec629ea33f00ea6"):
        assert needle in e["stub_reason"], needle
    assert not (ROOT / "procedures" / "utah" / "ut-cte-credentials-of-value.md").exists()
