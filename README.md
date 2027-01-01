# Revision graph

This tool takes a [structured Markdown file](docs/format.md) and renders a graph showing how mathematical items (such as definitions and results) are related. The size and colour of the nodes and the numbers in the nodes convey information internal to the items (such as the number of proof steps). 

This view emphasises certain features that are hard to see in standard maths lecture notes: it shows where and how results are used, and gives a sense of how much there is to learn in each item. Decisions about how to lay out the graph are offloaded onto the tool, so the student can focus on revising. 

![Dependency graph of part of my Linear Algebra notes](docs/images/demo-a0-notes.svg)

*77 of 140 items from my Linear Algebra notes (this will be updated when the notes are complete). Click to open the full-size graph. The items and their order follow the [Oxford A0 lecture notes (2024-25)](https://courses.maths.ox.ac.uk/course/view.php?id=5512) by Ulrike Tillmann and Alan Lauder, revised by Andrew Dancer.*

## Install

You need Python 3.11 or later and [Graphviz](https://graphviz.org/download/), which provides the `dot` and `unflatten` commands. No Python packages are needed.

```bash
sudo apt install graphviz     # Ubuntu or Debian
brew install graphviz         # macOS
git clone https://github.com/yarhani/revision-graph.git
cd revision-graph
```

## Use

Save this as `a0-example.md`:

```markdown
# LA.1 Vector spaces and linear maps
## D dim
num: A0/1.4d | aliases: dimension
def
- the dimension of $V$ is the size of one of its [[basis]]

## D finite_dim
num: A0/1.4e | aliases: finite dimensional
if
- [[dim]] of $V$ is finite
def
- $V$ is finite dimensional

## F eq_dim_subsp_eq
num: A0/1.5
if
- V is [[finite_dim]]
- U is subspace of V
- [[dim]] U = dim V
then
- U = V
```

Then, in the `revision-graph` folder, run:

```bash
python3 -m src.revision_graph.export a0-example.md -o out/a0-example.svg
```

Open `out/a0-example.svg` in a browser. Item IDs can be searched with Ctrl+F (Cmd+F on macOS).

Problems in the notes are printed with their line numbers, and the rest of the file is still drawn:

```text
a0-example.md:5: warning: link to unknown item 'basis' in 'dim'; connection not made
```

Without `-o`, the command prints the graph as Graphviz DOT text.

The notes format is described in [docs/format.md](docs/format.md).

Notes are plain Markdown, so any text editor works. One that renders LaTeX, such as Obsidian, is useful for seeing the maths as you write.

## Reading the graph

Each box is an item: a letter, an ID and up to three numbers, such as `P fin_dim_iso_fn 2,1;3`. An arrow runs from an item to one that uses it.

| Letter | Item                                                                 | Box colour |
| ------ | -------------------------------------------------------------------- | ---------- |
| D      | definition                                                           | green      |
| P      | proposition (learnt with its proof)                                  | red        |
| F      | fact (learnt without its proof)                                      | purple     |
| X      | technique                                                            | teal       |
| A      | application of a technique                                           | orange     |
| C      | counterexample (shows the necessity of a condition in a proposition) | pink       |

**Numbers.** Green counts conditions, purple counts statements (entries under `then`, `def`, `method` or `take`), and red counts proof steps. Nested lines are not counted.

A `+` separates the clauses of a result that adds further conditions: a green `1+2` means one condition followed by two more. A purple `2+2` means that the first two statements are made under only the first clause of conditions, and the next two are made under the first and second clauses. Likewise, a red `6+7` means the first six proof steps are used to prove the statements in the first clause, and the next seven proof steps are used to prove those in the second clause.  

A number is left out if that type of item has no such part.

| Arrow colour               | The first item is                                  |
| -------------------------- | -------------------------------------------------- |
| green                      | used in a condition of the second                  |
| purple                     | mentioned in its statement                         |
| red                        | used in its proof                                  |
| dark yellow                | the result showing that the definition makes sense |
| teal                       | the result that justifies the technique            |
| orange                     | the technique being applied                        |
| pink                       | the result whose condition is shown to be needed   |
| grey, dashed, no arrowhead | proved in nearly the same way                      |

**Tags.** A definition with at least two condition or mention links into other sections would fill the graph with long arrows. Those section-crossing arrows are replaced by the definition's name in small text under each item that uses it, in green for a condition and purple for a mention.

**Text size.** Larger text means more to revise in an item. The size is an estimate from the counts and the item's links. Proof steps, and links from conditions or proofs, count most. Most items have the smallest size, so that the few largest stand out.

## Design decisions

Various measures are taken to make the graph more readable (and hence easier to revise from). Nodes and edges are colour coded by type, and the colours are chosen to be clearly distinguishable to me (accessibility will be taken into account if and when this tool has other users). 

The most important factors for readability are the number of arrows drawn, and the number of arrow crossings. The most egregious links are those that run from basic definitions (such as `finite_dim`) to lots of results across chapters. The tool renders these links as tags on the results that use them, rather than arrows; on a draft version of my Linear Algebra notes, this feature cuts the number of arrow crossings by 95% compared to without.

The conventions in [docs/format.md](docs/format.md) help to further reduce the number of arrows drawn.

## Planned

The tool currently provides no way of seeing the actual mathematical content of an item (the conditions, statements, and proofs); one still has to refer back to the raw Markdown notes to check the content. The next major feature will be the creation of an interactive view ([issue 31](https://github.com/yarhani/revision-graph/issues/31)): clicking on a node in the graph will open a popup box containing its attributes.

Other planned views include a basic list of IDs (which was essentially what I used for revision for my first year exams), and a list of conditions used per item (to test statement recall). A feature to shuffle these lists for testing purposes is also planned.

## Use of AI

All design decisions regarding the format and graph were made by me, with some code written by AI to speed up implementation. The code has been continually tested against my own notes as I have been writing them. The specification and the instruction sections of the README were written by AI from the existing code, and the text has been checked against the tool's actual behaviour.

## Licence

Copyright (C) 2026 yarhani. The code is licensed under the [GNU Affero General Public License](LICENSE), version 3 or later. The licence does not cover the picture above or the examples taken from my notes, because they derive from the lecture notes.
