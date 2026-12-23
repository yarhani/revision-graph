# Notes format specification
2026-12-10
Version 0.1 (draft)

This document specifies the Markdown format of the lecture-notes files read by the proof-graph tool. It covers maths notes. Sections marked **Planned (v2)** describe syntax the parser does not yet read; they may change. Unsettled points are listed under Open questions. All examples are invented.

## Objectives

- A notes file is readable on its own, without the tool.
- One file feeds three views: a list of IDs, a bullet list and a dependency graph.
- The format is Markdown with fixed conventions.

## File

- There is one file per paper, e.g. `a8.md`. Each file is one graph, and IDs are unique within it.
- The file opens with the METADATA block. Section headings and nodes follow, in the order of the notes.
- One blank line separates consecutive nodes.

````markdown
# METADATA
```tokens
…
```

# PR.1.0 Probability spaces
## D sample_sp
…

## D event
…
````

## Metadata block

- The block is the heading `# METADATA` followed by fenced code blocks. The info string after the opening fence names each block, e.g. `disclaimer`, `attribution`, `tokens`.
- In the `tokens` block, a line beginning `#` is a group heading. Every other line has three whitespace-aligned columns: token, meaning, example IDs. A reserved token has `(reserved)` after its meaning and no examples.
- The linter may also read other files declared with `uses:` (syntax: Open questions 11).

````markdown
```tokens
# distributions
dist        distribution                       dist, cond_dist
cdf         distribution function              cdf, joint_cdf
sd          standard deviation (reserved)
```
````

## Section headings

- A section heading is `#` , a section code, a space and the title.
- The section code is the course prefix, chapter and section, separated by dots.
- Each node belongs to the section of the nearest preceding section heading.

```markdown
# PR.1.3 Variance and covariance
```

## Node headings

- A node heading is `##` , the type letter, exactly one space and the ID.
- IDs are written by hand.
- A heading with no ID marks a draft. A trailing space after the letter is optional. A draft is reported with its `num`, kept out of the graph and the checks, and cannot be linked to.

```markdown
## P markov_ineq
```

```markdown
## P
num: A8/1.5.2
```

## Property line

- The line after the node heading is `num: <number>`, optionally followed by `| aliases: <alias>, <alias>`.
- Fields are separated by `|`. A field name is followed by `:` .
- Every node has a `num`. A number the notes do not print is inferred.
- A `num` value is an optional course code and `/`, then the item number. It matches `^(?:([A-Z]\d+(?:\.\d+)?)/)?(\d+(?:\.\d+)*[a-z]?)$`. The course code may be omitted in a single-course graph.
- The item number has three levels. A numbered item becomes chapter.section.item (Theorem 4.1 in §4.2 → 4.2.1). An unnumbered item becomes chapter.section.subsection, with 0 when there is no subsection.
- A letter suffix is added only when several items share a number.
- No number appears on two nodes.
- Aliases are separated by commas and written in lower case except for proper names. They are optional.
- When a result exists in several versions, each version takes the shared bare alias and its own specific alias.

```markdown
## D var
num: A8/1.3.1a | aliases: variance
```

```markdown
## P iso_thm1_ring
num: A0/7.2.1 | aliases: first isomorphism theorem, first isomorphism theorem for rings
```

## Node types

|        |                                                            |
| ------ | ---------------------------------------------------------- |
| Letter | Meaning                                                    |
| D      | definition                                                 |
| P      | proposition, proved in the notes and learnt with its proof |
| F      | fact: a statement learnt without proof                     |
| X      | technique (Planned (v2))                                   |
| A      | application of a technique (Planned (v2))                  |
| C      | counterexample (Planned (v2))                              |
|        |                                                            |

- A TFAE result is written as P or F. The parser recognises it from its `equivalent` section (Planned (v2)).

## Section keywords

- A keyword is lower case and stands alone on its line. The keywords are `def`, `if`, `then`, `andif`, `proof`, `note` and `corollary of`. Planned (v2): `equivalent`, `counterexample to`.
- `corollary of` and `counterexample to` are followed by a link on the same line.
- `note` holds remarks and footnotes. Its items are not conditions, conclusions or definition text, and its links create no edges.
- An unknown keyword is an error.

