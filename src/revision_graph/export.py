"""Export a revision-graph Course to other formats.

to_dot writes the course as a Graphviz DOT graph: one node per item,
labelled with its ID and coloured counts of conditions, statements and
proof steps, and one edge per connection, styled by type. Run as a
module to print a notes file's graph as DOT text, ready to pipe into dot.
"""

import argparse
import sys

from .model import (
    ALLOWED_OPENERS,
    HAS_CLAUSES,
    ConnectionType,
    Course,
    Opener,
)
from .parser import (
    parse_file,
)

NODE_STYLES: dict[str, str] = {
    "D": 'shape=box, style=filled, penwidth=2.5 color=green, fillcolor="#E8F5E9"',
    "F": 'shape=box, style=filled, penwidth=2.5, color=purple, fillcolor="#F3E5F5"',
    "P": 'shape=box, style=filled, penwidth=2.5, color=red, fillcolor="#FFEBEE"',
    "X": 'shape=box, style=filled, penwidth=2.5, color=brown, fillcolor="#EFEBE9"',
    "A": 'shape=box, style=filled, penwidth=2.5, color=orange, fillcolor="#FFF3E0"',
    "C": 'shape=box, style=filled, penwidth=2.5, color=pink, fillcolor=#"FCE4EC"',
    "?": 'shape=box, style=filled, penwidth=2.5, color=black, fillcolor=white',
}

EDGE_STYLES: dict[ConnectionType, str] = {
    ConnectionType.CONDITION: 'label=c, color=green, fontcolor=green',
    ConnectionType.MENTION: 'label=m, color=purple, fontcolor=purple',
    ConnectionType.PROOF: 'label=p, color=red, fontcolor=red',
    ConnectionType.WELL_DEFINEDNESS: 'label=w, color=blue, fontcolor=blue',
    ConnectionType.TECHNIQUE_JUSTIFICATION: 'label=t, color=brown, fontcolor=brown',
    ConnectionType.CANONICAL_APPLICATION: 'label=a, color=orange, fontcolor=orange',
    ConnectionType.NECESSITY_OF_CONDITION: 'label=n, color=pink, fonotcolor=pink',
    ConnectionType.SIMILARITY_OF_PROOF: 'label=s, color=grey, fontcolor=grey',
}

STATEMENT_BLOCKS = ("conclusions", "definition", "example", "method")


def count_attributes(holders, attr: str) -> str:
    """Counts of attr in each holder, joined with '+', or '' if none has it."""
    if not any(hasattr(h, attr) for h in holders):
        return ""
    return "+".join(str(len(getattr(h, attr, []))) for h in holders)

def colour_text(text: str, colour: str) -> str:
    return f'<FONT COLOR="{colour}"><B>{text}</B></FONT>' if text else ""


def to_dot(course: Course) -> str:

    items = course.items.values()
    connections = course.connections
    
    lines = [f'digraph "{course.code}" {{', 'node [fontname="DejaVu Sans Mono"];', 'edge [fontname="DejaVu Sans Mono"];' ]


    for item in items:
        holders = item.clauses if isinstance(item, HAS_CLAUSES) and item.clauses else [item]

        conditions = colour_text(count_attributes(holders, "conditions"), "green") + "," if count_attributes(holders, "conditions") else ""    
        statements = next((colour_text(c, "purple") for attr in STATEMENT_BLOCKS if (c := count_attributes(holders, attr))), "")
        proof_steps = (
            ";" + colour_text(count_attributes(holders, "proof_steps"), "#C62828")
            if Opener.PROOF in ALLOWED_OPENERS[item.letter] and count_attributes(holders, "proof_steps")
            else ""
        )
        count = conditions + statements + proof_steps
        label = f"{item.id}&#160;{count}" if count else item.id

        lines.append(f'    "{item.id}" [label=<{label}>, {NODE_STYLES[item.letter]}];')
    
    for connection in connections:
        lines.append(f'    "{connection.source}" -> "{connection.target}" [{EDGE_STYLES[connection.letter]}];')

    lines.append("}")
    return "\n".join(lines)



# Command-line entry point: write a notes file's graph as DOT text.
# Diagnostics go to standard error, so standard output can be piped to dot:
#   python3 -m src.revision_graph.export path/to/notes.md | dot -Tsvg -o out/a0.svg
if __name__ == "__main__":
    argparser = argparse.ArgumentParser(description="Write a revision-graph notes file as a DOT graph.")
    argparser.add_argument("path", help="the notes file to convert")
    args = argparser.parse_args()

    course, diagnostics = parse_file(args.path)

    # Keep standard output for the DOT text alone
    for diagnostic in diagnostics:
        print(f"{args.path}:{diagnostic.line_num}: {diagnostic.severity.value}: {diagnostic.message}",
              file=sys.stderr)

    print(to_dot(course))