"""Data model for revision-graph notes.

Item types, clauses, entries and connections, and the tables that describe
the notes format: which openers and fields each item type allows, where their
contents are stored, and which connections links create.
"""
 
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import ClassVar

# --------------------------------------------------------------------------
# Items
# --------------------------------------------------------------------------

@dataclass(kw_only=True)
class Item:
    """Fields shared by every item in the notes."""
    # Set by the parser from the heading and its position
    letter: ClassVar[str]          # type letter used in the Markdown format
    id: str
    line_num: int                      # line in the source file, for diagnostics
    section: str | None = None

    # Set by field lines (see FIELD_NAMES in the parser)
    num: str | None = None                       # e.g. "A0/4.2.1"
    aliases: list[str] = field(default_factory=list)
    check: str | None = None
    
    notes: list[Entry] = field(default_factory=list)
    warnings: list[Entry] = field(default_factory=list)


@dataclass(slots=True, kw_only=True)
class Entry:
    depth: int
    text: str
    line_num: int
    

@dataclass(kw_only=True)
class Definition(Item):
    letter: ClassVar[str] = "D"

    # Set by field lines 
    well_defined_by: list[str] = field(default_factory=list)
    follows_from: list[str] = field(default_factory=list)

    # Set by openers and the list entry handler
    conditions: list[Entry] = field(default_factory=list)
    definition: list[Entry] = field(default_factory=list)

@dataclass(kw_only=True)
class Clause:
    # Set by openers and the list entry handler
    conditions: list[Entry] = field(default_factory=list)   # the `if`, then each `andif`
    conclusions: list[Entry] = field(default_factory=list)                                         # the `then`
    proof_steps: list[Entry] = field(default_factory=list)

 
@dataclass(kw_only=True)
class Fact(Item):
    """A result to know without proof."""
 
    letter: ClassVar[str] = "F"

    # Set by field lines 
    follows_from: list[str] = field(default_factory=list)
    proof_notes: list[Entry] = field(default_factory=list)

    # Set by openers and the list entry handler
    clauses: list[Clause] = field(default_factory=list)                                         # `then`

 
@dataclass(kw_only=True)
class Proposition(Item):
    """A result whose proof must be learnt."""
 
    letter: ClassVar[str] = "P"

    # Set by field lines 
    similar_proof: list[str] = field(default_factory=list)


    # Set by openers and the list entry handler
    clauses: list[Clause] = field(default_factory=list)
 

@dataclass(kw_only=True)
class Technique(Item):
    letter: ClassVar[str] = "X"

    # Set by field lines 
    justified_by: list[str] = field(default_factory=list)

    # Set by openers and the list entry handler
    method: list[Entry] = field(default_factory=list)
 
 
@dataclass(kw_only=True)
class Application(Item):
    letter: ClassVar[str] = "A"

    # Set by field lines 
    application_of: list[str] = field(default_factory=list)
    similar_proof: list[str] = field(default_factory=list)

    # Set by openers and the list entry handler
    example: list[Entry] = field(default_factory=list)
    proof_steps: list[Entry] = field(default_factory=list)


@dataclass(kw_only=True)
class Counterexample(Item):
    letter: ClassVar[str] = "C"

    # Set by field lines 
    similar_proof: list[str] = field(default_factory=list)
    shows_necessity: list[str] = field(default_factory=list)

    # Set by openers and the list entry handler
    example: list[Entry] = field(default_factory=list)
    proof_steps: list[Entry] = field(default_factory=list)    


@dataclass(kw_only=True)
class Unknown(Item):
    letter: ClassVar[str] = "?"

    # Set by field lines 
    well_defined_by: list[str] = field(default_factory=list)
    proof_notes: list[Entry] = field(default_factory=list)
    follows_from: list[str] = field(default_factory=list)
    similar_proof: list[str] = field(default_factory=list)
    justified_by: list[str] = field(default_factory=list)
    application_of: list[str] = field(default_factory=list)
    shows_necessity: list[str] = field(default_factory=list)


    # Set by openers and the list entry handler
    clauses: list[Clause] = field(default_factory=list)
    conditions: list[Entry] = field(default_factory=list)
    definition: list[Entry] = field(default_factory=list)
    example: list[Entry] = field(default_factory=list)
    proof_steps: list[Entry] = field(default_factory=list)
    method: list[Entry] = field(default_factory=list)

 
