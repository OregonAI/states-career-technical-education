"""Oklahoma: the Perkins blocks of the WIOA combined plan on the U.S. Department of Labor WIOA State Plan Portal.
Hooks are described in src/states/__init__.py. The portal reader is the shared one (`src/dol_portal.py`)."""
from __future__ import annotations

from src import dol_portal
from src.ingest_common import _squash


_HEADED = "1. State’s Vision for Education and Workforce Development"


def dol_to_text(raw: bytes) -> str:
    return dol_portal.portal_to_text(raw)


def to_text(raw, fmt, doc_type, slice_, host):
    if fmt == "html" and host == "wioaplans.dol.gov":
        return dol_to_text(raw)
    return None


def _check_dol(src, text, what_is):
    """A portal node is the cited block when it prints the plan name the seed entry names, the Perkins section, a
    `Narrative: <letter>.` heading for the letter the title starts with, and the title as a line of the narrative."""
    if not src.get("identity_text"):
        raise ValueError(f"{src['id']}: a perkins_plan entry needs identity_text (the plan line the page prints, "
                         "e.g. 'Plan: Oklahoma PYs 2026-2027 (Mod)')")
    lines = [_squash(l) for l in text.splitlines()]
    needs = [("plan", _squash(src["identity_text"])),
             ("section", "section: perkins career and technical education program"),
             ("narrative", f"narrative: {src['title'][:1].lower()}."),
             ("title", _squash(src["title"]))]
    for what, line in needs:
        if line not in lines:
            raise ValueError(f"{src['id']}: {what_is} is not the cited instrument: it does not print the {what} line "
                             f"{line!r}")


def check_identity(src, text, what_is):
    if src["doc_type"] == "perkins_plan":
        _check_dol(src, text, what_is)
        return True
    return False


def notes(src, fmt, text):
    if fmt == "html" and src["url"].split("/")[2] == "wioaplans.dol.gov":
        lines = text.splitlines()
        out = ("Text taken from the portal node for the block: the plan and section names and the node heading the page "
               "prints, then the state's narrative (the node's current answer), one line per paragraph, list item "
               "('- ' or 'n. ') and table row (cells joined by ' | '). The federal Plan Guide's prompt, which the portal "
               "prints apart from the answer, is left out.")
        if _HEADED in lines:
            out += (" Oklahoma typed some of the Guide's item titles as the headings of its answers (for example "
                    "'State’s Vision for Education and Workforce Development'); those item headings are the state's "
                    "structure and are kept.")
        if any(" | - " in line for line in lines):
            out += (" A bulleted list inside a table cell is printed as one line, its items joined by ' - '.")
        return out + " Images are written as [Image: alternative text]."
    return None


def extra_notes(src, fmt, text, eff, version):
    images = sum(1 for line in text.splitlines() if line.startswith("[Image:"))
    if not images:
        return ""
    return (f" The block holds {images} image{'s' if images != 1 else ''} (charts, diagrams and example tables); "
            "whatever an image prints is not in this text.")
