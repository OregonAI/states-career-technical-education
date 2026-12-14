"""Seams: src.perkins_links (what a document's own text cites of the Perkins Act, and the id each cite names in
federal-reference), the mapping file it reads (`_meta/perkins-act-sections.yml`), and the two places the links
are written and checked (`src.ingest.frontmatter_for` / `check`, and `perkins_links.apply_to_file`, the offline
pass for documents already ingested).

Every sentence below is a real sentence of the document named beside it (issue #141), except the cases whose
name starts with "made-up", which are written to pin a rule the corpus does not yet exercise. Expected ids are literals
read from federal-reference's own frontmatter (`act_section`, `citation`), never computed from the mapping."""
import re
import shutil
from pathlib import Path

import pytest
import yaml

from src import perkins_links as pl

ROOT = Path(__file__).resolve().parent.parent
FIXTURE_FR = ROOT / "tests" / "fixtures" / "perkins-links" / "federal-reference"
SHA = "b7ea81211acdd32cca8379a77aaf68cb2508a00d"


def refs(text):
    return pl.links_for(text)


# ---- the mapping: built from federal-reference's own frontmatter, never typed ------------------------------------

def test_the_mapping_is_read_from_federal_references_own_act_section_values():
    m = pl.build_mapping(FIXTURE_FR)
    # federal-reference instruments/20-usc-2342.md: `act_section: '122'`, `citation: 20 USC 2342`
    assert m["sections"]["20-usc-2342"] == {"usc": "2342", "act_section": "122"}
    # 2306a is a letter section the Act numbers 8
    assert m["sections"]["20-usc-2306a"] == {"usc": "2306a", "act_section": "8"}
    # 2308 is credited to another act: it has a Code section and no Act section
    assert m["sections"]["20-usc-2308"] == {"usc": "2308", "act_section": None}


def test_a_section_the_chapter_lists_but_federal_reference_does_not_hold_stops_the_refresh(tmp_path):
    fr = tmp_path / "fr"
    shutil.copytree(FIXTURE_FR, fr)
    (fr / "instruments" / "20-usc-2342.md").unlink()
    with pytest.raises(ValueError, match="2342"):
        pl.build_mapping(fr)


def test_an_act_section_that_disagrees_with_the_chapter_listing_stops_the_refresh(tmp_path):
    fr = tmp_path / "fr"
    shutil.copytree(FIXTURE_FR, fr)
    chapter = fr / "_meta" / "usc-chapters" / "20-usc-ch44.yml"
    chapter.write_text(chapter.read_text().replace('act_section: "122"', 'act_section: "123"'))
    with pytest.raises(ValueError, match="2342"):
        pl.build_mapping(fr)


def test_the_committed_mapping_is_well_formed_and_names_where_it_came_from():
    m = yaml.safe_load((ROOT / "_meta" / "perkins-act-sections.yml").read_text())
    assert re.fullmatch(r"[0-9a-f]{40}", m["federal_reference_commit"])
    assert m["federal_reference_repo"] == "OregonAI/federal-reference"
    ids, act = set(), set()
    for sid, row in m["sections"].items():
        assert re.fullmatch(r"20-usc-23\d\d[a-z]?|20-usc-24[01]\d", sid), sid
        assert sid == f"20-usc-{row['usc']}"
        assert 2301 <= int(re.match(r"\d+", row["usc"]).group()) <= 2414
        assert row["act_section"] is None or re.fullmatch(r"\d{1,3}", row["act_section"]), sid
        if row["act_section"] is not None:
            assert row["act_section"] not in act, f"Act section {row['act_section']} mapped twice"
            act.add(row["act_section"])
        ids.add(sid)
    assert len(ids) == len(m["sections"])


def test_the_committed_mapping_carries_the_ids_the_issue_names():
    m = pl.load_mapping()
    # issue #141: `20-usc-2342` is "State plan (Perkins Act section 122)"
    assert m.by_act["122"] == "20-usc-2342"
    assert m.by_act["135"] == "20-usc-2355"
    assert m.by_usc["2301"] == "20-usc-2301"
    assert "2308" in m.by_usc and "2308" not in m.by_act.values()


