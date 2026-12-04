"""Seam: src.states (effective_date, source_version) for the dates a Hawai'i source prints about itself. The texts
are the lines of the committed snapshots (Appendix F of the plan, line 22; Board of Education Policy 105-6, lines 34-35),
copied as printed."""
from src import states

MOA = ("local educational agencies. This Hawai`i MOA Plan will take effect on July 1, 2025. It\n"
       "supersedes the earlier plan.\n")
POLICY = ("Career and Technical Education programs help students.\n\n"
          "[Approved: 05/03/2016 (as Board Policy 105.6); amended: 06/21/2016 (renumbered as Board\n"
          "Policy 105-6)]\n\n"
          "Former policy 2103 history: approved: 01/08/1998; amended: 01/05/2006, 03/18/2010\n")


def test_a_plan_that_says_when_it_takes_effect_gets_that_date():
    assert states.effective_date(MOA, "perkins_plan", "hawaii") == "2025-07-01"


def test_a_plan_block_that_prints_no_taking_effect_date_gets_none():
    assert states.effective_date("The plan covers July 1, 2025 to June 30, 2028.\n", "perkins_plan", "hawaii") is None


def test_a_board_policy_prints_its_approval_and_amendment_dates_as_its_version_not_as_an_effective_date():
    assert states.effective_date(POLICY, "policy", "hawaii") is None
    assert states.source_version(POLICY, "policy", "hawaii", "pdf") == \
        "Approved: 05/03/2016 (as Board Policy 105.6); amended: 06/21/2016 (renumbered as Board Policy 105-6)"


def test_a_pdf_policy_with_no_bracketed_history_has_no_version():
    assert states.source_version("A policy with no history line.\n", "policy", "hawaii", "pdf") == ""
