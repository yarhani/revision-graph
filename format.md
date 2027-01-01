# Notes format

Version 0.1.0, 2027-01-01

This document describes the Markdown files that the parser reads. Each file holds the notes for one course and becomes one graph: items are nodes, and links between items are edges. It has two parts: the **rules** are what the parser reads (breaking one changes the graph or produces a report), and the **conventions** are not checked -- those are chosen to keep files consistent, to make the structure of the notes clear and to keep the counts in the graph meaningful.

The parser stores more than the exported graph shows. The graph shows each item's type, ID, counts of top-level entries and edges. The full text and nesting of every entry, including proof steps, notes and warnings, are stored for a planned [interactive view](https://github.com/yarhani/revision-graph/issues/31), as are `num`, `aliases` and `check`.

The examples are items from notes on the Oxford A0 Linear Algebra lectures, with some blocks left out. The [lecture notes (2024-25)](https://courses.maths.ox.ac.uk/course/view.php?id=5512) are by Ulrike Tillmann and Alan Lauder, revised by Andrew Dancer. The examples' wording derives from them, so this repository's licence does not apply to them and gives no permission to reuse them.

# Rules

## Example

````markdown
# METADATA
Anything here is ignored by the parser.

# LA.1 Vector spaces and linear maps
## D basis
num: A0/1.4c | aliases: basis
if
- $\mathcal{B}$ is [[li]]
- $\mathcal{B}$ is [[spanning]]
def
- $\mathcal{B}$ is a basis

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

## P fin_dim_iso_fn
num: A0/1.7
if
* $V$ is a vector space over $\mathbb{F}$
* $\dim V = n$, see [[dim]]
then
* $V \cong \mathbb{F}^n$, see [[iso]]
proof
1. Choose a [[basis]] $\mathcal{B} = \{v_1, \dots, v_n\}$ of $V$
2. Define $\varphi : V \to \mathbb{F}^n$ by $\sum a_i v_i \mapsto (a_1, \dots, a_n)$
3. $\varphi$ is well defined, linear map, injective, surjective, hence an isomorphism
````

These five items give six edges:

- `basis` →m `dim`
- `dim` →c `finite_dim`
- `finite_dim` →c `eq_dim_subsp_eq` and `dim` →c `eq_dim_subsp_eq`
- `dim` →c `fin_dim_iso_fn` and `basis` →p `fin_dim_iso_fn`

The links to `li`, `spanning` and `iso` give warnings here, because those items are not in the excerpt. Links in fields are shown under [Links and edges](#links-and-edges).

## File

- The course code is the file name up to the first `_` or `-`, in capitals: `a8-probability.md` gives `A8`.
- There is one file per course. Links cannot cross files.
- A file may have a section headed `# METADATA`, in any capitalisation. Everything up to the next section heading is ignored, so it can hold information such as a disclaimer, conventions and a table of tokens.
- Blank lines are ignored.
- Every other line must be one of the kinds below. Any other line is reported as an error and skipped, so a sentence cannot continue on a second line.

## Headings

- `# <text>` starts a section. Items belong to the section they stand in. The whole text is the section's name; any code in it, such as `LA.1`, is not checked.
- `## <letter> <id>` starts an item. The letter gives its type:

| Letter | Type |
| --- | --- |
| D | definition |
| P | proposition, learnt with its proof |
| F | fact, learnt without its proof |
| X | technique |
| A | application of a technique |
| C | counterexample |

- An ID contains no spaces and must be unique within the file. It should not contain `#`, `|`, `[` or `]`. A repeated ID is reported as an error and renamed `id#<line_num>`; links go to the first item with that ID.
- An item without an ID is a draft. It is reported as a warning, named `draft#<line_num>` and kept in the graph. Links inside it create edges as usual. Other items should not link to it, because its name changes when its line number does.

## Fields

- A field is written `name: value`. Several fields on one line are separated by ` | `. A value cannot contain `:` or `|`.
- Each field may be given once in an item, on any line of the item. Field names may be in any capitalisation.

| Field                                    | Value                                  | Allowed in |
| ---------------------------------------- | -------------------------------------- | ---------- |
| `num`                                    | the item's number in the lecture notes | all types  |
| `aliases`                                | other names, separated by commas       | all types  |
| `check`                                  | a note about something uncertain       | all types  |
| `well defined by` (or `well-defined by`) | links                                  | D          |
| `follows from`                           | links                                  | F          |
| `similar proof`                          | links                                  | P          |
| `justified by`                           | links                                  | X          |
| `application of`                         | links                                  | A          |
| `shows necessity`                        | links                                  | C          |

- Links in a field are separated by commas: `follows from: [[a]], [[b]]`. The brackets are required: an ID without them creates no edge and is reported as an error.

## Blocks

- A keyword alone on a line, in any capitalisation, starts a block. The entries after it belong to that block.

| Keyword       | Contents                                   | Allowed in |
| ------------- | ------------------------------------------ | ---------- |
| `if`          | conditions                                 | D, P, F    |
| `andif`       | conditions of a further clause             | P, F       |
| `def`         | definition                                 | D          |
| `then`        | conclusions                                | P, F       |
| `proof`       | proof steps                                | P, A, C    |
| `proof notes` | remarks on a proof that is not learnt      | F          |
| `method`      | steps of a technique                       | X          |
| `take`        | the whole example, including what it shows | A, C       |
| `note`        | remarks                                    | all types  |
| `warn`        | common mistakes                            | all types  |

- An entry starts with `-`, `*`, `+` or a number such as `1.`, followed by a space. The markers are interchangeable, and numbers are not stored.
- An entry is nested under the previous one by one tab or four spaces per level.
- The counts in the graph include only top-level entries. Nested entries, at any depth, are not counted, but links in them still create edges.
- A display formula or matrix is written between `$$` and `$$`. It may start on the same line as the entry's text or on the next line, and is added to that entry. Text may follow the closing `$$` of a block that spans several lines. Code blocks are added in the same way, but must start on a new line.

````markdown
# LA.3 Quotient spaces
## P quot_block_mat
num: A0/3.9
then
- There is a $m\times n$ block matrix decomposition ${}_{\mathcal{B}'}[T]_{\mathcal{B}} =$ $$
	\left[\begin{array}{c|c} {}_{\mathcal{E}'}[T|_A]_{\mathcal{E}} & * \\ \hline 0 & {}_{\overline{\mathcal{B}'}}[\overline{T}]_{\overline{\mathcal{B}}} \end{array}\right]
	$$ , the top left block is $l\times k$
- $\overline{T}$ is the [[quot_induced_map]]
````

## Clauses

- A P or F consists of one or more clauses. Each has conditions, conclusions and, in a P, a proof.
- A D has no clauses, because each object defined has its own D. Repeated `if` or `def` blocks in a D are joined into one, without a report.
- The first clause starts with `if`, or with `then` if it has no conditions. `if` is used only once.
- `andif` starts each later clause. It means "if, in addition": the conditions of all earlier clauses still hold, and the new ones give a further conclusion. Several conditions for the same conclusion go in one `if`, not in `andif`.
- Within a clause the order is conditions, `then`, `proof`.

````markdown
# LA.1 Vector spaces and linear maps
## F lin_map_iso_mat
num: A0/1.8
if
- V, W are [[finite_dim]]
then
- The assignment $T \mapsto {}_{\mathcal{B}'}[T]_{\mathcal{B}}$ is an [[iso]] of [[vec_sp]] from $\mathrm{Hom}(V, W)$ to the space of $(m \times n)$-matrices over $\mathbb{F}$. It takes composition of maps to multiplication of matrices.
andif
- T is [[endo_lin_map]] with different bases  $\mathcal{B}$, $\mathcal{B}'$ of $V$
then
- ${}_{\mathcal{B}'}[T]_{\mathcal{B}'} = {}_{\mathcal{B}'}[\mathrm{Id}]_{\mathcal{B}} \, {}_{\mathcal{B}}[T]_{\mathcal{B}} \, {}_{\mathcal{B}}[\mathrm{Id}]_{\mathcal{B}'}$, where ${}_{\mathcal{B}}[\mathrm{Id}]_{\mathcal{B}'} \, {}_{\mathcal{B}'}[\mathrm{Id}]_{\mathcal{B}} = I$
proof notes
- Every linear map is determined by its values on a basis and vice versa
- Each jth column of the matrix is $T(e_{j})$ written in basis $\mathcal{B}'$
````

Here the first conclusion needs only that V and W are finite-dimensional. The second needs that and also that T is a map from V to itself, with two bases of V.

## Links and edges

- A link is written like a wikilink: `[[id]]` or, outside fields, `[[id|text]]`. The ID must belong to an item in the same file.
- A link may point to an item later in the file, or to one not yet written. The latter gives a warning and no edge.
- The place where a link stands gives the type of its edge. The edge always runs from the linked item to the item containing the link.
- A link belongs to the whole item, not to one condition or step.

| Edge | Meaning                                      | From → to               | Created by a link in                   |
| ---- | -------------------------------------------- | ----------------------- | -------------------------------------- |
| c    | used in a condition                          | D → D, P, F             | `if`, `andif`                          |
| m    | mentioned                                    | D, P, F, X → any type   | `def`, `then`, `take`, `method`        |
| p    | used in a proof                              | D, P, F, X → P, F, A, C | `proof`, `proof notes`, `follows from` |
| w    | shows that a definition makes sense          | P, F → D                | `well defined by`                      |
| t    | justifies a technique                        | P → X                   | `justified by`                         |
| a    | technique applied                            | X → A                   | `application of`                       |
| n    | result whose condition is shown to be needed | P, F → C                | `shows necessity`                      |
| s    | nearly the same proof                        | P – P                   | `similar proof`                        |

- An `s` edge has no direction.
- Links in `note` and `warn` create no edges.
- Repeated links of one type between two items create one edge. An m edge is dropped if the same item is also linked by another type except s.

````markdown
# LA.2a Rings and polynomials
## P ideals_of_z
num: A0/2.6
if
* $I$ is an [[ideal]] of $\mathbb{Z}$
then
* $I = m\mathbb{Z}$ for some integer $m \geq 0$
proof
1. If $I = \{0\}$, take $m = 0$
2. Otherwise $I$ contains some $a \neq 0$, and hence also $-a$, so $I$ has a positive element; let $m$ be the smallest positive element of $I$
3. $m\mathbb{Z} \subseteq I$, since $m \in I$ and $I$ is closed under multiplication by integers
4. For $I \subseteq m\mathbb{Z}$: let $a \in I$ and divide by $m$, so $a = qm + r$ with $0 \leq r < m$; then $r = a - qm \in I$
5. ==[[by_minimality]] of $m$==, $r = 0$, so $a = qm \in m\mathbb{Z}$

## X by_minimality
num: A0/2.8b | aliases: by minimality
method
- Assume a is minimal thing that is not X
- Obtain a formula for it containing a smaller b (e.g. by factorising, [[div_algo]], etc)
- By minimality of a, b must be X
justified by: [[div_algo]]

# LA.3 Quotient spaces
## D quot_sp
num: A0/3.1a | aliases: quotient space
def
- The quotient space $V/U$ is the set of cosets $\{v + U \mid v \in V\}$, with operations
	- $(v + U) + (w + U) := (v + w) + U$
	- $a(v + U) := av + U$
well defined by: [[quot_sp_is_vec_sp]]

## P quot_sp_is_vec_sp
num: A0/3.1b
then
- The quot_sp is a [[vec_sp]]
proof
1. Check operations are well-defined (take v=v'+U, w=w'+U)
2. These operations satisfy vector space axioms since the operations in V satisfy them
````

Among these items there are two edges:

- `by_minimality` →p `ideals_of_z`, created by a link in a proof step
- `quot_sp_is_vec_sp` →w `quot_sp`, created by the field `well defined by`

![Graph of the four items above, with two edges](images/links-example.svg)

Colours and numbers are explained in the [README](../README.md#reading-the-graph).

In the full notes there is also `div_algo` →t `by_minimality`, created by the field `justified by`. The link to `div_algo` under `method` adds no m edge, because the t edge already joins the two items. `quot_sp_is_vec_sp` does not link `quot_sp`, as that would make a cycle.

The Linear Algebra notes currently contain no A or C items and no `similar proof` field, so those have no example here.

## Reports

Every problem is reported with its line number, and the rest of the file is still read. An error means that something in the file was left out or misplaced. A warning means that something looks wrong or was corrected.

**Errors**

- a malformed item heading, an unknown type letter or a repeated ID
- a malformed field line, a field that is unknown or not allowed in the item's type, or a repeated field
- a keyword not allowed in the item's type, or clauses in the wrong order
- a field, keyword, entry or `$$` block outside an item, or an entry or `$$` block before the first keyword
- unmatched `[[` or `]]`
- an ID without brackets in a field that takes links
- an edge between types that the table does not allow
- an unrecognised line

**Warnings**

- a draft
- an empty field
- `andif` in the first clause
- a malformed indent, or an entry nested more than one level below the previous one
- a link to an unknown item, or from an item to itself
- a P, F or X linked only by an m edge, which may have been meant as another type

## Not implemented

- `similar proof` on A and C, which also have proofs. It is accepted there, but the edge is refused with an error.
- Text on a line of its own after a `$$` block, or after a formula such as `$$x = 1$$` that has its own line.
- Several `check` fields in one item.
- Results stating that several conditions are equivalent (TFAE), with a proof for each implication. This is planned. Until then, such a result has one conclusion, "The following are equivalent:", with the conditions nested under it.
- A way for a C to name which condition it drops.
- Reports for empty entries, missing proofs, a clause without `then`, cycles, items with no links, aliases mentioned without a link, and `num` values that are missing, repeated or do not match their section.

# Conventions

## IDs

- An ID is made of short lower-case tokens joined by `_`. Each token has one meaning and is reused everywhere, so that an ID is short but can be read without looking it up: `annih_poly` (annihilating polynomial), `min_poly_div_annih_poly`, `quot_basis`, `quot_dim_fmla`.
- The tokens used in a file are listed in its METADATA section, with their meanings. A new token is added there before it is used. One concept has one token: `subsp`, never also `subspace`.
- An ID is a prompt for recall. It names what the item is about, but not its conditions, conclusion or logical form: `single_eigval_link_mat` does not say what form the matrix takes. It must still pick out only one result.
- IDs are chosen by hand. A definition takes a short ID, with its full name as an alias. A named result takes its name, then the version: `iso_thm1_ring`, `iso_thm1_lin`.
- Structure words show the kind of item:

| Token              | Meaning                                                  | Example              |
| ------------------ | -------------------------------------------------------- | -------------------- |
| `link`             | relates two things, hypothesis first, without saying how | `deg_link_roots`     |
| `is`               | "is a", or has a property                                | `quot_sp_is_vec_sp`  |
| `exists`, `unique` | existence, uniqueness                                    | `annih_poly_exists`  |
| `props`            | a list of basic properties                               | `annih_props`        |
| `fmla`             | a formula                                                | `quot_dim_fmla`      |
| `thm`              | a theorem, only if the bare name is taken                | `primary_decomp_thm` |
| `thm1`             | the first theorem of a family                            | `iso_thm1_lin`       |

- Versions of one result have a suffix each: `iso_thm1_lin` and `iso_thm1_ring`, `min_poly_mat` and `min_poly_map`.

## Numbers and aliases

- `num` is the course code, `/`, and the number in the lecture notes: `A0/1.4`. Items that share a number take letters: `A0/1.4a`, `A0/1.4b`.
- An item without a number in the lecture notes takes one from its position: `jnf`, which follows 6.4, is `A0/6.4b`. Inferred numbers are not marked.
- Aliases give the names used in ordinary text, since IDs are abbreviated. They are stored but not yet used; a planned check will find names mentioned without a link ([issue 23](https://github.com/yarhani/revision-graph/issues/23)).
- Aliases are for definitions and named results. They are in lower case except for proper names, and include the full name. Versions of one result share the general name as an alias, and each also has its own, such as "first isomorphism theorem for rings".

## Choosing items

- Each separately citable statement is its own item. A negation stays with its definition and is linked as `[[li|dependent]]`.
- A P is a result whose proof is to be learnt; an F is known without proof. "Proof left as an exercise" goes in the `proof notes` of an F.
- An object that later items use has its own D, separate from the theorem about it. Terms defined together have a D each. If the lecture notes use a term without defining it, its D says so in a `note`, as `jnf` does.
- A further clause is used only if it adds both a condition and a conclusion, as in `annih_props`. Otherwise the result is a separate item.
- A D that names a property states it under `if` and gives the name under `def`, as `finite_dim` does. A D that introduces an object may have only `def`, as `dim` does.
- An existence, uniqueness or well-definedness result goes in `well defined by` only if the definition names an object ("the quotient space"), not a property ("is called an annihilating polynomial"). It is stated without linking the definition.
- An X is a distinctive move that recurs in several proofs. Plain induction is not one.
- An A is included only if it shows an important technique. `similar proof` is only for proofs with almost the same steps.
- There are no cycles among edges of one type, or among c, p, t and w edges together.

## Conditions

- A top-level condition is something to check before applying the result. Nothing else goes at top level, so the count is the number of checks.
- A condition is written if an object in this subject may fail it and the result depends on it. This holds even where the lecture notes assume it for a whole section, since an item is revised on its own. For example, in linear algebra: `V is [[finite_dim]]`.
- A condition is left out if the reader cannot go wrong without it: a standing assumption of the whole file, or the type of an object that its letter or the conclusion already shows. METADATA lists the standing assumptions and the meaning of each letter, for example $V$ for a vector space and $T$ for a linear map. A letter used differently is labelled in the item.
- A type is still written if it has to be checked, or if it is narrower than the letter shows. In linear algebra: `U <= V` where $U$ must be shown to be a subspace, and `T is [[endo_lin_map]]` where $T$ must map $V$ to itself.
- A link goes to the exact concept assumed, once per item, and not also to a more general one: `[[endo_lin_map]]` without `[[lin_map]]`.
- Nested entries hold names the item introduces, and choices that are always possible ("write … (always possible)").
- Results used in a proof are linked in the proof or in `follows from`, not in the conditions.

## Proofs

- Top-level steps are the outline, one idea each, and make sense with the nested entries left out. Details are nested, so the count is the number of steps to recall.
- The method is stated in the step where it begins: induction and on what, a minimal choice, or a division into cases. `char_poly_link_upper_tri_map` begins "Induction on dim V".
- Each step gives its reason. A result used is linked at the step that uses it: "By [[div_algo]] there are q and r s.t. …".
- In a proof step, a definition is linked only if the step depends on it. Plain mentions stay unlinked.
- Routine checks take one step, which gives only the choice that is not obvious: "Check operations are well-defined (take v=v'+U, w=w'+U)".
- In an "if and only if" proof, the first step of each direction starts with `=>` or `<=`.
- A top-level step is cited by its position in its proof, as `#4`, not by the number written. The parser does not check these citations, so they are updated by hand when steps are added or moved.
- An F has `proof notes` instead: the main idea, or where the proof can be found. `follows from` is for results that an F depends on.

````markdown
# LA.2a Rings and polynomials
## P min_poly_div_annih_poly
num: A0/2.14
if
- f is [[annih_poly]] for A
then
- $m_A | f$
- $m_A$ is unique
proof
1. evaluate [[div_algo]] fmla at A to get r(A)=0
	1. by [[div_algo]], there are polys q,r with deg r < deg m_A such that f=qm_A+r
	2. eval both sides at A to get r(A)=0
2. [[by_minimality]] of m_A, r=0
3. For uniqueness, apply the above result to another such m
	1. take another minimal degree monic m with m(A)=0
	2. then by the above, m_A|m
4. m, m_A have same degree and are monic, so are equal
	1. m and m_A have the same degree, so m=am_A
	2. since both are monic, a=1
````


The graph shows 1 condition, 2 conclusions and 4 proof steps. The nested steps are not counted.

## Style

- Entries use `-`; proof steps are numbered. Items are in the order of the lecture notes.
- Text is plain where that is readable (`T: V->V`), with LaTeX for subscripts, Greek letters and formulas. `$$` is only for matrices and other layouts of several rows.
- A link replaces the term it names, even if the grammar suffers. `[[id|text]]` is used only where the ID would confuse.
- `==…==` marks the key part of an entry. The parser keeps the marks as text, for highlighting in the planned [interactive view](https://github.com/yarhani/revision-graph/issues/31).