# ---- cites by the Act's own section number -----------------------------------------------------------------------

@pytest.mark.parametrize("doc, sentence, want", [
    ("ky-perkins-plan-a", "the required stakeholders outlined in section 122 of Perkins V (See Appendix F for", ["20-usc-2342"]),
    ("co-perkins-plan-c", "activities under Section 135 of Perkins and according to our state-level guidance", ["20-usc-2355"]),
    ("oh-perkins-plan-c", "Applicants must follow all requirements of section 134 of the Perkins Act. All required", ["20-usc-2354"]),
    ("ks-perkins-plan-c", "Section 211(b)(1)(D) of Perkins V allows the State to establish a baseline", ["20-usc-2391"]),
    ("ky-perkins-grant-management-manual", "Section 324(c) of Perkins V provides that", []),   # 324 is held nowhere
    ("fl-perkins-plan-b", "professional development as defined in Perkins V Section 3(40) for staff", ["20-usc-2302"]),
    ("ga-tcsg-perkins-local-application-handbook", "Perkins V Local Application\n\nSEC. 134. [20 U.S.C. 2354] LOCAL APPLICATION", ["20-usc-2354"]),
    ("ct-perkins-plan-app-k", "Section 3(48) of the Perkins V law, in CCP with high quality", ["20-usc-2302"]),
    ("made-up: wrapped line", "in accordance with Section\n    122 of Perkins V. Ten percent", ["20-usc-2342"]),
])
def test_a_section_number_the_text_ties_to_perkins_in_the_same_phrase_is_linked(doc, sentence, want):
    assert refs(sentence) == [f"federal-reference:{i}" for i in want], doc


def test_a_list_of_sections_ending_in_of_the_act_links_each_section_the_text_names():
    text = ("Funds under Section 111 and Section 112(c) of Perkins V are allocated by the formula "
            "in section 131 of Perkins V.")
    assert refs(text) == ["federal-reference:20-usc-2321", "federal-reference:20-usc-2322",
                          "federal-reference:20-usc-2351"]


def test_a_numbered_blank_after_a_section_is_not_another_section():
    # fl-perkins-plan-b: the form's own list numbering follows the cite
    assert refs("in accordance with Perkins V Section 134(c)(2)(B)(i) and 4. ______ coincide with the Requirements") == [
        "federal-reference:20-usc-2354"]


def test_a_later_item_of_a_list_is_linked_without_its_own_section_word():
    # wa-sbctc-perkins-grant-guidelines
    assert refs("expenditure under Sections 135(b)(5)(S) or 224 of Perkins V for Page 11") == [
        "federal-reference:20-usc-2355", "federal-reference:20-usc-2414"]


def test_a_cite_to_a_section_federal_reference_does_not_hold_is_reported_not_linked():
    # il-perkins-plan-app-j: "General Administration (Perkins Section 136(d)): organized"
    cites = pl.find_cites("General Administration (Perkins Section 136(d)): organized")
    assert [(c.form, c.key, c.id) for c in cites] == [("act-section", "136", None)]
    assert pl.links_for("General Administration (Perkins Section 136(d)): organized") == []


