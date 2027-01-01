"""Parse a revision-graph notes file into a Course.

Each line is labelled (label_lines), then handled in order, building items
in a ParseState; connections are found from the items' links afterwards.
Problems are reported as diagnostics rather than raised. Run as a module to
check a file from the command line.
"""

import argparse
import re
import sys
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from pprint import pprint

from .model import (
    ALLOWED_CONNECTIONS,
    ALLOWED_FIELDS,
    ALLOWED_OPENERS,
    ATTRIBUTE_CONNECTIONS,
    FIELD_WORDS,
    HAS_CLAUSES,
    ITEM_CLASSES,
    LINK_FIELDS,
    OPENER_ATTRIBUTES,
    OPENER_WORDS,
    SYMMETRIC,
    Clause,
    Connection,
    ConnectionType,
    Course,
    Definition,
    Entry,
    Item,
    Opener,
    Unknown,
)

MATH_BLOCK_DELIM = re.compile(r"(?<!\$)\$\$(?!\$)")
ITEM_HEADING = re.compile(r"^## ([A-Z])(?: (\S+))? *$")
FIELD_DELIMS = re.compile(r":(\|:)*")
LIST_ENTRY = re.compile(r"^([\t ]*)(?:[-*+]|\d+[.)]) (.*)$")
WIKILINK = re.compile(r"\[\[([^\[\]]+)\]\]")

@dataclass(kw_only=True)
class LabeledLine:
    line_num: int
    label: str
    text: str


class Severity(Enum):
    """How much a diagnostic matters. Neither severity stops the course being built.

    ERROR: the course leaves out or misplaces something the file says, so the
    affected part should not be trusted until the file is fixed.
    WARNING: the course shows what the file says, but something looks wrong
    or was corrected in a harmless way.
    """
    
    ERROR = "error"
    WARNING = "warning"


@dataclass(frozen=True, slots=True, kw_only=True)
class Diagnostic:
    line_num: int
    severity: Severity
    message: str


@dataclass
class ParseState:
    current_section: str | None = None
    current_item: Item | None = None
    current_opener: Opener | None = None
    items: dict[str, Item] = field(default_factory=dict)
    connections: list[Connection] = field(default_factory=list)    
    diagnostics: list[Diagnostic] = field(default_factory=list)


# Label each line by the type of data it contains

