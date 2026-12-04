"""Seam: src.html_reader, the HTML tree reader every state's page readers share (`parse`, `find`, `render`).
The fixture is real bytes: the committed snapshot of Minnesota's Perkins plan block a on the DOL WIOA State Plan
Portal (https://wioaplans.dol.gov/), copied unchanged, so every expected line below is a line of the committed document
`_meta/snapshots/mn-perkins-plan-a.txt`."""
from pathlib import Path

from src import html_reader

PAGE = (Path(__file__).resolve().parent / "fixtures" / "shared" / "dol-portal-mn-a.html").read_bytes()


def answer_lines(raw=PAGE, **options):
    tree = html_reader.parse(raw)
    answer = html_reader.find(tree, lambda n: "plan-answer__value" in n.classes)
    return html_reader.render(answer, **options)


def test_a_bulleted_item_is_one_line_opening_with_a_dash():
    assert "- Collaboration with PELSB to implement the Tiered Licensing System" in answer_lines()


def test_a_paragraph_is_one_line_and_the_page_furniture_is_not_text():
    lines = answer_lines()
    assert any(line.startswith("As the eligible agency for the administration of Career and Technical Education in the "
                               "state, Minnesota State Colleges and Universities, or Minnesota State, works closely")
               for line in lines)
    assert not any("<" in line or "plan-answer" in line for line in lines)


def test_skip_drops_a_node_and_what_is_in_it():
    lines = answer_lines(skip=lambda n: n.tag == "ul")
    assert "- Collaboration with PELSB to implement the Tiered Licensing System" not in lines
    assert "- Data research reporting and analysis support for local school districts" not in lines


def test_trim_rewrites_each_line_before_its_marker_is_added():
    lines = answer_lines(trim=lambda line: line.replace("Collaboration with", "Working with"))
    assert "- Working with PELSB to implement the Tiered Licensing System" in lines


def test_a_numbered_item_in_a_list_that_starts_at_n_is_numbered_n():
    """The portal writes each item as its own `<ol start="2">`; the committed document printed it as "1."."""
    lines = answer_lines()
    assert ("2. State Leadership: the secondary/postsecondary split of state leadership funds will be distributed as "
            "42% secondary and 58% postsecondary.") in lines
    assert not any(line.startswith("1. State Leadership") for line in lines)


def test_a_list_without_a_start_is_numbered_from_one_and_each_item_counts_on():
    raw = b'<ol><li>first</li><li>second</li></ol><ol start="5"><li>fifth</li><li>sixth</li></ol>'
    lines = html_reader.render(html_reader.parse(raw))
    assert lines == ["1. first", "2. second", "5. fifth", "6. sixth"]


def test_a_start_that_is_not_a_whole_number_is_ignored():
    lines = html_reader.render(html_reader.parse(b'<ol start="two"><li>a</li><li>b</li></ol>'))
    assert lines == ["1. a", "2. b"]