@pytest.mark.parametrize("doc, sentence", [
    ("ky-perkins-grant-management-manual",
     "to meet the requirements of Section 504 of the Rehabilitation Act of 1973 with respect to ensuring equal access to CTE."),
    ("mn-perkins-plan-c", "is outlined in Section 4 of the Minnesota Perkins V Operational Guide. Minnesota State partners"),
    ("ny-perkins-plan-a", "(as such term is defined in section 101(a)(4) of title 10, United States Code)"),
    ("co-cte-administrators-handbook", "as further outlined in section 12.8. 10.12.1 Complaint Procedures"),
    ("or-cte-policy-guidebook", "According to Section 2 of the Perkins IV Act—with language as amended by"),
    ("or-cte-policy-guidebook", "as amended by Section 6 of Perkins\n   V—the purpose of the Act is to develop"),
    ("made-up: state section beside Perkins", "a Perkins V plan must meet section 122, and the State's own Section 12 applies"),
    ("made-up: older Act", "under section 135 of Perkins III the State shall"),
    ("made-up: older Act", "under section 135 of Perkins II the State shall"),
    ("made-up: 1984 Act", "Section 113 of the Perkins Act of 1984 requires"),
    ("made-up: regulations", "Section 3 of the Perkins V regulations defines"),
    ("ak-perkins-plan-c", "Alaska will distribute the funds allocated in Section 111 of the Act to districts"),   # no doc_type given: "the Act" never defined
])
def test_a_section_number_that_is_not_the_perkins_acts_is_not_linked(doc, sentence):
    assert refs(sentence) == [], doc


def test_a_perkins_cite_is_not_the_section_of_the_law_that_follows_it():
    # al-perkins-plan-b: Perkins V section 122 is followed, with no punctuation, by WIOA's section 103
    sentence = ("The combined plan will meet the requirements of section 122 of Perkins V section 103 of the "
                "Workforce Innovation and Opportunity Act (29 U.S.C. 3113).")
    assert refs(sentence) == ["federal-reference:20-usc-2342"]


# ---- "the Act" is Perkins only where the document says so --------------------------------------------------------

TN_DEFINES = ("the following definitions apply and as set forth in the\nStrengthening Career and Technical Education "
              "for the 21 st Century Act (“Perkins V” or “the Act”) and\nstate law and policy.")
TN_USES = "programs that meet\n                the requirements of section 135 of the Act;\n"
VT_DEFINES = ("As required by the Strengthening\nCareer and Technical Education for the 21st Century Act (Act), and "
              "according to the definition of")
VT_USES = "the Required Uses of Funds in Section 135(b) of\nthe Act. Professional development plans"


def test_the_act_is_perkins_in_a_document_that_defines_it_so():
    assert refs(TN_DEFINES + " ... " + TN_USES) == ["federal-reference:20-usc-2355"]       # tn-local-application-guide-fy25
    assert refs(VT_DEFINES + " ... " + VT_USES) == ["federal-reference:20-usc-2355"]       # vt-perkins-plan-2020


def test_the_act_is_not_perkins_where_the_document_never_says_so():
    assert refs(TN_USES) == []
    # ky-krs-157-069: a state session law, whose "this Act" is Kentucky's
    assert refs('2021 Ky. Acts ch. 40, sec. 3 provides: "Whereas Section 1(5) of this Act [subsection (5) of this '
                'statute] codifies') == []


def test_a_definition_that_names_another_act_does_not_make_the_act_perkins():
    assert refs('the Education Code (the “Act”). Section 135 of the Act applies') == []


# ---- "the Act" in a Perkins plan (owner ruling of 2026-12-14) ----------------------------------------------------
# In a document whose doc_type is perkins_plan, "section N of the Act" and "the Act, section N" cite the Perkins Act
# even where the document never defines "the Act". Other doc types are unchanged. Sentences are real, from held
# perkins_plan documents that never define "the Act", except "made-up" cases.

def plan(text):
    return pl.links_for(text, doc_type="perkins_plan")


@pytest.mark.parametrize("doc, sentence, want", [
    ("ak-perkins-plan-c", "Alaska will distribute the funds allocated in Section 111 of the Act to districts", ["2321"]),
    ("tn-perkins-plan-c", "using the formula as outlined in section 131(a) of the Act.", ["2351"]),
    ("tn-perkins-plan-c", "per Section 132 (b) of the Act. No postsecondary institution", ["2352"]),
    ("fl-perkins-plan-c", "calculated based on Section 131 and Section 112 (c) of the Act. In Florida", ["2322", "2351"]),
    ("al-perkins-plan-c", "Funds are allocated according to the formula given in the Act, Section 131(a)(1)(2). Based on", ["2351"]),
    ("nj-perkins-plan-front", "is introduced in Section 3 of the Act and is", ["2302"]),
    ("ct-perkins-plan-cover", "consistent with section 122(c) of Perkins V. Pursuant to section 122(b)(1) of the Act.", ["2342"]),
])
def test_the_act_in_a_perkins_plan_is_perkins_though_the_plan_never_defines_it(doc, sentence, want):
    assert plan(sentence) == [f"federal-reference:20-usc-{i}" for i in want], doc


