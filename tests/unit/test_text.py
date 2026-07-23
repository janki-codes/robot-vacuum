from __future__ import annotations

from vacuum_service.text_helpers import count_of


def test_single_item_is_not_pluralised():
    assert count_of(1, "gap") == "1 gap"


def test_multiple_items_are_pluralised():
    assert count_of(3, "gap") == "3 gaps"