```markdown
## D covar
num: A8/1.3.1b | aliases: covariance
def
- The covariance of $X$ and $Y$ is $\mathbb{E}[(X - \mathbb{E}X)(Y - \mathbb{E}Y)]$.
note
- Covariance zero does not imply [[indep]].
```

## Items

- `-` starts an item: a condition, a conclusion or a sentence of a definition. `1.` starts a proof step. Proof steps are ordered.
- A further sentence that defines another term or makes a separate claim is a separate item.
- Numbered or lettered parts of a statement are nested items: one tab, then `-` , with the part label dropped.
- Indentation uses tabs only.
- An empty `-` item is an error (but see Open questions 9).

In this example the nested lines begin with a tab:

```markdown
## P var_props
num: A8/1.3.2
if
- $X$ has finite [[var]].
then
- For constants $a, b$:
	- $\mathrm{var}(aX + b) = a^2 \mathrm{var}(X)$;
	- $\mathrm{var}(X) = 0$ if and only if $X$ is almost surely constant.
proof
1. Expand the definition.
```

## Maths

- All maths is inline `$...$`, including formulas the notes display on their own line.
- A display block is used only for a matrix or another layout of several rows. `$$` stands on its own line, indented one tab inside the item. Text continuing the sentence after the block is also indented one tab.
- Epsilon is always `\varepsilon` and phi always `\varphi`. If the notes use both forms of one letter as different symbols, the notes' forms are kept and a Check line is added.
- An equation label such as (1.1) is plain text directly after its formula, outside the `$...$`.

```markdown
- The generating function is $G(s) = \mathbb{E}[s^X]$ (2.1) for $|s| \leq 1$.
```

In this example the lines after the first begin with a tab:

```markdown
- The transition matrix is
	$$
	\begin{pmatrix} 1-p & p \\ q & 1-q \end{pmatrix}
	$$
	for the two-state chain.
```

## Check lines

- `Check: <what is uncertain>` stands directly after the item it concerns.

```markdown
- $F(x) = \mathbb{P}(X \leq x)$ for $x \in \mathbb{R}$.
Check: \leq or <
```

## Links

- A link is `[[id]]`, written in place of the term it names. The grammar is left as it is, and endings stay outside the brackets.
- A link must point at an existing node that is not a draft.
- The section a link stands in fixes the type of edge it creates (see Edge types).

```markdown
- A collection of [[event]]s is independent if …
```

## Definitions

- A definition has a `def` section. It may have an `if` section before it.

```markdown
## D cond_pdf
num: A8/3.2.1
if
- $X$ and $Y$ have joint density $f$.
- $f_Y(y) > 0$.
def
- The conditional density of $X$ given $Y = y$ is $f(x, y) / f_Y(y)$.
```

## Results

- A result is made of stages. The first stage has `if`, `then` and, in a P, `proof`. Each later stage has `andif`, `then` and `proof`.
- Every stage has at least one conclusion. Every stage after the first has at least one condition.
- It is an error to write `if` after `then`, `then` twice without `andif` between, or `proof` before `then`.

```markdown
## P markov_ineq
num: A8/1.5.1 | aliases: markov's inequality
if
- $X$ is an [[rv]] with $X \geq 0$.
- $a > 0$.
then
- $\mathbb{P}(X \geq a) \leq \mathbb{E}X / a$.
proof
1. $a \mathbf{1}_{\{X \geq a\}} \leq X$.
2. Take the [[mean]] of both sides.
```

Edges: `rv` →c `markov_ineq`; `mean` →p `markov_ineq`.

```markdown
## P stat_dist_unique_exists
num: A8/5.3.2
if
- [[mc]] is [[irred]].
then
- There is at most one [[stat_dist]].
proof
1. …
andif
- The chain is [[pos_rec]].
then
- A stationary distribution exists.
proof
1. …
```

Edges: `mc`, `irred`, `pos_rec` →c `stat_dist_unique_exists`; `stat_dist` →m `stat_dist_unique_exists`.

## Facts and corollaries

- An F has `if` and `then` sections and no `proof`.
- An F may have one line `corollary of [[id]]` for each result it follows from. The target is a P or an F.
- `corollary of` outside an F is an error.

```markdown
## F cheb_ineq
num: A8/1.5.3 | aliases: chebyshev's inequality
corollary of [[markov_ineq]]
if
- $X$ has finite [[var]].
- $a > 0$.
then
- $\mathbb{P}(|X - \mathbb{E}X| \geq a) \leq \mathrm{var}(X) / a^2$.
```