@pytest.mark.parametrize("doc, doc_type, sentence", [
    ("made-up doc_type, real sentence of ak-perkins-plan-c", "policy", "Alaska will distribute the funds allocated in Section 111 of the Act to districts"),
    ("made-up: a procedure", "procedure", "as set out in the Act, Section 131(a), the district applies"),
    ("made-up: a statute", "statute", "the amount under section 131 of the Act shall be paid"),
    ("made-up: no doc_type", None, "the amount under section 131 of the Act shall be paid"),
])
def test_the_act_outside_a_perkins_plan_is_still_perkins_only_where_the_document_says_so(doc, doc_type, sentence):
    assert pl.links_for(sentence, doc_type=doc_type) == [], doc


@pytest.mark.parametrize("sentence", [
    "Section 504 of the Rehabilitation Act of 1973 applies, and funds under section 131 of the Act are allocated",
    "under section 116 of WIOA and section 113 of the Act, the State reports",
    "the Elementary and Secondary Education Act (ESEA) requires, and section 131 of the Act",
    "services under the Individuals with Disabilities Education Act (IDEA) as set out in section 135 of the Act",
    "the Workforce Innovation and Opportunity Act (WIOA), as described in the Act, section 131",
    "the Carl D. Perkins Vocational and Technical Education Act of 1998 ... section 135 of the Act",
    "as Perkins IV required in section 135 of the Act",
])
def test_the_act_in_a_perkins_plan_that_follows_another_named_act_is_not_linked(sentence):
    # made-up: no held plan has another act named within 200 characters before a "the Act" cite (measured 2026-12-14)
    assert plan(sentence) == []


def test_the_act_section_form_links_in_a_plan_that_defines_the_act_too():
    # vt-perkins-plan-2020 defines "(Act)" and says "under the Act, Section 131(e) requires"
    assert plan(VT_DEFINES + " ... under the Act, Section 131(e) requires") == ["federal-reference:20-usc-2351"]
    assert pl.links_for(VT_DEFINES + " ... under the Act, Section 131(e) requires") == []   # other doc types unchanged


def test_the_act_section_form_does_not_take_another_acts_section():
    # made-up: the section belongs to another act named after it
    assert plan("as the Act, section 131 of the Rehabilitation Act of 1973, provides") == []


def test_the_act_in_a_perkins_plan_that_defines_it_as_another_act_is_not_perkins():
    assert plan('the Education Code (the \u201cAct\u201d). Section 135 of the Act applies') == []


def test_a_named_perkins_cite_in_a_plan_is_unchanged_by_the_ruling():
    assert plan("section 122 of Perkins V and section 131 of the Act") == ["federal-reference:20-usc-2342",
                                                                          "federal-reference:20-usc-2351"]


def test_a_plan_the_ingester_writes_and_checks_links_the_act(tmp_path, monkeypatch):
    from src import ingest
    src = {"id": "xx-perkins-plan-c", "jurisdiction": "oregon", "title": "Demo", "doc_type": "perkins_plan",
           "citation": "Demo 1", "url": "https://example.org/x", "tags": ["a"], "issuing_body": "", "why_relevant": "w"}

    class Snap:
        fresh = True
        sha256 = "0" * 64
        raw_path = tmp_path / "x"

    monkeypatch.setattr(ingest, "conversion_notes", lambda *a: "notes")
    monkeypatch.setattr(ingest, "doc_dates", lambda *a: (None, ""))
    text = "funds under Section 111 of the Act to districts"
    fm = ingest.frontmatter_for(src, "html", text, Snap(), tmp_path / "xx-perkins-plan-c.md")
    assert fm["relationships"]["references_external"] == ["federal-reference:20-usc-2321"]
    assert ingest.link_problems("xx-perkins-plan-c", fm, text) == []
    assert ingest.link_problems("xx-perkins-plan-c", {**fm, "doc_type": "policy"}, text) != []


