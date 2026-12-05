"""Seam: the committed snapshots, documents and seed list, for the 2026-12-05 owner decision that snapshots earlier fix
passes deleted from main are restored from git history, byte for byte, and not re-fetched.

The expected values are an independent record taken from history, not computed from the files under test: the sha256 of
the raw file as printed by `git show <commit>:_meta/snapshots/<id>.<ext> | sha256sum`, and the seed `sha256` baseline
(the toolkit's content hash) that the commit which added the file recorded in its seed list, or in its document's
`source_sha256` where the seed recorded none."""
from pathlib import Path

import pytest
import yaml
from corpus_toolkit import config as config_mod
from corpus_toolkit.repo import parse_frontmatter
from corpus_toolkit.sources.snapshots import content_hash

ROOT = Path(__file__).resolve().parent.parent
SNAP = ROOT / "_meta" / "snapshots"
CFG = config_mod.load(ROOT / "_meta" / "corpus.yml")

# id: (state, extension, commit that added the snapshot, raw sha256, content hash, date fetched, kind)
RESTORED = {
    "ma-603-cmr-4": ("massachusetts", "html", "cfaf30a",
                     "a94a317624a7c8ea9fa6410f00a1e9ea0c61624eb10299b5cf8466a5a661d5f3",
                     "04713cb691a2f851c6fdd3f59379f4ce8a898062f9f07fb68c03145fb32c4241", "2026-12-04", "document"),
    "mi-eo-2007-04": ("michigan", "html", "1b68200",
                      "71a5dfc9f484a4798e8222148ea98a2b1c92d14c9dc2e45c6b375f364216d11f",
                      "cab5e24c81063296b43eba4bf1d5f50ed9decc1a89bbbcf43f735be26e2d56af", "2026-12-04", "document"),
    "oh-perkins-plan-d": ("ohio", "html", "767466a",
                          "221c78e886e2d8d8793a3e45d0175096f7a973271d817c7e00eeffdf3d7e99d7",
                          "f008f08931c833b879677a8a6fb2383aa52588c678e9639d437177fb5055f9cd", "2026-12-04", "stub"),
    "pa-perkins-plan-b": ("pennsylvania", "html", "5efc9c7",
                          "3741fc02aa8c8b8ccff4d754541db8a3f384c77488c881c03b7972c45f2f8726",
                          "122bf98be9cd07c27db79fed004ef4db28237ab31efc48bc56684d3c4c8e739c", "2026-12-04", "stub"),
    "pa-perkins-plan-c": ("pennsylvania", "html", "5efc9c7",
                          "2617d221b395faf86865d32856e29680b692d6aeb397bef03b0f945cda79baa9",
                          "f5aaa345f2dedfa323e86617594b8392e85da3292c075d3c365a459d35b80808", "2026-12-04", "stub"),
    "mo-irc-guidance-2026-27": ("missouri", "pdf", "0a393b8",
                                "58728e4125b7a17781d2ba56653aeb9593641938f08c1c85084b549df9a991b7",
                                "ffa2f45fd63ceb8ce5def94dbcc24c1ba56872ed0d240a580c0e99e00f6d5916", "2026-12-04", "stub"),
    "mo-irc-guidance-previous": ("missouri", "pdf", "0a393b8",
                                 "d923e1ad31df13b310d6f663295682e942ff949e655b8b77e8519d716d0bf2f1",
                                 "a3f82ad61555fbd2d06a7c8888c927809173d9717b211aed456bc534fb5d3f3c", "2026-12-04", "stub"),
    "sc-scde-perkins-v-nontraditional-programs": ("south-carolina", "pdf", "7f6dcb1",
                                                  "78c14342fb6c13347766e68bf4266bf4c30cef4c9cbae7780f161a6afd9a59d9",
                                                  "ee46af953e4ae2d13862a5f928f53f324d19a3b48c4917308d3e8716a9ad7728",
                                                  "2026-12-04", "stub"),
}
ALL = {**RESTORED,
       "sc-scde-school-counseling-career-guidance-model-2026": (
           "south-carolina", "pdf", None, "96031af67ee6717e6b0bc7940f99fa60f96aac2a10758c7d19912af07495cdc7",
           "5c3dc05597581731934063486dfa511f6971d6d12de5f4a60f0a60005453b9b3", "2026-12-05", "document")}
DOCS = {i: v for i, v in ALL.items() if v[6] == "document"}


def entry(sid, state):
    sources = yaml.safe_load((ROOT / "_meta" / "sources" / f"{state}.yml").read_text())["sources"]
    return next(s for s in sources if s["id"] == sid)


def document(sid, state):
    paths = [p for p in ROOT.glob(f"*/{state}/{sid}.md")]
    assert len(paths) == 1, f"{sid}: {len(paths)} documents"
    fm, body = parse_frontmatter(paths[0])
    return fm, body


@pytest.mark.parametrize("sid", ALL)
def test_a_snapshot_is_the_bytes_that_were_fetched(sid):
    state, ext, _, raw_sha, chash, _, _ = ALL[sid]
    import hashlib
    raw = (SNAP / f"{sid}.{ext}").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == raw_sha
    assert content_hash(raw, ext, getattr(CFG, "volatile_patterns", ()) or ()) == chash
    assert (SNAP / f"{sid}.txt").is_file()


@pytest.mark.parametrize("sid", RESTORED)
def test_a_restored_entry_says_which_commit_it_came_from_and_when_it_was_fetched(sid):
    state, ext, commit, raw_sha, chash, fetched, kind = RESTORED[sid]
    said = entry(sid, state)["stub_reason"] if kind == "stub" else document(sid, state)[0]["conversion_notes"]
    for want in ("restored from git history on 2026-12-05", f"commit {commit}", raw_sha, f"originally fetched {fetched}"):
        assert want in said.replace("The snapshot was r", "r").replace("Restored", "restored"), (sid, want)


@pytest.mark.parametrize("sid", DOCS)
def test_a_promoted_document_keeps_the_day_its_bytes_were_fetched(sid):
    state, _, _, raw_sha, chash, fetched, _ = DOCS[sid]
    e = entry(sid, state)
    assert not e.get("stub") and e["sha256"] == chash
    fm, _ = document(sid, state)
    assert fm["retrieved"] == fetched and fm["status"] == "current"


@pytest.mark.parametrize("sid", [i for i, v in RESTORED.items() if v[6] == "stub"])
def test_a_restored_stub_stays_a_stub_with_no_document(sid):
    state = RESTORED[sid][0]
    assert entry(sid, state)["stub"] is True
    assert not list(ROOT.glob(f"*/{state}/{sid}.md"))
