"""Export a revision-graph Course to other formats.

to_dot writes the course as a Graphviz DOT graph: one node per item,
labelled with its ID and coloured counts of conditions, statements and
proof steps, and one edge per connection, styled by type. Run as a
module to print a notes file's graph as DOT text, ready to pipe into dot.
"""

import argparse
import math
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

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

NODE_COLOURS: dict[str, tuple[str, str]] = {
    "D": ("#2E7D32", "#E8F5E9"),   # green
    "F": ("#6A1B9A", "#F3E5F5"),   # purple
    "P": ("#C62828", "#FFEBEE"),   # red
    "X": ("#00838F", "#E0F7FA"),   # teal
    "A": ("#EF6C00", "#FFF3E0"),   # orange
    "C": ("#AD1457", "#FCE4EC"),   # pink
    "?": ("#000000", "#FFFFFF"),   # black on white
}

TAG_COLOURS = {ConnectionType.CONDITION: "#2E7D32", ConnectionType.MENTION: "#6A1B9A"}

EDGE_STYLES: dict[ConnectionType, str] = {
    ConnectionType.CONDITION:               'penwidth=2.5, color="#2E7D32", fontcolor="#2E7D32"',
    ConnectionType.MENTION:                 'penwidth=2.5, color="#6A1B9A", fontcolor="#6A1B9A"',
    ConnectionType.PROOF:                   'penwidth=2.5, color="#C62828", fontcolor="#C62828"',
    ConnectionType.WELL_DEFINEDNESS:        'penwidth=2.5, color="#B8860B", fontcolor="#B8860B"',
    ConnectionType.TECHNIQUE_JUSTIFICATION: 'penwidth=2.5, color="#00838F", fontcolor="#00838F"',
    ConnectionType.CANONICAL_APPLICATION:   'penwidth=2.5, color="#EF6C00", fontcolor="#EF6C00"',
    ConnectionType.NECESSITY_OF_CONDITION:  'penwidth=2.5, color="#AD1457", fontcolor="#AD1457"',
    ConnectionType.SIMILARITY_OF_PROOF:     'penwidth=2.5, color="#616161", fontcolor="#616161", style=dashed, dir=none, constraint=false',
}

STATEMENT_BLOCKS = ("conclusions", "definition", "example", "method")

REVISION_WEIGHTS: dict[str, float] = {
    "conditions": 1.0,
    "statements": 1.0,
    "proof_steps": 3.0,
    "c_in": 3.0,
    "m_in": 1.0,
    "p_in": 3.0,
    "p_out": 3.0,
    "w_in": 1.0,
    "t_in": 1.0,
    "a_in": 1.0,
    "n_in": 1.0,
    "s_in": 0.0,
}

# First underscore with at least 8 characters before it and 6 after
NAME_BREAK = re.compile(r"(.{8,}?_)(?=.{6})")
SPLIT_NAME = re.compile(r'(<text[^>]*>[^<]*_)</text>\s*<text[^>]*?( x="[^"]*" y="[^"]*")[^>]*>([^<]*)</text>')

MIN_FONTSIZE = 12
MAX_FONTSIZE = 24
LOGISTIC_STEEPNESS = 30    # higher: sharper split between small and big
LOGISTIC_CENTRE = 0.3      # fraction of the weight range where the split falls

HUB_THRESHOLD = 2   # cross-section c/m edges a definition needs to count as a hub
HUB_EDGE_TYPES = (ConnectionType.CONDITION, ConnectionType.MENTION)

def logistic(x: float) -> float:
    return 1 / (1 + math.exp(-LOGISTIC_STEEPNESS * (x - LOGISTIC_CENTRE)))

def count_attributes(holders, attr: str) -> str:
    """Top-level entry counts of attr in each holder, joined with '+', or '' if none has it."""
    if not any(hasattr(h, attr) for h in holders):
        return ""
    return "+".join(
        str(sum(1 for entry in getattr(h, attr) if entry.depth == 0))
        for h in holders
        if hasattr(h, attr)
    )