def test_the_pass_links_the_act_in_a_plan_and_touches_nothing_else(tmp_path):
    from corpus_toolkit.repo import parse_frontmatter
    doc = tmp_path / "plan.md"
    doc.write_text("---\nid: xx-plan\ndoc_type: perkins_plan\nrelationships:\n  implements: []\n"
                   "  references_external: []\n  related: []\n---\n\n## Full text\n\n"
                   "Funds under Section 111 of the Act go to districts.\n", encoding="utf-8")
    before = doc.read_text()
    assert pl.apply_to_file(doc) is True
    after = doc.read_text()
    assert after.replace("  references_external:\n  - federal-reference:20-usc-2321\n",
                         "  references_external: []\n") == before
    assert pl.apply_to_file(doc) is False


# ---- cites by the U.S. Code ---------------------------------------------------------------------------------------

@pytest.mark.parametrize("doc, sentence, want", [
    ("nv-nrs-388-cte", "has the meaning ascribed to it in 20 U.S.C. § 2302(12).", ["20-usc-2302"]),
    ("ky-krs-156-802", "allowed by 20 U.S.C. sec. 2322(a)(2) shall be reserved", ["20-usc-2322"]),
    ("va-8vac20-120", "§ 121 (20 USC § 2341)). Local education agencies", ["20-usc-2341"]),
    ("vt-perkins-plan-2020", "pursuant to 16 V. S. A § 41 and 20 U. S. C. 2342 Perkins V State Plan", ["20-usc-2342"]),
    ("ny-perkins-overview", "Sec. 2. [20 U.S.C. 2301]. Eligibility Requirements", ["20-usc-2301"]),
    ("dc-perkins-plan-app-c", "funds under Perkins V Section 135[20 U.S.C. 2355] to use those funds", ["20-usc-2355"]),
    ("tn-expenditure-local-implementation-guide", "Act (Perkins V), 20 U.S. Code § 2302 (referred to", ["20-usc-2302"]),
    ("wi-wtcs-perkins-grant-guidelines", "needs (20 U.S. Code § 2354(c)). Despite", ["20-usc-2354"]),
    ("ca-cccco-perkins-pd-handbook", "(20 U.S.C. § 2343(b)(2)) the State and the colleges", ["20-usc-2343"]),
    ("ar-car-6-pt-300", "is codified at 20 U.S.C.\n§ 2301 et seq. \"CTE\" means", ["20-usc-2301"]),
    ("co-cccs-bp-9-30", "Title 20 USC 2301 et seq.; CCHE Policies", ["20-usc-2301"]),
])
def test_a_u_s_code_cite_into_the_perkins_chapter_is_linked(doc, sentence, want):
    assert refs(sentence) == [f"federal-reference:{i}" for i in want], doc


def test_et_seq_links_the_section_the_cite_names_and_does_not_expand_to_the_chapter():
    assert refs("codified at 20 U.S.C. §2301 et seq., as amended; career and academic") == ["federal-reference:20-usc-2301"]


def test_a_range_links_only_the_first_section_it_names():
    # ky-kar-705-4-231 prints the range without its dash
    assert refs("Technical Education for the 21st Century Act, 20 U.S.C. 2301 2414 (Perkins V). Federal funds") == [
        "federal-reference:20-usc-2301"]
    assert refs("STATUTES TO: KRS 156.029, 20 U.S.C. 2301-2414") == ["federal-reference:20-usc-2301"]


