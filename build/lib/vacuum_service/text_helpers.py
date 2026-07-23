"""Wording helpers for report text."""

from __future__ import annotations


def count_of(quantity: int, noun: str) -> str:
    """Render a count with its noun, pluralised by adding 's'."""
    if quantity == 1:
        return f"1 {noun}"
    return f"{quantity} {noun}s"
