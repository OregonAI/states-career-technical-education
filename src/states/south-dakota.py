"""South Dakota: the U.S. Department of Labor WIOA State Plan Portal's Perkins blocks of the combined plan 'South
Dakota PYs 2026-2027 (Mod)'. Hooks are described in src/states/__init__.py. The portal reader is the shared one
(`src/dol_portal.py`, issue #87), with the Overlap prompt rule passed in; South Dakota pasted the federal Plan Guide's
prompts into its answers with its own item numbers. The DOE's PDF of accountability targets is read by the shared PDF
reader and needs no hook.
"""
from __future__ import annotations

import urllib.parse

from src import dol_portal
from corpus_toolkit.html_reader import parse, render
from src.ingest_common import _squash


def dol_to_text(raw: bytes) -> str:
    """One node of the plan on the WIOA State Plan Portal: the plan and section names and the node's heading the page
    prints above it, then the state's own narrative. The federal Plan Guide's prompt (`div.plan-description`) is left
    out (docs/spec.md, Perkins plans 2), and so is any paragraph or list item of the narrative that repeats it."""
    return dol_portal.portal_to_text(raw, dol_portal.OverlapPrompt())


CERT_START = "South Dakota CTE Teacher Certification Routes"
CERT_END = "To apply for ALL Certificates, go to: doe.sd.gov/certification."


def cert_to_text(raw: bytes) -> str:
    """The Department's CTE teacher certification page: the routes text from its heading to the application line,
    one line per block by the shared HTML reader. Site navigation before it and the quick-link and footer lists after
    it (links with no address in the text) are not the instrument."""
    lines = render(parse(raw))
    if CERT_START not in lines or CERT_END not in lines:
        raise ValueError(f"the page does not print the heading {CERT_START!r} and the closing line {CERT_END!r}")
    return "\n".join(lines[lines.index(CERT_START):lines.index(CERT_END) + 1])


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and host == "wioaplans.dol.gov":
        return dol_to_text(raw)
    if fmt == "html" and host == "doe.sd.gov":
        return cert_to_text(raw)
    return None


def _check_dol(src, text, what_is):
    """A portal node is the cited block when it prints the plan name the seed entry names, the Perkins section, a
    `Narrative: <letter>.` heading for the letter the title starts with, and the title as a line of the narrative."""
    if not src.get("identity_text"):
        raise ValueError(f"{src['id']}: a perkins_plan entry needs identity_text (the plan line the page prints, "
                         "e.g. 'Plan: South Dakota PYs 2026-2027 (Mod)')")
    lines = [_squash(l) for l in text.splitlines()]
    letter = src["title"][:1].lower()
    needs = [("plan", _squash(src["identity_text"])),
             ("section", "section: perkins career and technical education program"),
             ("narrative", f"narrative: {letter}."),
             ("title", _squash(src["title"]))]
    for what, line in needs:
        if line not in lines:
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: it does not print the {what} line {line!r}")


def check_identity(src, text, what_is):
    if src["doc_type"] == "perkins_plan" and urllib.parse.urlsplit(src.get("url") or "").hostname == "wioaplans.dol.gov":
        _check_dol(src, text, what_is)
        return True
    return False


def notes(src, fmt, text):
    if fmt == "html" and urllib.parse.urlsplit(src["url"]).hostname == "doe.sd.gov":
        return ("Text taken from the Department's page: the routes text from the heading 'South Dakota CTE Teacher "
                "Certification Routes' to the line 'To apply for ALL Certificates, go to: doe.sd.gov/certification.', one line "
                "per paragraph, heading and list item ('- '). Left out: the site navigation before it and, after it, the "
                "'Quick links/resources' list (link labels only), the related-site links and the footer. Documents the page "
                "links (the alternative-certification comparison, flexibility options, application options and experience "
                "verification forms) are not part of this document.")
    if fmt == "html" and urllib.parse.urlsplit(src["url"]).hostname == "wioaplans.dol.gov":
        return ("Text taken from the portal node for the block: the plan and section names and the node heading the page "
                "prints, then the state's narrative (the node's current answer), one line per paragraph, list item "
                "('- ' or 'n. ') and table row (cells joined by ' | '). The federal Plan Guide's prompt, which the portal prints "
                "apart from the answer, is left out, and so is each paragraph or list item of the narrative that repeats it "
                "(South Dakota pasted many of the prompts into its answer, with its own item numbers): a block whose words, "
                "ignoring case, punctuation, a leading item number and any one-letter word, are a run of the prompt, or all but "
                "a word or two of one of the prompt's own blocks (a change of up to two words in a row inside the run, such as a "
                "footnote mark's digit, is tolerated). A paragraph that begins with a run of twelve or more of the prompt's words "
                "and goes on with the state's own has the run cut and the state's own words kept whole. Images are written as "
                "[Image: alternative text]." + dol_portal.OVERLAP_NOTES)
    return None
