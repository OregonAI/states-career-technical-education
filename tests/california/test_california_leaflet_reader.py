"""Seam: src.states.california.ctc_leaflet_to_text (issue #108): the shared reader's lines, with the leaflet's own rules for
line breaks inside a paragraph and for pictures."""
from src.states import california

PAGE = (b"<html><body><nav>menu</nav><article><h1>Leaflet</h1><p>Reference:<br>Title 5, Section 80025.5.</p>"
        b"<p><img src='f.png' alt='a long description of a form'></p><ol><li>one</li></ol>"
        b"<p>Last Updated: January 2024</p></article><footer>foot</footer></body></html>")


def test_a_line_break_inside_a_paragraph_is_a_space_and_a_picture_is_not_text():
    assert california.ctc_leaflet_to_text(PAGE).splitlines() == [
        "Leaflet", "Reference: Title 5, Section 80025.5.", "1. one", "Last Updated: January 2024"]
