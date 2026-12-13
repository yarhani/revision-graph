import re
from dataclasses import dataclass, field


@dataclass(kw_only=True)
class LabeledLine:
    line_num: int
    label: str
    text: str


def classify(line_text: str) -> str:
    """Return a label for one line: 'blank', 'metadata_heading', 'fence', 'section_heading', 
    'item_heading', 'item_fields', 'item_opener', 'item_bullet', 'item_step', or 'unknown'.
    """
    
    if line_text.strip() == '':
        return 'blank'
    if line_text.lower().startswith('# metadata'):
        return 'metadata_heading'
    if line_text.startswith('```'):
        return 'fence'
    if line_text.startswith('# '):
        return 'section_heading'
    if line_text.startswith('## '):
        return 'item_heading'
    if line_text.lower().startswith(('num:', 'aliases:', 'follows from:', 'checks condition:', 'similar proof:', 'check:')):
        return 'item_fields'
    if line_text.lower().rstrip(" \t") in {'def', 'definition', 'if', 'andif', 'then', 'proof', 'note', 'warn', 'warning'}:
        return 'item_opener'
    if re.match(r"^([\t ]*)[-*+] ", line_text):
        return 'item_bullet'
    if re.match(r"^([\t ]*)\d+[.)] ", line_text):
        return 'item_step'
    return 'unknown'


def label_lines(lines: list[str]) -> list[LabeledLine]:
    """Return a list of labeled lines, given a list of lines
    """
    
    labeled_lines = []
    fence_mode = False
    
    for num, text in enumerate(lines, start=1):
        label = classify(text)

        if label == 'fence': 
            fence_mode = not fence_mode
            labeled_line = LabeledLine(line_num=num, label=label, text=text)
        elif fence_mode:
            labeled_line = LabeledLine(line_num=num, label='fenced_text', text=text)
        else:
            labeled_line = LabeledLine(line_num=num, label=label, text=text)

        labeled_lines.append(labeled_line)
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