Edges: `markov_ineq` →p `cheb_ineq`; `var` →c `cheb_ineq`.

## TFAE results

**Planned (v2).**

- A TFAE result has conditions, an `equivalent` section of claims, and implications with proof steps, in any pattern.
- The implications must connect every claim to every other.
- The syntax of implications is not settled (Open questions 7).

## Techniques, applications, counterexamples

**Planned (v2).**

- An A node names the technique it is a canonical example of with `[[+id]]`, which points at an X node. This creates an `a` edge from the technique to the application.
- A C node has a line `counterexample to [[id]]` and an `if` mask with one item per condition of the target. `- .` keeps a condition and `-` drops it. The mask's length must equal the target's number of conditions.

```markdown
## C markov_ineq_neg_a
num: A8/1.5.4
counterexample to [[markov_ineq]]
if
- .
- 
proof
1. Take $a = -1$: …
```

The second mask line is `-` followed by a space.

## Edge types

|      |                                |                   |                                                     |
| ---- | ------------------------------ | ----------------- | --------------------------------------------------- |
| Edge | Meaning                        | From → to         | Created by                                          |
| c    | used in condition              | D → D/P/F         | a link in `if` or `andif`                           |
| m    | used in conclusion             | D → D/P/F/X/A/C   | a link in `then`, `def`, `take`, or `method`        |
| p    | used in proof                  | D/P/F/X → P/F/A/C | a link in `proof`, `proof notes`, or `follows from` |
| w    | shows well-definedness         | P → D             | a link in `well-defined by`                         |
| t    | justifies a technique          | P → X             | a link in `justified by`                            |
| a    | canonical application          | X → A             | a link in `application of`                          |
| n    | shows necessity of a condition | P/F → C           | Planned (v2): `shows necessity` and the mask        |
| s    | near-identical proofs          | P ↔ P             | a link in `similar proof`                           |

- Links in `note` create no edges.
- `s` edges are undirected and do not affect the layout.

## IDs

- An ID is lower-case tokens joined by `_`, taken from the token table in the METADATA block.
- Structure tokens include `link` (a relation whose logical form is hidden), `is` ("is a", or has a property), `unique`, `exists`, `props` (a list of basic properties), `eqs` and `fmla`.
- A result with several versions has one ID per version, e.g. `iso_thm1_lin`, `iso_thm1_ring`.

Examples: `mgf_link_dist`, `mc_is_memoryless`, `pgf_deriv_props`.

## Validity checks

The parser reports:

- a malformed heading, `num` line or keyword, a stray line, or space indentation;
- an empty item;
- a stage-order error (see Results);
- `corollary of` outside an F;
- a dangling link, a duplicate ID or a duplicate number;
- each draft;
- a cycle within any edge type, or in the union of p, w, t and c;
- Planned (v2): a mask of the wrong length, and TFAE implications that do not connect every claim.

The linter, which reads one file at a time, reports:

- a name or alias mentioned in prose without a link. Matching ignores case, skips `$...$` and reads underscores as spaces; the longest match wins, and all candidates are listed when several nodes match. An alias already linked elsewhere in the same node counts as linked;
- a number in prose ("Theorem 5.10") that matches a `num`, suffixed numbers included;
- an unconnected node.

## Open questions

1. **Display text in links.** Should `[[id|text]]` be accepted, or only bare `[[id]]`?
2. **Syntax of `w`.** Options: `[[=id]]` in a P conclusion, with the D reduced to a stub filled in automatically; a line `well defined by [[id]]` in the D.
3. **Syntax of `t`.** Not settled.
4. **Syntax of `s`.** Not settled.
5. **Links in `def`.** Which edge type do they create?
6. **Sources of `c` and `m`.** Should P and F also be allowed as the linked node, as for `p`?
7. **Implications in TFAE results.** Not settled.
8. **Sections of an X node.** Not settled.
9. **Empty items in the mask.** The mask's `-` conflicts with the rule that an empty item is an error. Editors that trim trailing spaces would also turn it into `-`.
10. **Several numbers on one node,** for merged items. Allowed or not, and if allowed, how they are separated.
11. **`uses:` in METADATA.** Placement and syntax.
12. **Placement of `[[+id]]` in an A node.** Not settled.