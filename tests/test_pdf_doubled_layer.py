"""Seam: src.ingest_common.pdf_to_text over PDFs whose text layer is doubled by an invisible copy (issue #103 item 1).

Fixtures (in tests/fixtures/pdf-pages/) are single pages cut with pdfseparate from two held Missouri snapshots,
`mo-irc-guidance-previous` (pages 2 and 8) and `mo-irc-guidance-2026-27` (pages 2, 7 and 47), fetched 2026-12-04. Pages 2, 7 and 8
were then re-saved with Ghostscript pdfwrite to shed the document's shared resources (250 KB each become 70-95 KB); the reader's
output on each is identical before and after, checked. Page 47 is verbatim, because a re-save changed which check fires on it.
On those pages DESE's banner and its "Back to Table of Contents" link are in the file twice: once visible, once as a second text
object in a font with opacity 0 (`pdftohtml -xml` reports it as `opacity="0.000000"`), drawn over the first. `pdftotext -layout`
prints the two together, offset: "Thisisis the thePrevious". The expected lines are the visible layer as `pdftotext -raw` reads it, which keeps the layers apart."""
import re
import subprocess
from pathlib import Path

import pytest

from src.ingest_common import pdf_to_text

FIX = Path(__file__).resolve().parent / "fixtures" / "pdf-pages"

BANNER_PREVIOUS = ("Created October 2026 – This is the Previous System Guidance Document which can be used for class of 2027 "
                   "and 2028 (can also use “new system guidance”). You must use the “new system guidance” "
                   "for class of 2029 and 2030.")
BANNER_NEW = ("Updated September 2026 – “New System” Guidance (Class of 2029 and 2030 MUST be under this system.)")


def _squash(text: str) -> str:
    return " ".join(text.split())


def _raw(path: Path) -> str:
    return subprocess.run(["pdftotext", "-raw", str(path), "-"], capture_output=True, check=True).stdout.decode("utf-8")


@pytest.mark.parametrize("name", ["mo-irc-previous-page-2.pdf"])
def test_the_banner_of_the_previous_system_guidance_is_read_once_in_the_visible_layers_own_words(name):
    text = pdf_to_text((FIX / name).read_bytes())
    assert _squash(text).count(BANNER_PREVIOUS) == 1
    assert "Thisisis" not in text and "thePrevious" not in text
    assert '"new system guidance"' not in text           # the invisible copy's straight quotes


@pytest.mark.parametrize("name", ["mo-irc-2026-27-page-2.pdf", "mo-irc-2026-27-page-7.pdf"])
def test_the_banner_and_back_links_of_the_new_system_guidance_are_read_once(name):
    text = pdf_to_text((FIX / name).read_bytes())
    assert _squash(text).count(BANNER_NEW) == 1
    assert "Tableofof" not in text and "TableofofContents" not in text
    assert _squash(text).count("Back to Table of Contents") == 1


@pytest.mark.parametrize("name", ["mo-irc-previous-page-2.pdf", "mo-irc-2026-27-page-2.pdf"])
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
        pdf_to_text((FIX / "mo-irc-previous-page-8.pdf").read_bytes())


PAGES = FIX


def test_visible_text_inside_the_strip_of_a_doubled_line_that_is_not_its_copy_is_refused():
    """Check (b). Page 47 of the 2026-27 guidance (mo-irc-guidance-2026-27, cut verbatim with pdfseparate): the cluster
    headings "Aircraft Mechanics, Airframe — CIP Code 47.0607" are in the file twice, once invisible; the visible text
    "STS Cluster #14:" lies in the strip of one of those lines and is not its twin, so which words go where is not
    certain and the PDF is refused (the entry stays a stub). This is the page where the check really fires."""
    with pytest.raises(ValueError, match="lies in the strip of a doubled line"):
        pdf_to_text((PAGES / "mo-irc-2026-27-page-47.pdf").read_bytes())


def test_a_repaired_page_that_lost_a_word_is_refused(monkeypatch):
    """Check (c). CONSTRUCTED: no held page trips it, so the repair is made to go wrong on purpose. A real page (page 2 of
    the previous guidance, repaired correctly) has its first band's first line cut by one word, as a faulty band would
    leave it; the letters of the result then differ from those of the page as pdftotext read it, less the invisible copy,
    and the PDF is refused."""
    from src import pdf_pages
    real = pdf_pages._doubled_bands

    def faulty(elements):
        bands = real(elements)
        if bands:
            first = bands[0]
            bands[0] = first._replace(lines=[" ".join(first.lines[0].split()[:-1])] + first.lines[1:])
        return bands

    monkeypatch.setattr(pdf_pages, "_doubled_bands", faulty)
    with pytest.raises(ValueError, match="letters of the repaired page"):
        pdf_to_text((FIX / "mo-irc-previous-page-2.pdf").read_bytes())


def test_a_page_of_invisible_text_with_no_visible_twin_is_left_exactly_as_pdftotext_prints_it():
    """Page 1 of Missouri's Perkins V state determined performance levels FY21-FY24 (mo-perkins-sdpl-fy21-fy24, re-saved
    with Ghostscript -dPDFSETTINGS=/screen to shrink the 300 dpi scan image; `pdftotext -layout` and `-raw` output equal the
    original's, checked): every one of its 69 text elements is in a font with opacity 0 (a scan's recognised text) and nothing is
    visible text, so there is no copy to remove and the page is read as pdftotext -layout prints it."""
    path = PAGES / "mo-sdpl-fy21-fy24-page-1.pdf"
    layout = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, check=True).stdout.decode("utf-8")
    plain = "\n".join(l.rstrip() for l in layout.replace("\f", "\n").split("\n"))     # what pdf_to_text always does
    assert pdf_to_text(path.read_bytes()) == re.sub(r"\n{3,}", "\n\n", plain).strip("\n") + "\n"


@pytest.mark.parametrize("tool", ["_xml_pages", "_bbox_pages"])
def test_a_pdf_poppler_cannot_read_with_its_other_tools_is_refused_not_read_unchecked(monkeypatch, tool):
    """`pdftotext -layout` reads the file but `pdftohtml` or `pdftotext -bbox` fails on it: the checks cannot run, so the
    reader refuses (the entry stays a stub) and never publishes the text without them."""
    from src import pdf_pages

    def fails(raw):
        raise subprocess.CalledProcessError(1, "pdftohtml")

    monkeypatch.setattr(pdf_pages, tool, fails)
    with pytest.raises(ValueError, match="stub"):
        pdf_to_text((PAGES / "co-pathways-page-21.pdf").read_bytes())
