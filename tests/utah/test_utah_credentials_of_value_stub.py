"""Seam: the Utah seed list and its changelog fragment. The Credentials of Value PDF was fetched again on 2026-12-11. Its
bytes are the 2026-12-04 bytes (same sha256, same ModDate) and were already marked copy:no; the shared reader refuses
them; it stays a stub. Neither the reason nor the fragment may say the marking is new."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent


def test_the_list_stays_a_stub_and_says_the_bytes_and_the_copy_protection_did_not_change():
    entries = {e["id"]: e for e in yaml.safe_load((ROOT / "_meta" / "sources" / "utah.yml").read_text())["sources"]}
    e = entries["ut-cte-credentials-of-value"]
    assert e["stub"] is True
    for needle in ("2026-12-11", "copy:no", "2ec629ea33f00ea6"):
        assert needle in e["stub_reason"], needle
    assert not (ROOT / "procedures" / "utah" / "ut-cte-credentials-of-value.md").exists()


def test_neither_the_reason_nor_the_fragment_says_the_file_is_now_copy_protected():
    entries = {e["id"]: e for e in yaml.safe_load((ROOT / "_meta" / "sources" / "utah.yml").read_text())["sources"]}
    reason = entries["ut-cte-credentials-of-value"]["stub_reason"]
    fragment = (ROOT / "changelog.d" / "utah-credentials-of-value-checked.md").read_text()
    for text in (reason, fragment):
        assert "now marked" not in text and "now copy-protected" not in text
        assert "same bytes as the 2026-12-04 fetch" in text
        assert "already marked" in text