ITEM_CLASSES: dict[str, type[Item]] = {
    cls.letter: cls
    for cls in (Definition, Fact, Proposition, Counterexample, Technique, Application, Unknown)
}

HAS_CLAUSES = (Fact, Proposition, Unknown)


# --------------------------------------------------------------------------
# Fields
# --------------------------------------------------------------------------
FIELD_WORDS = {"num": "num", "aliases": "aliases", "check": "check", "well-defined by": "well_defined_by", 
    "well defined by": "well_defined_by", "follows from": "follows_from", "similar proof": "similar_proof",
    "justified by": "justified_by", "application of": "application_of", "shows necessity": "shows_necessity"}


UNIVERSAL_FIELDS = frozenset({"num", "aliases", "check"})

ALLOWED_FIELDS: dict[str, frozenset[str]] = {
    "D": UNIVERSAL_FIELDS | frozenset({"well_defined_by"}),
    "F": UNIVERSAL_FIELDS | frozenset({"follows_from"}),
    "P": UNIVERSAL_FIELDS | frozenset({"similar_proof"}),
    "X": UNIVERSAL_FIELDS | frozenset({"justified_by"}),
    "A": UNIVERSAL_FIELDS | frozenset({"application_of", "similar_proof"}),
    "C": UNIVERSAL_FIELDS | frozenset({"shows_necessity", "similar_proof"}),
    "?": UNIVERSAL_FIELDS | frozenset({"well_defined_by", "follows_from",
        "similar_proof", "justified_by", "application_of", "shows_necessity"}),
}

# --------------------------------------------------------------------------
# Openers
# --------------------------------------------------------------------------
class Opener(Enum):
    DEF = "def"
    IF = "if"
    ANDIF = "andif"
    THEN = "then"
    PROOF = "proof"
    PROOFNOTES = "proof notes"
    METHOD = "method"
    TAKE = "take"
    NOTE = "note"
    WARN = "warn"

OPENER_WORDS = frozenset(opener.value for opener in Opener)
OPENER_ATTRIBUTES: dict[Opener, str] = {
    Opener.IF: "conditions",
    Opener.ANDIF: "conditions",
    Opener.THEN: "conclusions",
    Opener.PROOF: "proof_steps",
    Opener.PROOFNOTES: "proof_notes",
    Opener.DEF: "definition",
    Opener.METHOD: "method",
    Opener.TAKE: "example",
    Opener.NOTE: "notes",
    Opener.WARN: "warnings",
}


UNIVERSAL_OPENERS = frozenset({Opener.NOTE, Opener.WARN})
ALLOWED_OPENERS: dict[str, frozenset[Opener]] = {
    "D": UNIVERSAL_OPENERS | frozenset({Opener.IF, Opener.DEF}),
    "F": UNIVERSAL_OPENERS | frozenset({Opener.IF, Opener.ANDIF, Opener.THEN, Opener.PROOFNOTES}),
    "P": UNIVERSAL_OPENERS | frozenset({Opener.IF, Opener.ANDIF, Opener.THEN, Opener.PROOF}),
    "X": UNIVERSAL_OPENERS | frozenset({Opener.METHOD}),
    "A": UNIVERSAL_OPENERS | frozenset({Opener.TAKE, Opener.PROOF}),
    "C": UNIVERSAL_OPENERS | frozenset({Opener.TAKE, Opener.PROOF}),
    "?": frozenset(Opener)
}
STEP_OPENERS = frozenset({Opener.PROOF, Opener.METHOD})

    
# --------------------------------------------------------------------------
# Links
# --------------------------------------------------------------------------
 
