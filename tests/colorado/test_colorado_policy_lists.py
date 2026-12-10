"""Seam: src.states.colorado.policy_html_to_text (issue #108). A line a <br> starts inside a nested list item keeps the item's
indentation, as the shared reader writes it for every state."""
from src.states import colorado

PAGE = (b"<html><body><main><div><h1>Policy</h1><ul><li>Top<ul><li>Option 2<br>*As determined by the process</li></ul></li></ul>"
        b"<div class='wp-block-cccs-social-share'>Share</div></div></main></body></html>")


def test_a_continuation_line_inside_a_nested_item_keeps_the_items_indent():
    assert colorado.policy_html_to_text(PAGE).splitlines() == [
        "Policy", "• Top", "  • Option 2", "  *As determined by the process"]
