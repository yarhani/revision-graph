"""Tests for src/revision_graph/parser.py.

Boilerplate only: fill in the case tables yourself, writing each expected
value from the format spec, not from the parser's current output.
Run from the repository root with:  python -m pytest
"""

import pytest

from src.revision_graph.parser import classify, label_lines


# ---------------------------------------------------------------------------
# classify: one line in, one label out
# ---------------------------------------------------------------------------

CLASSIFY_CASES = [
    # (line, expected label)
    # Write tabs as "\t" so they are visible, e.g. ("\t- text", "...").
]


@pytest.mark.parametrize("line, expected", CLASSIFY_CASES)
def test_classify(line, expected):
    assert classify(line) == expected


# ---------------------------------------------------------------------------
# label_lines: several lines in, so that fence and maths modes are exercised
# ---------------------------------------------------------------------------

LABEL_LINES_CASES = [
    # (list of lines, list of expected labels, one per line)
    # A short description as the third element names the case in pytest output.
]


@pytest.mark.parametrize(
    "lines, expected",
    [case[:2] for case in LABEL_LINES_CASES],
    ids=[case[2] for case in LABEL_LINES_CASES],
)
def test_label_lines(lines, expected):
    labels = [record.label for record in label_lines(lines)]
    assert labels == expected


def test_line_numbers_start_at_one():
    records = list(label_lines(["first", "second"]))
    assert [record.line_num for record in records] == [1, 2]