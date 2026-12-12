"""Seam: src.states.idaho.manual_html_to_text (issue #108). A list item whose text sits in a paragraph is one line, its bullet
first: the manual's bullets used to be written alone on a line above the item's text."""
from src.states import idaho

PAGE = (b'<html><head><meta name="generator" content="pandoc"></head><body><h1>Manual</h1>'
        b'<ul><li><p>View your endorsements on your educator credential:</p></li><li>Find the assignments</li></ul>'
        b'<div id="htmlwidget-abc123" class="datatables html-widget"></div>'
        b'<script type="application/json" data-for="htmlwidget-abc123">'
        b'{"x":{"container":"<table><thead><tr><th>Code</th><th>Name</th></tr></thead></table>","data":[["1"],["Math"]]}}'
        b'</script></body></html>')


def test_a_bullet_stays_on_the_line_of_its_items_text_and_a_widget_is_its_table():
    assert idaho.manual_html_to_text(PAGE).splitlines() == [
        "Manual",
        "• View your endorsements on your educator credential:",
        "• Find the assignments",
        "Code | Name",
        "1 | Math",
    ]


def test_a_text_that_prints_an_escaped_entity_is_mirrored_as_printed_not_unescaped_twice():
    page = PAGE.replace(b"Find the assignments", b"Use &amp;lt;b&amp;gt; for bold")
    assert "• Use &lt;b&gt; for bold" in idaho.manual_html_to_text(page).splitlines()


def test_a_greater_than_sign_in_an_attribute_of_a_widget_cell_or_header_is_not_text():
    """#116 item 2 (review): widget cells and headers are fragments read by the shared tree reader; a tag-stripping regex
    ends a tag at the `>` inside an attribute value and keeps the rest as words."""
    page = (b'<html><head><meta name="generator" content="pandoc"></head><body><div id="htmlwidget-abc123" class="datatables html-widget"></div>'
            b'<script type="application/json" data-for="htmlwidget-abc123">'
            b'{"x":{"container":"<table><thead><tr><th><b title=\\"a>b\\">Code</b></th><th>Name</th></tr></thead></table>",'
            b'"data":[["<a title=\\"a>b\\">1</a>"],["<table><tr><td>E1</td><td><i title=\\"c>d\\">Math</i></td></tr></table>"]]}}'
            b'</script></body></html>')
    assert idaho.manual_html_to_text(page).splitlines() == ["Code | Name", "1 | E1 Math"]
