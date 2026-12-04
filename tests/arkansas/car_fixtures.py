"""Real bytes of 6 CAR pt. 106 (Rule Governing Career-Ready Pathways to Diploma) as the Code of Arkansas Rules served them
on 2026-12-03 through the corpus Fetcher: the part page, the site's tree data for its subparts and for the sections of
subpart 1, and the seven section pages."""
from pathlib import Path

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "arkansas" / "car-106"
BASE = "https://codeofarrules.arkansas.gov"
PART_URL = (f"{BASE}/Rules/Rule?levelType=part&titleID=6&chapterID=47&subChapterID=67&partID=1305"
            "&subPartID=&sectionID=")
SECTION_IDS = (54484, 54485, 54486, 54487, 54488, 54489, 54490)
TREE = f"{BASE}/Home/GetRulesTreeViewData?levelType="
IDS = "titleID=6&chapterID=47&subchapterID=67&partID=1305"
SUBPARTS_URL = f"{TREE}SUBPART&{IDS}&subpartID="
SECTIONS_URL = f"{TREE}SECTION&{IDS}&subpartID=8279"


def section_url(sid):
    return (f"{BASE}/Rules/Rule?levelType=section&titleID=6&chapterID=47&subChapterID=67&partID=1305"
            f"&subPartID=8279&sectionID={sid}")


def routes():
    r = {PART_URL: (200, (FIX / "part.html").read_bytes()),
         SUBPARTS_URL: (200, (FIX / "subparts.json").read_bytes()),
         SECTIONS_URL: (200, (FIX / "sections-8279.json").read_bytes())}
    for sid in SECTION_IDS:
        r[section_url(sid)] = (200, (FIX / f"section-{sid}.html").read_bytes())
    return r


# A real appendix PDF (6 CAR pt. 368, Appendix B, fetched 2026-12-03 through the Fetcher), served here as if it were the
# appendix of part 106.
APPENDIX_PDF = FIX.parent / "car-368-appendix-b.pdf"
APPENDIX_URL = f"{BASE}/Rules/AppendixDocument?appendixID=20&partID=1305"