def colour_text(text: str, colour: str) -> str:
    return f'<FONT COLOR="{colour}"><B>{text}</B></FONT>' if text else ""


def edge_counts(connections) -> Counter:
    """Each item's incoming edges by type and direction, keyed like (id, "p_in")."""
    counts: Counter = Counter()
    for c in connections:
        counts[c.target, f"{c.letter.value}_in"] += 1
        counts[c.source, f"{c.letter.value}_out"] += 1
    return counts


def revision_weight(item, holders, edges: Counter) -> float:
    """Font size growing with how much an item asks to revise, from 8 to 20."""
    def total(attr: str) -> int:
        return sum(
            sum(1 for entry in getattr(h, attr) if entry.depth == 0)
            for h in holders
            if hasattr(h, attr)
        )

    counts = {
        "conditions": total("conditions"),
        "statements": sum(total(attr) for attr in STATEMENT_BLOCKS),
        "proof_steps": total("proof_steps"),
    }
    
    weight = sum(REVISION_WEIGHTS.get(name, 0) * n for name, n in counts.items())
    weight += sum(
        w * edges[item.id, name]
        for name, w in REVISION_WEIGHTS.items()
        if name.endswith("_in")
    )
    if item.letter in "PX":
        weight += REVISION_WEIGHTS["p_out"] * edges[item.id, "p_out"]
    
    return weight


def node_fontsize(weight: float, min_weight: float, max_weight: float) -> int:
    """Font size scaled so the course's weights span the full range of sizes."""
    if max_weight == min_weight:
        return MIN_FONTSIZE
    scaling = (weight - min_weight) / (max_weight - min_weight)
    low, high = logistic(0), logistic(1)
    scaling = (logistic(scaling) - low) / (high - low)
    return round(MIN_FONTSIZE + (MAX_FONTSIZE - MIN_FONTSIZE) * scaling)


def crosses_section(connection, course: Course) -> bool:
    """Whether a condition or mention edge leaves its source's section."""
    source, target = course.items[connection.source], course.items[connection.target]
    return connection.letter in HUB_EDGE_TYPES and source.section != target.section


def foundations(course: Course) -> set[str]:
    """Definitions with many condition or mention edges into other sections."""
    counts = Counter(
        c.source for c in course.connections
        if course.items[c.source].letter == "D" and crosses_section(c, course)
    )
    return {item_id for item_id, n in counts.items() if n >= HUB_THRESHOLD}

    
