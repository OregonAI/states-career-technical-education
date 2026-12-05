"""Tennessee: the Perkins V state plan cut from the Department of Education's one PDF at the Plan Guide's blocks and
the plan's own sections and appendices. Whole PDFs are the shared reader's (`ingest_common`). Hooks are described in
src/states/__init__.py."""
from __future__ import annotations

import re

from src import perkins_pdf
from src.states import UNHANDLED

END_OF_FILE = "(end of file)"

# The plan prints the federal Plan Guide's prompts in its sections II.A to II.D. They are not set apart by one colour or
# one font (some are bold, some are not, and the state's own answers are sometimes bold too), so the module lists them:
# each entry is a printed page number (the number in the page's footer, `16 April 2024`), the start of the first line of
# a prompt and the start of its last line. The prompt is those lines and every line between. A page of the PDF the
# entry names that does not print both lines is an error, so a changed PDF never leaves the Guide's wording in a block;
# a page the file does not have (a test's excerpt of the plan) is skipped. Every span was read against the page.
_PROMPTS = [
    (16, "1. Describe how the State plan was", "accordance with the procedures in "),
    (18, "2. Consistent with section 122(e)(", "in the final plan submitted to the"),
    (18, "3. Describe the opportunities for ", "State plan. (Section 122(d) of Per"),
    (20, "1. Provide a summary of State-supp", "development board. (Section 122(d)"),
    (21, "2. Describe the State's strategic ", "programs will help to meet these g"),
    (23, "C. Describe the State’s strategy f", "of Perkins V)"),
    (23, "D. Describe how the eligible agenc", "(Section 122(d)(7) of Perkins V"),
    (27, "A. Describe the career and technic", "eligible recipients. (Section 122("),
    (29, "B. Describe the process and criter", "pathways. (Section 122(d)(4)(B) of"),
    (30, "C. Describe how the eligible agenc", "those who are members of special p"),
    (31, "E. Describe how the eligible agenc", "college high school, or competency"),
    (33, "F. Describe how the eligible agenc", "122 (d)(12) of Perkins V)"),
    (34, "G. Include a copy of the local app", "recipients to submit pursuant to s"),
    (35, "H. Include a copy of the comprehen", "section 134(c) of Perkins V."),
    (35, "I. Provide the eligible agency’s d", "make funds available to eligible r"),
    (37, "A. Describe the eligible agency’s ", "that support competitive, integrat"),
    (41, "1. Describe how the eligible agenc", "instruction for special population"),
    (42, "1. Describe the criteria and proce", "Perkins V"),
    (44, "2. Describe how funds received by ", "Perkins V)"),
    (45, "3. For the upcoming program year, ", "of Perkins V)"),
    (46, "4. For the upcoming program year, ", "eligible institutions and consorti"),
    (47, "5. Describe how the eligible agenc", "by the Bureau of Indian Education."),
    (48, "6. If the eligible agency will sub", "(Perkins IV)."),
    (48, "7. If the eligible agency will sub", "distribution. (Section 132(b) of P"),
    (48, "*Also indicate if this is a waiver", "Carl D. Perkins Career and Technic"),
    (48, "If the eligible agency will award ", "of Perkins V, describe the process"),
    (50, "8. Provide the State’s fiscal effo", "211(b)(1)(D) of Perkins V)"),
    (50, "1. Identify and include at least o", "Perkins V)"),
    (50, "Please note that the inclusion of ", "each of the quality program indica"),
    (53, "2. Provide on the form in Section ", "concentrators in the State. (Secti"),
    (53, "3. Describe the procedure the elig", "(Section 122 (d)(10) of Perkins V)"),
    (53, "As part of the procedures for dete", "the process that will be used to e"),
    (58, "4. Provide a written response to t", "performance levels as a result of "),
    (62, "5. Describe how the eligible agenc", "before the third program year to a"),
]

_FOOTER = re.compile(r"^\s*(\d{1,3}) (?:January|February|March|April|May|June|July|August|September|October|November|"
                     r"December) \d{4}\s+© Tennessee Department of Education\s*$", flags=re.M)


def _starts(line: str, prefix: str) -> bool:
    k, p = perkins_pdf.key(line), perkins_pdf.key(prefix)
    return k == p if len(p) < 20 else k.startswith(p)


