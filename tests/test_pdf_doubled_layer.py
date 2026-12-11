"""Seam: src.ingest_common.pdf_to_text over PDFs whose text layer is doubled by an invisible copy (issue #103 item 1).

Fixtures are single pages cut verbatim (pdfseparate) from two held Missouri snapshots, `mo-irc-guidance-previous` (pages 2 and
8) and `mo-irc-guidance-2026-27` (pages 2 and 7), fetched 2026-12-04. On those pages DESE's banner and its "Back to Table of
Contents" link are in the file twice: once visible, once as a second text object in a font with opacity 0 (`pdftohtml -xml`
reports it as `opacity="0.000000"`), drawn over the first. `pdftotext -layout` prints the two together, offset: "Thisisis the
thePrevious". The expected lines are the visible layer as `pdftotext -raw` reads it, which keeps the layers apart."""
import re
import subprocess
from pathlib import Path

import pytest

from src.ingest_common import pdf_to_text

FIX = Path(__file__).resolve().parent / "fixtures" / "missouri"

BANNER_PREVIOUS = ("Created October 2026 – This is the Previous System Guidance Document which can be used for class of 2027 "
                   "and 2028 (can also use “new system guidance”). You must use the “new system guidance” "
                   "for class of 2029 and 2030.")
BANNER_NEW = ("Updated September 2026 – “New System” Guidance (Class of 2029 and 2030 MUST be under this system.)")


def _squash(text: str) -> str:
    return " ".join(text.split())


def _raw(path: Path) -> str:
    return subprocess.run(["pdftotext", "-raw", str(path), "-"], capture_output=True, check=True).stdout.decode("utf-8")


@pytest.mark.parametrize("name", ["irc-previous-page-2.pdf"])
def test_the_banner_of_the_previous_system_guidance_is_read_once_in_the_visible_layers_own_words(name):
    text = pdf_to_text((FIX / name).read_bytes())
    assert _squash(text).count(BANNER_PREVIOUS) == 1
    assert "Thisisis" not in text and "thePrevious" not in text
    assert '"new system guidance"' not in text           # the invisible copy's straight quotes


@pytest.mark.parametrize("name", ["irc-2026-27-page-2.pdf", "irc-2026-27-page-7.pdf"])
def test_the_banner_and_back_links_of_the_new_system_guidance_are_read_once(name):
    text = pdf_to_text((FIX / name).read_bytes())
    assert _squash(text).count(BANNER_NEW) == 1
    assert "Tableofof" not in text and "TableofofContents" not in text
    assert _squash(text).count("Back to Table of Contents") == 1


@pytest.mark.parametrize("name", ["irc-previous-page-2.pdf", "irc-2026-27-page-2.pdf"])
def test_the_page_keeps_every_letter_of_the_visible_layer_and_nothing_else(name):
    """Independent of the reader: `pdftotext -raw` lists the visible layer and the invisible copy as separate lines, the
    copy being a line whose letters and digits another line has too. The result has every letter and digit of the raw page
    less the second line of each such pair, and no other."""
    path = FIX / name
    text = _squash(pdf_to_text(path.read_bytes()))
    letters = lambda s: sorted(re.sub(r"[\W_]+", "", s).casefold())
    kept, seen = [], set()
    for line in (l for l in _raw(path).splitlines() if l.strip()):
        k = "".join(letters(line))
        if k in seen:
            continue
        seen.add(k)
        kept.append(line)
    assert len(kept) < len([l for l in _raw(path).splitlines() if l.strip()]), "fixture has no invisible copy"
    assert letters(text) == letters(" ".join(kept))


def test_a_page_whose_invisible_text_copies_a_link_inside_a_table_cell_is_refused():
    """Page 8 of the previous system guidance also has invisible copies of two e-mail addresses (link overlays) inside
    table cells. Reading around them would rewrite the table, so the PDF is refused and its entry stays a stub."""
    with pytest.raises(ValueError, match="stub"):
        pdf_to_text((FIX / "irc-previous-page-8.pdf").read_bytes())