def to_dot(course: Course) -> str:

    items = course.items.values()
    connections = course.connections

    lines = [f'digraph "{course.code}" {{', 'mclimit=4;', 'node [fontname="DejaVu Sans Mono", fontsize=15];', 'nodesep=0.1', 'splines=polyline', 'edge [fontname="DejaVu Sans Mono", fontsize=15];' ]

    # Compute all node weights first, so fontsize can be scaled to the min and max weights
    holders_of = {
        item.id: item.clauses if isinstance(item, HAS_CLAUSES) and item.clauses else [item]
        for item in items
    }
    weights = {item.id: revision_weight(item, holders_of[item.id], edge_counts(connections)) for item in items}
    max_weight = max(weights.values(), default=0)
    min_weight = min(weights.values(), default=0)

    # Hide hub edges, and display the source node as a tag on the target node
    hubs = foundations(course)
    hidden = [c for c in connections if c.source in hubs and crosses_section(c, course)]
    tags_of: dict[str, list[tuple[str, ConnectionType]]] = {}
    for c in hidden:
        tags_of.setdefault(c.target, []).append((c.source, c.letter))

    for item in items:
        holders = item.clauses if isinstance(item, HAS_CLAUSES) and item.clauses else [item]

        outline, fill = NODE_COLOURS[item.letter]

        size = node_fontsize(weights[item.id], min_weight, max_weight)
        style = f'shape=box, fontsize={size}, style=filled, width=0, height=0, penwidth=2.5, color="{outline}", fillcolor="{fill}"'

        letter = colour_text(item.letter, outline)
        conditions = colour_text(count_attributes(holders, "conditions"), "#2E7D32") + "," if count_attributes(holders, "conditions") else ""
        statements = next((colour_text(c, "#6A1B9A") for attr in STATEMENT_BLOCKS if (c := count_attributes(holders, attr))), "")
        proof_steps = (
            ";" + colour_text(count_attributes(holders, "proof_steps"), "#C62828")
            if Opener.PROOF in ALLOWED_OPENERS[item.letter] and count_attributes(holders, "proof_steps")
            else ""
        )
        count = conditions + statements + proof_steps
        name = NAME_BREAK.sub(r"\1<BR/>", item.id, count=1)
        label = f"{letter}&#160;{name}&#160;{count}" if count else f"{letter}&#160;{item.id}"

        if item.id in tags_of:
            tag_size = max(6, size // 1.5)
            tags = ', '.join(
                f'<FONT COLOR="{TAG_COLOURS[letter]}">{source}</FONT>'
                for source, letter in sorted(tags_of[item.id])
            )
            label = (
                f'<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="0" CELLPADDING="0">'
                f'<TR><TD>{label}</TD></TR>'
                f'<TR><TD ALIGN="LEFT"><FONT POINT-SIZE="{tag_size}" COLOR="#616161">{tags}</FONT></TD></TR>'
                f'</TABLE>'
            )            
        lines.append(f'    "{item.id}" [label=<{label}>, {style}];')
    
    for connection in connections:
        if connection in hidden:
            continue
        section_weight = ", weight=3" if course.items[connection.source].section == course.items[connection.target].section else ""
        lines.append(f'    "{connection.source}" -> "{connection.target}" [{EDGE_STYLES[connection.letter]}{section_weight}];')

    lines.append("}")
    return "\n".join(lines)


def to_svg(dot_text: str) -> str:
    """Render DOT text as SVG through Graphviz.

    The graph first goes through unflatten, which spreads leaf nodes over
    several layers and stacks disconnected nodes in short chains, making a
    wide, shallow graph narrower. The SVG keeps the spaces in labels, which
    browsers would otherwise strip.
    """
    staggered = subprocess.run(
        ["unflatten", "-l", "3", "-f", "-c", "4"],
        input=dot_text, capture_output=True, text=True, check=True,
    ).stdout
    result = subprocess.run(["dot", "-Tsvg"], input=staggered, capture_output=True, text=True, check=True)
    svg =  result.stdout.replace("<svg ", '<svg xml:space="preserve" ', 1)
    return SPLIT_NAME.sub(r"\1<tspan\2>\3</tspan></text>", svg)

# Command-line entry point: export a notes file's graph.
# Diagnostics go to standard error. With -o, the graph is written as SVG;
# without it, DOT text is printed to standard output:
#   python3 -m src.revision_graph.export path/to/notes.md -o out/a0.svg
#   python3 -m src.revision_graph.export path/to/notes.md | dot -Tsvg -o out/a0.svg
if __name__ == "__main__":
    argparser = argparse.ArgumentParser(description="Write a revision-graph notes file as a DOT graph.")
    argparser.add_argument("path", help="the notes file to convert")
    argparser.add_argument("-o", "--output", help="write the graph as SVG to this file")
    args = argparser.parse_args()

    course, diagnostics = parse_file(args.path)

    # Keep standard output for the DOT text alone
    for diagnostic in diagnostics:
        print(f"{args.path}:{diagnostic.line_num}: {diagnostic.severity.value}: {diagnostic.message}",
              file=sys.stderr)


    dot_text = to_dot(course)
    if args.output:
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(to_svg(dot_text), encoding="utf-8")
    else:
        print(dot_text)