class ConnectionType(Enum):
    CONDITION = "c"
    MENTION = "m"
    PROOF = "p"
    WELL_DEFINEDNESS = "w"
    TECHNIQUE_JUSTIFICATION = "t"
    CANONICAL_APPLICATION = "a"
    NECESSITY_OF_CONDITION = "n"
    SIMILARITY_OF_PROOF = "s"

ATTRIBUTE_CONNECTIONS: dict[str, ConnectionType] = {
    # Blocks (entries searched for [[id]] links)
    "conditions":       ConnectionType.CONDITION,               # c
    "conclusions":      ConnectionType.MENTION,              # m
    "definition":       ConnectionType.MENTION,              # m
    "example":             ConnectionType.MENTION,              # m
    "method":           ConnectionType.MENTION,              # m
    "proof_steps":      ConnectionType.PROOF,                   # p

    # Field that is searched for [[id]] links
    "proof_notes":      ConnectionType.PROOF,                   # p

    # Link fields (list of target IDs)
    "follows_from":     ConnectionType.PROOF,                   # p
    "well_defined_by":  ConnectionType.WELL_DEFINEDNESS,        # w
    "justified_by":     ConnectionType.TECHNIQUE_JUSTIFICATION, # t 
    "application_of":   ConnectionType.CANONICAL_APPLICATION,   # a
    "shows_necessity":  ConnectionType.NECESSITY_OF_CONDITION,  # n
    "similar_proof":    ConnectionType.SIMILARITY_OF_PROOF,     # s
} 

LINK_FIELDS = frozenset(FIELD_WORDS.values()) & frozenset(ATTRIBUTE_CONNECTIONS)
 
# Permitted (source types, target types) for each connection type; mirrors the spec table.
ALLOWED_CONNECTIONS: dict[ConnectionType, tuple[tuple[type[Item], ...], tuple[type[Item], ...]]] = {
    ConnectionType.CONDITION:           ((Definition,), (Definition, Proposition, Fact)),
    ConnectionType.MENTION:          ((Definition, Proposition, Fact, Technique), (Definition, Proposition, Fact, Technique, Application, Counterexample)),
    ConnectionType.PROOF:               ((Definition, Proposition, Fact, Technique),
                                   (Proposition, Fact, Counterexample, Application)),
    ConnectionType.WELL_DEFINEDNESS:    ((Proposition, Fact,), (Definition,)),
    ConnectionType.TECHNIQUE_JUSTIFICATION:           ((Proposition,), (Technique,)),
    ConnectionType.CANONICAL_APPLICATION:   ((Technique,), (Application,)),
    ConnectionType.NECESSITY_OF_CONDITION: ((Proposition, Fact), (Counterexample,)),
    ConnectionType.SIMILARITY_OF_PROOF:       ((Proposition,), (Proposition,)),
}
 
SYMMETRIC: frozenset[ConnectionType] = frozenset({ConnectionType.SIMILARITY_OF_PROOF})
 
 
@dataclass(frozen=True)
class Connection:
    source: str                    # id of the prerequisite (arrow tail), as in the spec's "From"
    target: str                    # id of the item that uses it (arrow head), the spec's "To"
    letter: ConnectionType
    line_num: int = field(compare=False)    # where the connection was created, for diagnostics
 
 
# --------------------------------------------------------------------------
# Course
# --------------------------------------------------------------------------
 
@dataclass
class Course:
    """All items and connections from one lecture-notes file. Holds data only."""
 
    code: str                      # e.g. "A8"
    title: str | None = None       # e.g. "a8-probability"
    items: dict[str, Item] = field(default_factory=dict)
    connections: list[Connection] = field(default_factory=list)
 
    def dependants(self, item_id: str) -> list[str]:
        """Items that item_id points to, i.e. that use it (symmetric Connections excluded)."""
        return [
            connection.target
            for connection in self.connections
            if connection.source == item_id and connection.letter not in SYMMETRIC
        ]