"""Seam: the `snapshot` hook of src/states/arkansas.py. The Code of Arkansas Rules serves one section per page and its
tree of parts, subparts and sections as data; a part is one document, so the snapshot of a part is its page, the data
that lists its subparts, and for each subpart the data that lists its sections and every section page, in the order
the site lists them."""
import base64
import json

import pytest

import car_fixtures as car
from seedutil import make_corpus, make_fetcher
from src import states

SRC = {"id": "ar-car-6-pt-106", "url": car.PART_URL, "format": "html", "jurisdiction": "arkansas",
       "doc_type": "rule", "citation": "6 CAR pt. 106", "title": "Part 106. Rule Governing Career-Ready Pathways to Diploma",
       "tags": ["level-secondary"], "why_relevant": "x"}


def snapshot(tmp_path, refetch=False, routes=None, calls=None):
    cfg = make_corpus(tmp_path, [SRC])
    fetcher = make_fetcher(cfg, routes if routes is not None else car.routes(), calls)
    hook = states.hook("arkansas", "snapshot")
    assert hook is not None, "the Arkansas module has no snapshot hook"
    return hook(SRC, fetcher, tmp_path / "snap" / "ar-car-6-pt-106.html", refetch)


def test_a_part_is_fetched_page_then_subparts_then_each_subparts_sections_in_the_sites_order(tmp_path):
    calls = []
    raw, fresh = snapshot(tmp_path, calls=calls)
    assert fresh is True
    assert calls == [car.PART_URL, car.SUBPARTS_URL, car.SECTIONS_URL] + [car.section_url(s) for s in car.SECTION_IDS]
    assert (tmp_path / "snap" / "ar-car-6-pt-106.html").read_bytes() == raw


def test_the_snapshot_holds_the_bytes_of_every_page_as_served(tmp_path):
    raw, _ = snapshot(tmp_path)
    for sid in car.SECTION_IDS:
        assert (car.FIX / f"section-{sid}.html").read_bytes() in raw
    assert (car.FIX / "part.html").read_bytes() in raw


def test_a_snapshot_already_on_disk_is_not_fetched_again_unless_asked(tmp_path):
    snapshot(tmp_path)
    calls = []
    raw, fresh = snapshot(tmp_path, calls=calls)
    assert calls == [] and fresh is False and raw
    calls = []
    snapshot(tmp_path, refetch=True, calls=calls)
    assert len(calls) == 10


def test_a_page_the_site_refuses_is_an_error_not_a_shorter_part(tmp_path):
    routes = car.routes()
    routes[car.section_url(54486)] = (404, b"")
    with pytest.raises(Exception, match="404"):
        snapshot(tmp_path, routes=routes)
    assert not (tmp_path / "snap" / "ar-car-6-pt-106.html").exists()


def with_appendix(routes):
    """The subpart list of a part that also lists an appendix (the node as the site serves it for 6 CAR pt. 368,
    Appendix B) and the real appendix PDF behind its link `/Rules/AppendixDocument?appendixID=20&partID=1305`."""
    nodes = json.loads(routes[car.SUBPARTS_URL][1])
    nodes.append({**nodes[0], "nodeType": "APPENDIX", "subpartID": None, "appendixID": 20,
                  "nodeCitation": "6 CAR pt. 106, Appendix A",
                  "nodeTextFull": "Appendix A. Minimum Professional Standards for Technical Instructional Personnel"})
    routes[car.SUBPARTS_URL] = (200, json.dumps(nodes).encode())
    routes[car.APPENDIX_URL] = (200, car.APPENDIX_PDF.read_bytes())
    return routes


def test_an_appendix_is_fetched_as_the_file_the_site_links_after_the_last_section(tmp_path):
    calls = []
    raw, _ = snapshot(tmp_path, routes=with_appendix(car.routes()), calls=calls)
    assert calls[-1] == car.APPENDIX_URL and len(calls) == 11
    marker = f"<!-- car-record: {car.APPENDIX_URL} -->\n".encode()
    body = raw.split(marker)[1].split(b"\n")[0]
    assert base64.b64decode(body) == car.APPENDIX_PDF.read_bytes()


def test_an_appendix_the_site_does_not_serve_is_an_error_not_a_shorter_part(tmp_path):
    routes = with_appendix(car.routes())
    routes[car.APPENDIX_URL] = (404, b"")
    with pytest.raises(Exception, match="404"):
        snapshot(tmp_path, routes=routes)
    assert not (tmp_path / "snap" / "ar-car-6-pt-106.html").exists()


def test_a_node_that_is_neither_subpart_nor_appendix_is_refused(tmp_path):
    routes = car.routes()
    nodes = json.loads(routes[car.SUBPARTS_URL][1])
    routes[car.SUBPARTS_URL] = (200, json.dumps(nodes + [{**nodes[0], "nodeType": "SECTION"}]).encode())
    with pytest.raises(ValueError, match="unexpected"):
        snapshot(tmp_path, routes=routes)


def test_other_hosts_are_left_to_the_shared_single_get(tmp_path):
    cfg = make_corpus(tmp_path, [SRC])
    fetcher = make_fetcher(cfg, {})
    hook = states.hook("arkansas", "snapshot")
    assert hook({**SRC, "url": "https://wioaplans.dol.gov/node/688076"}, fetcher, tmp_path / "x.html", False) is None