def classify(line_text: str) -> str:
    """Return a label for one line: 'blank', 'metadata_heading', 'code_fence', 'section_heading',
    'item_heading', 'item_fields', 'item_opener', 'list_entry', or 'unknown'.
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
    if line_text.lower().startswith(tuple(FIELD_WORDS)):
        return "item_fields"
    if line_text.lower().rstrip(" \t") in OPENER_WORDS:
        return "item_opener"
    if LIST_ENTRY.match(line_text):
        return "list_entry"
    return "unknown"


def label_lines(lines: list[str]) -> Iterator[LabeledLine]:
    """Yield each line with its label.
    
    Lines inside a code fence or a $$ block are labelled as block text,
    without being classified, so the modes carry over from line to line.
    """

    in_code_block = False
    in_math_block = False

    for num, text in enumerate(lines, start=1):
        label = classify(text)

        if in_code_block and label != "code_fence":
            label = "code_text"
        elif in_math_block:
            label = "math_text"
            
        if label == "unknown" and text.strip(" \t").startswith("$$") and text.strip(" \t").endswith("$$"):
            label = "math_text"

        if label == "code_fence":
            in_code_block = not in_code_block
        elif label != "code_text" and len(MATH_BLOCK_DELIM.findall(text.strip(" \t"))) % 2 == 1:
            in_math_block = not in_math_block

        yield LabeledLine(line_num=num, label=label, text=text)
        



# Store the data in each line to the appropriate place
def report(state: ParseState, line: int, severity: Severity, message: str) -> None:
    """Record a problem found while parsing."""
    state.diagnostics.append(Diagnostic(line_num=line, severity=severity, message=message))


# Create a placeholder item where necessary
def start_placeholder(state: ParseState, line_num: int, prefix: str) -> Item:
    """Create, store and make current a '?' item for content with no valid heading.

    The ID is the prefix and the line number, which is unique and cannot
    clash with a real ID, since real IDs never contain '#'.
    """
    cls = ITEM_CLASSES["?"]
    item_id = f"{prefix}#{line_num}"
    item = cls(id=item_id, line_num=line_num, section=state.current_section)

    state.items[item_id] = item
    state.current_item = item
    return item


def handle_section_heading(labeled_line: LabeledLine, state: ParseState) -> None:
    """Make a '# CODE Title' heading's code the current section.

    Items that follow belong to this section until the next section
    heading.
    """

    state.current_item = None
    state.current_opener = None
    
    name = labeled_line.text.removeprefix("# ").strip()
    # Normalize if the current section is METADATA
    state.current_section = "METADATA" if name.upper() == "METADATA" else name


def handle_item_heading(labeled_line: LabeledLine, state: ParseState) -> None:
    """Create the item for a '## X id' heading and make it the current item.

    Problems are reported, but an item is always created where possible,
    so that the lines under the heading have somewhere to go.
    """
    
    state.current_opener = None

    line_text = labeled_line.text
    m = ITEM_HEADING.match(line_text)

    # classify() should only label lines that match ITEM_HEADING,
    # so this means the two tests disagree.
    if m is None:
        start_placeholder(state=state, line_num=labeled_line.line_num, prefix="malformed")
        report(state, labeled_line.line_num, Severity.ERROR, f"malformed item heading {line_text!r}")
        return
    else:
        letter, item_id = m.groups()

    # Keep parsing with the placeholder class, so that later lines are
    # still checked; the error stops the model from being built.
    if letter not in ITEM_CLASSES:
        report(state, labeled_line.line_num, Severity.ERROR,
            f"unknown type letter {letter!r}; expected one of {', '.join(ITEM_CLASSES)}")
        letter = "?"

    # If there is no ID, treat the node as a draft. Give it a unique placeholder ID.
    if item_id is None:
        report(state, labeled_line.line_num, Severity.WARNING,
            f"item without ID; renamed to draft#{labeled_line.line_num}")
        item_id = f"draft#{labeled_line.line_num}"

    # Rename rather than skip, so the duplicate's content stays visible.
    # Line numbers are unique and real IDs never contain '#'.
    if item_id in state.items:
        new_id = f"{item_id}#{labeled_line.line_num}"
        report(state, labeled_line.line_num, Severity.ERROR, f"duplicate ID {item_id!r}; renamed to {new_id!r}")
        item_id = new_id

    cls = ITEM_CLASSES[letter]
    state.current_item = cls(id=item_id, line_num=labeled_line.line_num, section=state.current_section)
    state.items[item_id] = state.current_item


def handle_item_fields(labeled_line: LabeledLine, state: ParseState) -> None:
    text = labeled_line.text
    item = state.current_item

    delims = "".join(char for char in text if char in ":|")
    if FIELD_DELIMS.fullmatch(delims) is None:
        report(state, labeled_line.line_num, Severity.ERROR, f"malformed field line {text!r}; expected 'name: value', with further fields separated by ' | '")
        return

    if item is None:
        item = start_placeholder(state=state, line_num=labeled_line.line_num, prefix="orphan")
        report(state, labeled_line.line_num, Severity.ERROR,
            f"fields found before any item; moved to placeholder item {item.id!r}")

    for part in text.split("|"):
        key, _, value = part.partition(":")
        key = key.strip().lower()
        value = value.strip()

        attr = FIELD_WORDS.get(key)
        if attr not in ALLOWED_FIELDS[item.letter]:
            report(state, labeled_line.line_num, Severity.ERROR, f"{key!r} is unknown or not allowed in {item.letter} item {item.id!r}")
            continue
        if getattr(item, FIELD_WORDS[key]):
            report(state, labeled_line.line_num, Severity.ERROR, f"field {key!r} is already declared for item {item.id!r}")
            continue
        if not value:
            report(state, labeled_line.line_num, Severity.WARNING, f"field {key!r} was empty, so a value was not assigned")
            continue

        if attr == "aliases" or attr in LINK_FIELDS:
            value = [part.strip() for part in value.split(",") if part.strip()]

        setattr(item, FIELD_WORDS[key], value)


def handle_item_opener(labeled_line: LabeledLine, state: ParseState) -> None:
    """Make an opener line ('if', 'then', 'def', ...) the current opener.

    Later list entries go to the block it opens. An opener before any
    item starts an orphan placeholder. An opener not allowed for the item's
    type is reported, and its block is ignored by the list entry handler. For
    items with clauses, 'if', 'andif', 'then' and 'proof' also check the
    clause order and start new clauses as needed.
    """

    state.current_opener = Opener(labeled_line.text.lower().rstrip(" \t"))

    item = state.current_item
    opener = state.current_opener


    if item is None:
        item = start_placeholder(state=state, line_num=labeled_line.line_num, prefix="orphan")
        report(state, labeled_line.line_num, Severity.ERROR,
            f"opener {labeled_line.text!r} found before any item; moved to placeholder item {item.id!r}")

    if opener not in ALLOWED_OPENERS[item.letter]:
        report(state, labeled_line.line_num, Severity.ERROR,
            f"{opener.value!r} not allowed in {item.letter} item {item.id!r}; block ignored")
        return

    if isinstance(item, HAS_CLAUSES):
        # Clause order: 'if' (first clause only) or 'andif' (later clauses),
        # then 'then', then optionally 'proof'.
        #
        #   opener   error if                                    otherwise
        #   if       a clause already exists                     start a clause
        #   andif    no clause, or current clause has no then    start a clause
        #   then     current clause already has conclusions      start a clause if none
        #   proof    no clause, or no conclusions; or a proof    start a clause if none
        #            already present
        #
        # Clauses are still started after an error, so parsing can continue.
        clause = item.clauses[-1] if item.clauses else None
        match opener:
            case Opener.IF:
                if clause is not None:
                    report(state, labeled_line.line_num, Severity.ERROR,
                        f"'if' after an existing clause in {item.id!r}; use 'andif' for further conditions")
                item.clauses.append(Clause())
            case Opener.ANDIF:
                if clause is None:
                    report(state, labeled_line.line_num, Severity.WARNING,
                        f"'andif' with no earlier clause in {item.id!r}; use 'if' for the first clause")
                elif not clause.conclusions:
                    report(state, labeled_line.line_num, Severity.ERROR,
                        f"'andif' before the current clause's 'then' in {item.id!r}")
                item.clauses.append(Clause())
            case Opener.THEN:
                if clause is None:
                    item.clauses.append(Clause())
                elif clause.conclusions:
                    report(state, labeled_line.line_num, Severity.ERROR,
                        f"second 'then' in one clause of {item.id!r}; use 'andif' to start a new clause")
            case Opener.PROOF:
                if clause is None or not clause.conclusions:
                    report(state, labeled_line.line_num, Severity.ERROR,
                        f"'proof' before 'then' in {item.id!r}")
                    if clause is None:
                        item.clauses.append(Clause())
                elif clause.proof_steps:
                    report(state, labeled_line.line_num, Severity.ERROR,
                        f"second 'proof' in one clause of {item.id!r}")
            case _:
                # Nothing more needs to be done if the opener is def, method, note, etc.
                pass
     

def handle_list_entry(labeled_line: LabeledLine, state: ParseState) -> None:
    """Store a bullet or numbered step in the block opened by the current opener.

    The entry goes to the current clause if it holds that block, otherwise
    to the item. Its depth comes from the indent (one tab or 4 spaces per
    level); malformed indents and jumps of more than one level are corrected
    with a warning. Entries before any item or opener are reported and
    dropped; entries in a block ignored at its opener are dropped silently.
    Step numbers are not stored.
    """

    item = state.current_item
    opener = state.current_opener

    if item is None or opener is None:
        report(state, labeled_line.line_num, Severity.ERROR,
            "list entry before any item heading or opener; ignored")
        return

    if opener not in ALLOWED_OPENERS[item.letter]:
        return        # already reported at the opener; discard silently

    m = LIST_ENTRY.match(labeled_line.text)
    assert m is not None
    indent, content = m.groups()
    content = content.rstrip()
    if " " in indent:
        # Space indents: 4 per level
        if "\t" in indent or len(indent) % 4 != 0:
            report(state, labeled_line.line_num, Severity.WARNING,
                "indent malformed, please use 4 spaces or 1 tab for an indent; estimated indent has been applied")
        new_depth = len(indent) // 4
    else:
        # Tab indents:  1 per level
        new_depth = len(indent)

    attr = OPENER_ATTRIBUTES[opener]
    target = item
    if isinstance(item, HAS_CLAUSES) and item.clauses and hasattr(item.clauses[-1], attr):
        target = item.clauses[-1]
    entries = getattr(target, attr)
    
    max_depth = entries[-1].depth + 1 if entries else 0    
    if new_depth > max_depth:
        report(state, labeled_line.line_num, Severity.WARNING,
            f"indent of depth {new_depth} is too deep here; nest one level at a time (read as depth {max_depth})")
        new_depth = max_depth

    entry = Entry(depth=new_depth, text=content, line_num=labeled_line.line_num)
    entries.append(entry)


def handle_block_text(labeled_line: LabeledLine, state: ParseState) -> None:
    item = state.current_item
    opener = state.current_opener
    text = labeled_line.text

    if item is None or opener is None:
        report(state, labeled_line.line_num, Severity.ERROR,
            "block before any item heading or opener; ignored")
        return

    if opener not in ALLOWED_OPENERS[item.letter]:
        return        # already reported at the opener; discard silently

    attr = OPENER_ATTRIBUTES[opener]
    target = item
    if isinstance(item, HAS_CLAUSES) and item.clauses and hasattr(item.clauses[-1], attr):
        target = item.clauses[-1]
        
    entries = getattr(target, attr)

    if not entries:
        entries.append(Entry(depth=0, text=text, line_num=labeled_line.line_num))
    else:
        entries[-1].text = entries[-1].text + "\n" + text
    

def handle_line(labeled_line: LabeledLine, state: ParseState) -> None:
    if state.current_section == "METADATA" and labeled_line.label != "section_heading":
        return
    match labeled_line.label:
        case "blank":
            return
        case "math_text" | "code_text" | "code_fence":
            handle_block_text(labeled_line, state)
        case "section_heading" | "metadata_heading":
            handle_section_heading(labeled_line, state)
        case "item_heading":
            handle_item_heading(labeled_line, state)
        case "item_fields":
            handle_item_fields(labeled_line, state)
        case "item_opener":
            handle_item_opener(labeled_line, state)
        case "list_entry":
            handle_list_entry(labeled_line, state)
        case "unknown":
            report(state, labeled_line.line_num, Severity.ERROR, f"unrecognised line {labeled_line.text!r}; ignored")
        case _:
            raise AssertionError(f"no handler for label {labeled_line.label!r}")


def find_connections(item: Item, state:ParseState) -> None:
    """Add a connection for each [[id]] link in the item's blocks and link fields.

    Each link makes a connection from the linked item (the prerequisite) to
    this item, of the type given for the attribute it appears in. Links to
    unknown items, to the item itself, or between item types the connection
    type does not allow are reported and skipped, as are malformed brackets.
    Repeated links make one connection.
    """

    # Blocks live on the item and on each of its clauses
    for holder in [item, *getattr(item, "clauses", [])]:
        for attr, connection_type in ATTRIBUTE_CONNECTIONS.items():
            values = getattr(holder, attr, None)
            if not values:
                continue
            for value in values:
                # Entries carry their own line; link fields use the item's heading line
                if isinstance(value, Entry):
                    text, line_num = value.text, value.line_num
                else:
                    text, line_num = value, item.line_num

                # Link fields without brackets are typos
                if attr in LINK_FIELDS and text.strip() and not WIKILINK.search(text):
                    report(state, line_num, Severity.ERROR,
                           f"{attr!r} in {item.id!r} has no [[ ]] link; nothing connected")


                # Brackets left over after removing real links are typos
                leftover = WIKILINK.sub("", text)
                if "[[" in leftover or "]]" in leftover:
                    report(state, line_num, Severity.ERROR,
                           f"unclosed or stray '[[' or ']]' in {item.id!r}; text there is not read as a link")

                for markdown_link in WIKILINK.findall(text):
                    linked_id = markdown_link.partition("|")[0].strip()
                    if linked_id == item.id:
                        report(state, line_num, Severity.WARNING,
                               f"{item.id!r} links to itself; connection not made")
                        continue

                    if linked_id not in state.items:
                        report(state, line_num, Severity.WARNING,
                               f"link to unknown item {linked_id!r} in {item.id!r}; connection not made")
                        continue

                    source_item = state.items[linked_id]
                    # Placeholders are exempt: their heading has already been reported
                    if not isinstance(source_item, Unknown) and not isinstance(item, Unknown):
                        allowed_sources, allowed_targets = ALLOWED_CONNECTIONS[connection_type]
                        if not isinstance(source_item, allowed_sources) or not isinstance(item, allowed_targets):
                            report(state, line_num, Severity.ERROR,
                                   f"{connection_type.value!r} connection from {source_item.letter} item {linked_id!r} "
                                   f"to {item.letter} item {item.id!r} is not allowed; connection not made")
                            continue

                    source, target = linked_id, item.id
                    # Symmetric connections are only counted once
                    if connection_type in SYMMETRIC:
                        source, target = sorted((source, target))

                    new_connection = Connection(
                        source=source,       # the prerequisite
                        target=target,         # the item that uses it
                        letter=connection_type,
                        line_num=line_num,
                    )

                    # Repeated connections are added only once
                    if new_connection not in state.connections:
                        state.connections.append(new_connection)

    # Mention links are dropped where another non-symmetric type links the same item,
    # since that link implies the mention
    connections_here = [c for c in state.connections if c.target == item.id]
    linked_by_other_type = {
        c.source for c in connections_here
        if c.letter is not ConnectionType.MENTION and c.letter not in SYMMETRIC
    }
    for c in connections_here:
        if c.letter is ConnectionType.MENTION and c.source in linked_by_other_type:
            state.connections.remove(c)    # mention link dropped
        elif c.letter is ConnectionType.MENTION and not isinstance(state.items[c.source], (Definition, Unknown)):
            # A result linked only by a mention is probably used, justified or required
            report(state, c.line_num, Severity.WARNING,
                    f"{state.items[c.source].letter} item {c.source!r} is only mentioned in {item.id!r}; "
                    f"should the link be a proof, justification or well-definedness link?")


def parse_file(path: str) -> tuple[Course, list[Diagnostic]]:
    """Parse a notes file into a Course, with every diagnostic in line order.

    The course is always built, from whatever could be recovered; errors
    mark the parts of it that do not match the file. The course code is
    the file name up to its first '_' or '-'.
    """

    course_title = Path(path).stem                                  # "a8-probability"
    course_code = course_title.partition("_")[0].partition("-")[0].upper()    # "A8"
    
    with open(path, encoding="utf-8") as document:
        lines = document.read().splitlines()

    state = ParseState()
    for labeled_line in label_lines(lines):
        handle_line(labeled_line, state)

    # TODO: additional error checks -- warn missing num, warn clause without conclusions,
    # warn missing proof, warn alias mention without link (move them into find connections???)

    for item in state.items.values():
        find_connections(item, state)

    course = Course(
        code=course_code, 
        title=course_title, 
        items=state.items, 
        connections=state.connections)
    diagnostics = sorted(state.diagnostics, key=lambda diag: diag.line_num)

    return course, diagnostics


# Command-line entry point: report a notes file's diagnostics and summary.
# Exits with status 1 if there are errors, so checks and hooks can fail on them.
# Usage: python3 -m src.revision_graph.parser path/to/notes.md [--dump]
if __name__ == "__main__":
    argparser = argparse.ArgumentParser(description="Parse a revision-graph notes file.")
    argparser.add_argument("path", help="the notes file to parse")
    argparser.add_argument("--dump", action="store_true", help="print every item and connection")
    args = argparser.parse_args()

    course, diagnostics = parse_file(args.path)

    print(f"Course Code: {course.code}")
    print(f"Course Title: {course.title}")
    print(f"{len(course.items)} items, {len(course.connections)} connections")
    
    if args.dump:
        for item in course.items.values():
            pprint(item)
        for connection in course.connections:
            pprint(connection)
     
    for diagnostic in diagnostics:
        print(f"{args.path}:{diagnostic.line_num}: {diagnostic.severity.value}: {diagnostic.message}")

    counts = Counter(d.severity for d in diagnostics)    
    print(f"{counts[Severity.ERROR]} errors, {counts[Severity.WARNING]} warnings")   

    sys.exit(1 if counts[Severity.ERROR] != 0 else 0)