def test_a_u_s_code_cite_to_a_perkins_chapter_section_the_code_does_not_print_is_reported():
    # ri-rigl-16-53 (this one is also refused for its public law, below); a plain cite stands for the rule
    cites = pl.find_cites("a provision of 20 U.S.C. § 2331(b), are provided with equal access")
    assert [(c.form, c.key, c.id) for c in cites] == [("usc", "2331", None)]


def test_a_cite_into_another_chapter_of_title_20_is_none_of_this_corpus_links():
    # nv-nrs / ESEA, FERPA and IDEA cites sit in the same documents as the Perkins ones
    assert pl.find_cites("20 U.S.C. 7114 and 20 U.S.C. § 1232g and 20 U.S.C. § 1400") == []
    assert refs("42 U.S.C. 2301 is not Title 20 and 20 USC 6311 neither") == []


def test_a_cite_inside_an_older_public_laws_citation_is_not_read_as_the_current_section():
    # ri-rigl-16-53: the 1984 act's section 113, which the Code section 2323 no longer prints
    sentence = "of United States Public Law 98-524, 20 U.S.C. § 2323(a)(1).\nHistory of Section."
    assert refs(sentence) == []


def test_a_cite_to_the_current_acts_own_public_law_is_still_read():
    assert refs("(Pub. L. 115-224), 20 U.S.C. § 2323(a)(1) governs") == ["federal-reference:20-usc-2323"]


# ---- the result ---------------------------------------------------------------------------------------------------

def test_links_are_distinct_and_in_code_order_whichever_form_cites_them():
    text = ("section 135 of Perkins V ... 20 U.S.C. 2301 ... section 135 of Perkins V ... 20 USC 2354 ... "
            "Perkins V Section 3(48) ... 20 U.S.C. § 2354")
    assert refs(text) == ["federal-reference:20-usc-2301", "federal-reference:20-usc-2302",
                          "federal-reference:20-usc-2354", "federal-reference:20-usc-2355"]


def test_text_that_cites_nothing_links_nothing():
    assert refs("A school district shall submit its application by June 30.") == []
    assert refs("") == []


# ---- the document's text, and the offline pass --------------------------------------------------------------------

DOC = """---
id: demo-doc
title: Demo
relationships:
  implements: []
  implemented_by: []
  references_external: []
  related:
  - demo-other
  supersedes: []
tags:
- a
---

> **NON-AUTHORITATIVE.** copy.

# Demo

## At a glance

Mentions section 122 of Perkins V in prose of its own that is not the source's.

## Full text

The plan is required by section 135 of Perkins V.

## Curator notes

Notes cite 20 U.S.C. 2301.
"""


def test_only_the_full_text_is_read_not_the_curators_words():
    assert pl.full_text(DOC.split("\n---\n", 1)[1]).strip() == "The plan is required by section 135 of Perkins V."


def test_the_pass_rewrites_the_links_and_nothing_else_of_the_document(tmp_path):
    p = tmp_path / "demo-doc.md"
    p.write_text(DOC)
    assert pl.apply_to_file(p) is True
    new = p.read_text()
    assert new == DOC.replace("  references_external: []\n",
                              "  references_external:\n  - federal-reference:20-usc-2355\n")
    assert new.split("\n---\n", 1)[1] == DOC.split("\n---\n", 1)[1]          # body bytes untouched


def test_the_pass_is_idempotent(tmp_path):
    p = tmp_path / "demo-doc.md"
    p.write_text(DOC)
    pl.apply_to_file(p)
    once = p.read_bytes()
    assert pl.apply_to_file(p) is False
    assert p.read_bytes() == once


def test_the_pass_removes_a_link_the_text_no_longer_supports(tmp_path):
    p = tmp_path / "demo-doc.md"
    p.write_text(DOC.replace("  references_external: []\n",
                             "  references_external:\n  - federal-reference:20-usc-2342\n"))
    assert pl.apply_to_file(p) is True
    assert "20-usc-2342" not in p.read_text() and "20-usc-2355" in p.read_text()


