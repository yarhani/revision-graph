import re
from dataclasses import dataclass

MATH_BLOCK_DELIM = re.compile(r"(?<!\$)\$\$(?!\$)")
FIELD_NAMES = {"num:": "num", "aliases:": "aliases", "follows from:": "follows_from",
    "checks condition:": "checks_condition", "similar proof:": "similar_proof", "check:": "check"}
OPENER_NAMES = {
    **{name: name for name in ("def", "andif", "then", "proof", "note", "warn")},
    "if": "if_",
    "andif": "if_",
    "definition": "def",
    "warning": "warn"
}



@dataclass(kw_only=True)
class LabeledLine:
    line_num: int
    label: str
    text: str



# Label each line by the type of data it contains

def classify(line_text: str) -> str:
    """Return a label for one line: 'blank', 'metadata_heading', 'code_fence', 'section_heading',
    'item_heading', 'item_fields', 'item_opener', 'item_bullet', 'item_step', or 'unknown'.
    """

    if line_text.strip() == "":
        return "blank"
    if line_text.lower().rstrip().startswith("# metadata"):
        return "metadata_heading"
    if line_text.startswith("```"):
        return "code_fence"
    if line_text.startswith("# "):
        return "section_heading"
    if line_text.startswith("## "):
        return "item_heading"
    if line_text.lower().startswith(tuple(FIELD_NAMES)):
        return "item_fields"
    if line_text.lower().rstrip(" \t") in OPENER_NAMES:
        return "item_opener"
    if re.match(r"^([\t ]*)[-*+] ", line_text):
        return "item_bullet"
    if re.match(r"^([\t ]*)\d+[.)] ", line_text):
        return "item_step"
    return "unknown"


# Replace labeled_lines.append(record) with yield record, and remove the list. The function then hands over one record at a time, as each line is labelled, and the storing stage pulls each record as soon as it is produced:
# for record in label_lines(lines):
#    handle_line(record, state)
def label_lines(lines: list[str]) -> list[LabeledLine]:
    """Return a list of labeled lines, given a list of lines
    """

    labeled_lines = []
    in_code_block = False
    in_math_block = False

    for num, text in enumerate(lines, start=1):
        label = classify(text)

        if in_code_block and label != "code_fence":
            label = "code_text"
        if in_math_block:
            label = "math_text"
        if label == "unknown" and text.strip(" \t").startswith("$$") and text.strip(" \t").endswith("$$"):
            label = "math_text"

        labeled_line = LabeledLine(line_num=num, label=label, text=text)
        labeled_lines.append(labeled_line)

        if label == "code_fence":
            in_code_block = not in_code_block
        if len(MATH_BLOCK_DELIM.findall(text.strip(" \t"))) % 2 == 1:
            in_math_block = not in_math_block

    return labeled_lines


def parse_file(path: str) -> list[LabeledLine]:
    """Return a list of labeled lines of a given file
    """
    
    with open(path, encoding="utf-8") as document:
        return label_lines(document.read().splitlines())
    

# Debugging entry point: print each line's number, label and text.
# Usage: python3 -m src.revision_graph.parser path/to/notes.md
if __name__ == "__main__":
    import sys
    for record in parse_file(sys.argv[1]):
        print(f"{record.line_num:4}  {record.label:16}  {record.text!r}")