def _printed_number(page: str) -> int | None:
    m = _FOOTER.search(page)
    return int(m.group(1)) if m else None


def _prompt_lines(pages: list[str], prompts) -> list[tuple[int, list[str]]]:
    """The listed spans as `(PDF page number, keys of the lines)`, which is what the shared `remove_prompt_lines` takes.
    A span whose first or last line the page does not print is an error; a page the file does not have is skipped."""
    numbers = [_printed_number(p) for p in pages]
    out = []
    for number, first, last in prompts:
        if number not in numbers:
            continue
        at = numbers.index(number)
        lines = pages[at].split("\n")
        a = next((i for i, l in enumerate(lines) if _starts(l, first)), None)
        b = next((i for i in range(a, len(lines)) if _starts(lines[i], last)), None) if a is not None else None
        if a is None or b is None:
            raise ValueError(f"the Guide's prompt {first!r} .. {last!r} is not printed on page {number}: the PDF "
                             f"changed, and the Guide's wording would stay in the document")
        out.append((at + 1, [perkins_pdf.key(l) for l in lines[a:b + 1]]))
    return out


def remove_prompts(pages: list[str], prompts=None) -> list[str]:
    """`pages` with the Plan Guide's prompt lines removed."""
    prompts = _PROMPTS if prompts is None else prompts
    pages = list(pages)
    return perkins_pdf.remove_prompt_lines(pages, _prompt_lines(pages, prompts), ordered=True)


def plan_pdf_to_text(raw: bytes, slice_: dict) -> str:
    """The printed lines from the first `section_start` to the line before the first `section_end_before` after it
    (whole printed lines of `pdftotext -layout`; a marker may span lines), with the Guide's prompts removed, trailing
    space removed and runs of blank lines collapsed as the shared PDF reader does."""
    pages = remove_prompts(perkins_pdf.layout_pages(raw))
    lines = [l.rstrip() for l in "\n".join(pages).split("\n")]
    start, stop = perkins_pdf.cut_lines(lines, slice_, END_OF_FILE)
    block = "\n".join(lines[start:stop])
    return re.sub(r"\n{3,}", "\n\n", block).strip("\n") + "\n"


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "pdf" and doc_type == "perkins_plan" and slice_:
        return plan_pdf_to_text(raw, slice_)
    return None


_MONTHS = ("January|February|March|April|May|June|July|August|September|October|November|December").split("|")
_IN_EFFECT = re.compile(r"\bwill be in effect from (" + "|".join(_MONTHS) + r") (\d{1,2}), (\d{4})\b")
_EDITION = re.compile(r"^\s*\d{1,3} ((?:" + "|".join(_MONTHS) + r") \d{4})\s+© Tennessee Department of Education\s*$",
                      flags=re.M)


def effective_date(text, doc_type):
    """The cover block prints `will be in effect from July 1, 2024, through June 30, 2028`; no other block prints one."""
    if doc_type == "perkins_plan":
        m = _IN_EFFECT.search(" ".join(text.split()))
        return f"{int(m.group(3)):04d}-{_MONTHS.index(m.group(1)) + 1:02d}-{int(m.group(2)):02d}" if m else None
    return UNHANDLED


def source_version(text, doc_type, fmt):
    """Every page of the plan's PDF is footed `16 April 2024 © Tennessee Department of Education`."""
    if doc_type == "perkins_plan" and (m := _EDITION.search(text)):
        return m.group(1)
    return None


def extra_notes(src, fmt, text, eff, version):
    if src["doc_type"] == "perkins_plan" and src.get("slice"):
        sl = src["slice"]
        mark = lambda m: " ".join(m.split())
        return (f" The state posts its plan as one PDF; this document is {src['title']}, the lines from the first printed "
                f"'{mark(sl['section_start'])}' to the line before the first printed '{mark(sl['section_end_before'])}'. "
                "The federal Plan Guide's prompt wording, which the PDF prints above each answer in sections II.A to II.D, is "
                "left out line by line (docs/spec.md, Perkins plans 2); block headings and the four numbered item titles of "
                "block II.B stay. The plan's title on its cover, its large section and appendix headings (for example "
                "'Section I\u2014Cover Page') and the distribution chart on page 85 are not in the text layer that pdftotext "
                "returns (page images viewed 2026-12-04): they add no text here, and the title of this document "
                "names the heading it follows.")
    return ""
