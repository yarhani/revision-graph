"""Tests for src/revision_graph/parser.py.

Expected values follow docs/format.md.
Run from the repository root with:  python3 -m pytest
"""

import pytest

from src.revision_graph.parser import classify, label_lines

CLASSIFY_CASES = [
    # (line, expected label)
    ("", "blank"),
    ("# METADATA", "metadata_heading"),
    ("# metadata", "metadata_heading"),
    ("# LA.1 Vector spaces and linear maps", "section_heading"),
    ("## D basis", "item_heading"),
    ("num: A0/1.4c | aliases: basis", "item_fields"),
    ("well-defined by: [[quot_sp_is_vec_sp]]", "item_fields"),
    ("if", "item_opener"),
    ("PROOF", "item_opener"),
    ("proof notes", "item_opener"),
    ("- $U = V$", "list_entry"),
    ("* $U = V$", "list_entry"),
    ("1. Choose a [[basis]]", "list_entry"),
    ("\t- a nested entry", "list_entry"),
    ("-no space after the marker", "unknown"),
    ("if V is finite dimensional", "unknown"),
    ("a sentence outside any entry", "unknown"),
]


@pytest.mark.parametrize("line, expected", CLASSIFY_CASES)
def test_classify(line, expected):
    assert classify(line) == expected


def test_line_numbers_start_at_one():
    records = list(label_lines(["first", "second"]))
    assert [record.line_num for record in records] == [1, 2]