def test_a_document_with_no_links_is_left_byte_for_byte(tmp_path):
    p = tmp_path / "demo-doc.md"
    plain = DOC.replace("section 135 of Perkins V", "the statute")
    p.write_text(plain)
    assert pl.apply_to_file(p) is False
    assert p.read_text() == plain


def test_the_rewritten_frontmatter_is_what_the_toolkits_writer_would_write(tmp_path):
    from corpus_toolkit.documents import render_document
    from corpus_toolkit.repo import parse_frontmatter
    text = pl.set_references_external(DOC, ["federal-reference:20-usc-2355"])
    p = tmp_path / "demo-doc.md"
    p.write_text(text)
    fm, body = parse_frontmatter(p)
    assert fm["relationships"]["references_external"] == ["federal-reference:20-usc-2355"]
    assert fm["relationships"]["related"] == ["demo-other"]
    dumped = yaml.safe_dump(fm["relationships"], sort_keys=False, default_flow_style=False)
    assert "".join("  " + line for line in dumped.splitlines(True)) in render_document(fm, body)


# ---- the ingester ---------------------------------------------------------------------------------------------------

def test_the_ingester_writes_the_links_its_text_cites(tmp_path, monkeypatch):
    from src import ingest
    src = {"id": "demo-doc", "jurisdiction": "oregon", "title": "Demo", "doc_type": "policy", "citation": "Demo 1",
           "url": "https://example.org/x", "tags": ["a"], "issuing_body": "", "why_relevant": "w"}

    class Snap:
        fresh = True
        sha256 = "0" * 64
        raw_path = tmp_path / "x"

    monkeypatch.setattr(ingest, "conversion_notes", lambda *a: "notes")
    monkeypatch.setattr(ingest, "doc_dates", lambda *a: (None, ""))
    fm = ingest.frontmatter_for(src, "html", "Required by section 135 of Perkins V and 20 U.S.C. 2301.", Snap(),
                                tmp_path / "demo-doc.md")
    assert fm["relationships"]["references_external"] == ["federal-reference:20-usc-2301",
                                                          "federal-reference:20-usc-2355"]
    assert "last_verified" not in fm and "verified_by" not in fm      # the owner fills them at review


def test_a_link_the_text_does_not_derive_is_an_ingest_problem():
    from src import ingest
    msgs = ingest.link_problems("demo-doc", {"relationships": {"references_external": []}},
                                "Required by section 135 of Perkins V.")
    assert msgs and "demo-doc" in msgs[0] and "20-usc-2355" in msgs[0]
    assert ingest.link_problems("demo-doc", {"relationships": {"references_external": ["federal-reference:20-usc-2355"]}},
                                "Required by section 135 of Perkins V.") == []


def test_every_committed_document_carries_exactly_the_links_its_text_cites():
    """The offline proof that no link is typed by hand: re-derive each from the document's own `## Full text`."""
    from corpus_toolkit import config as cfg
    from corpus_toolkit.repo import content_files, parse_frontmatter
    config = cfg.load(ROOT / "_meta" / "corpus.yml")
    wrong = []
    for path in content_files(config):
        fm, body = parse_frontmatter(path)
        have = (fm.get("relationships") or {}).get("references_external") or []
        want = pl.links_for(pl.full_text(body), doc_type=fm.get("doc_type"))
        if [h for h in have if h.startswith("federal-reference:")] != want:
            wrong.append(path.name)
    assert wrong == []


def test_the_links_the_corpus_holds_all_resolve_in_the_mapping():
    from corpus_toolkit import config as cfg
    from corpus_toolkit.repo import content_files, parse_frontmatter
    known = {f"federal-reference:{i}" for i in pl.load_mapping().by_usc.values()}
    config = cfg.load(ROOT / "_meta" / "corpus.yml")
    for path in content_files(config):
        fm, _ = parse_frontmatter(path)
        for ref in (fm.get("relationships") or {}).get("references_external") or []:
            assert ref in known, (path.name, ref)
