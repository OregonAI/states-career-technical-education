"""Seam: src.states.effective_date for Colorado's Code of Colorado Regulations PDF (8 CCR 1504-2). The rule's History
prints `eff.` dates, oldest first; the text is the tail of the snapshot of the file fetched 2026-12-03."""
from src import states

HISTORY = """Entire rule eff. 08/06/2008.

Section 5.0 eff. 08/01/2009.

Section 6.6 eff. 11/14/2012.

Entire rule eff. 07/01/2026.

Sections 1, 2.13, 6.2 eff. 08/01/2026.

Code of Colorado Regulations             11
"""


def test_a_rule_takes_the_last_eff_date_its_history_prints():
    assert states.effective_date("Rule text.\n\n" + HISTORY, "rule", "colorado") == "2026-08-01"


def test_a_rule_with_no_eff_date_has_none():
    assert states.effective_date("Rule text with no history.\n", "rule", "colorado") is None


def test_a_policy_still_reads_its_effective_label():
    text = "BP 9-73\nAPPROVED: March 1, 2009\nEFFECTIVE: March 1, 2009\n"
    assert states.effective_date(text, "policy", "colorado") == "2009-03-01"
