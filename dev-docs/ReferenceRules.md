# Reference rules for Astichi composition, first version

19 December 2026 · **DRAFT, revision 4, for the [evaluator plan](ReferenceEvaluatorPlan.md).**
Revision 4 changes F1 by an operator decision of 19 December: an
import takes its name only from the piece directly around it. That
wording has not been read blind.

Two [blind readings](ReferenceWitnesses.md#blind-readings) are recorded.
The second, of revision 1, agreed on every case. Revision 2 pinned
down sentences that reader had to interpret. Revision 3 follows the
first run against Astichi: S6 is established, Q5 is stated per key,
and F1 step 4 is flagged for the operator. The rules are implemented
in Astichi `tests/reference/evaluate.py`. What Astichi does
differently is in the [findings](ReferenceFindings.md).

These rules say what a composition means, precisely enough to compute
by hand or by program. They restate laws L1 to L6 of the
[composition laws](CompositionLaws.md) for the first version's scope and
add the decisions taken on 18 December 2026. The
[witness table](ReferenceWitnesses.md) applies them to every recorded
case.

Each rule carries its source.

| Mark | Meaning |
|---|---|
| **Doc** | Stated in Astichi's `docs/reference` pages |
| **L1** to **L6** | A law in the reviewed design |
| **Decided** | An operator decision of 18 December 2026 |
| **Confirm** | My reading. Phase 2 must check it against Astichi, and a disagreement goes to the operator before either side changes |

## 1. The model

**M1. Symbols.** A symbol is a name an author can see at a boundary:
the key of an import or pass, the target of a request, a parameter, a
local, or a name outside the tree. Symbols are the only names in the
model. Rendering chooses the actual spellings later (X2).

**M2. Bindings.** A binding is one storage cell. It is an identity, not
a name. There are three kinds: an outside binding (one per symbol,
beyond the root), a parameter of a function, and a local. A local
belongs to one use of a piece (X1) or, in the single case of X4, to a
function. Every binding starts with a value no other binding has. A plain write stores a fresh
value. A write of a read, such as `t = pass k`, stores the value read.
The value a read returns therefore names the binding and the write it
saw.

**M3. Pieces.** A piece is an ordered list of items at piece level. It
may define a function, and that function may define one function
inside it. Items are:

- `import k` and `import k outer`. A declaration. It makes `k` an alias
  in this piece. Reads and writes of `k` in the piece go through it.
- `pass k` and `pass k outer`. One read through the boundary. It
  creates no alias in the piece.
- a parameter of a function the piece defines.
- a local write of a symbol. It creates or updates a local owned by
  this use of the piece.
- a read of a symbol the piece declares, a return of a read, and a
  conditional around other items.
- a hole, plain or with a default suite of items.

A piece declares a symbol by importing it, taking it as a parameter or
writing it as a local. An ordinary read of a declared symbol reads that
declaration: the parameter, the local, or what the import resolves to.

**M4. Requests.** A request maps keys to symbols, all at once. It is
made on a piece before registration (`bind_identifier`) or on one
insertion (`arg_names` on the edge).

**M5. Actions.** An assembly is an ordered list of actions: register a
piece under an instance name, add an edge from an instance to a hole
with an order, save (build what exists and treat the result as a new
piece), and the final build. One bound piece may be registered under
several names.

**M6. Outcome.** A program is run by calling the one function of the
built result that is not nested in another, with distinct argument
values. A nested function runs only if an item calls it. The outcome is the returned value, or one of:
refused at bind, refused at build, unbound local.

## 2. Expansion and selection

**S1. One use per target.** (L1) Every edge contributes once to each
instance of its target hole. One piece reached through two edges, or
through a hole that appears twice, is two physical uses. Each use has
its own locals.

**S2. Order.** (L1, Doc) Within one hole, contributions run by
`(order, registration ordinal of the edge)`, ascending. Contributions
already present from an earlier save come before new ones on a tie.

**S3. Targets are fixed per build.** (L1, Doc) A build can target any
hole of an instance registered in it, including an instance that the
same build inserts somewhere. It cannot reach into a use it has just
created by that use's address inside its new owner. A later build can.

**S4. Defaults.** (L2, Doc) A default suite is selected when no
contribution targets that hole instance by the final build and every
default around it is selected. An empty contribution still replaces.

**S5. A replaced default is inactive.** (L2, Doc) Nothing in it
declares, requests, supplies, reads or can be targeted.

**S6. Unfilled plain holes.** (Doc) A plain hole with no contribution
at the final build is refused at build. A save may leave holes open.

**S7. A save decides nothing.** (L1, L2, Doc) Selection and forwarding
are those of the final build. A default that an earlier build left
selected can still be replaced, and every route through it changes
with it.

## 3. Requests

**Q1. One batch.** (L3, Doc) Every site looks up its original key once.
`x → y, y → x` exchanges the two.

**Q2. Sites.** (L3) A site of key `k` on a piece is an import
declaration of `k` or a pass operand of `k`. The reads and writes that
go through an import follow its declaration. They are not sites. A
parameter is never a site, so no request renames it. Sites inside
inserted children are reached by forwarding, not by this request.

**Q3. Reach of a declaration.** (Doc, Decided) An import counts for the
whole piece wherever it stands, including under a conditional and
inside a function. One exception: a declaration anywhere inside a
default suite belongs to that suite alone. This limits the alias: reads
and writes outside the suite do not go through it. The request still
forwards under F1 for as long as the suite is selected.

**Q4. Refusals.** A request is refused at bind when:

- the piece has no import or pass of its key (Doc);
- every site of its key is one the piece cannot bind. The known case is
  `import k outer` inside a function (Decided). This limits the piece's
  own request only. An owner still reaches such a site by forwarding;
- it gives a different target for a key that piece already bound (Doc);
- its key is also the current symbol of a completed site in the same
  piece use as an open site of that key, not counting inserted
  children. After `x → y` on a piece holding
  `pass x` and `pass y`, a request for `y` is refused. The model could
  tell the two apart by their original keys. Astichi cannot once the
  source is rewritten, and its documents refuse (Doc, Decided. This
  also covers recompiled source).

Repeating an identical request changes nothing (Doc).

**Q5. Liveness.** (L2, L4, Doc) A request acts in forwarding only while
at least one site of that key on that owner is live under S5. Another
live site of the same key on the same owner keeps it in force. Each
key of a request is judged by its own sites. A key with no live site
is not an error. It stops acting.

## 4. Forwarding

Every use that crosses a boundary has a current symbol and a place to
start looking.

**F0. Start.** (Decided) A use in piece use `U` starts at `U`'s owner,
at the point where `U` is inserted. Its current symbol is the key for
an open or outer site, and the target for a site completed by a request
on `U` or on `U`'s insertion edge. Nothing inside `U` is consulted. A
local of `U` with the target's spelling is a different binding. A root
piece has no owner, so the walk for its own sites starts past the root
(Confirm).

**F1. One step.** (L4, Decided) At owner `O`, with current symbol `c`,
take the first that applies.

1. `O` has a live request with key `c`. Apply it. Record the pair of
   `O` and that request. The current symbol becomes the target.
   Continue at `O`'s owner, at `O`'s insertion point. A declaration of
   `O` with the target's spelling is not consulted. Two uses of one
   bound piece are two owners, and each applies the request once.
2. `O` has an import whose key is `c`, with no request for it. Continue
   at `O`'s owner with `c`. `O` is not recorded.
3. A parameter or local `c` of `O` is visible at the insertion point.
   Stop there, if the use may take it (see below). Visible means:
   declared at piece level of `O`, or in the function of `O` that
   contains the hole. If that local is written only after the hole,
   the read is an unbound local (X4).
4. Otherwise continue at `O`'s owner with `c`.

Step 1 comes before step 3. An explicit request wins over a parameter
or local of the same symbol (L4).

**Who may take a name in step 3.** (Decided, 19 December) An import
means the name comes from elsewhere, and the piece directly around it
is where it is asked for. So an import takes a parameter or local in
step 3 only while every piece it has passed through asked for that
name itself, by importing it. Once it passes a piece that did not, no
parameter or local further out answers it. A request in step 1 still
applies, and the name it yields is asked for afresh from there. A pass
reads the name where it stands and takes step 3 at any owner. The
operator confirmed on 19 December that a pass keeps this behaviour.

**F1a. An import nobody answered.** (Decided, 19 December) If an
import ends at the outside binding after skipping a parameter or local
of that spelling, the assembly is the author's mistake. The model
calls the outcome invalid and expects nothing of it. Astichi today
gives the name an invented spelling, which fails when read. To use the
function's own name, each piece on the way has to import it.

**F2. End.** (L4, Doc) Past the root the use stops at the outside
binding of its current symbol. A plain `import k` or `pass k` that no
request ever touched is an unresolved demand and is refused at build
(Doc). Touched means: bound by a request on its own piece or on its
insertion edge, or reached by a request that some owner applied on its
route. The outer forms need no request.

**F3. A dead request is skipped.** (L2, L4) When Q5 fails at an owner,
step 1 does not apply there. The owner is recorded as having declined.
Steps 2 to 4 are then tried at that same owner, with the same symbol.

**F4. Once each, in order.** (L4) The route of a use is the ordered
list of owners that applied or declined a request, innermost first.
An owner is one use of a piece, not an instance name. It is recorded
only when it has a request whose key is the current symbol. The
request that completed the use's own site is not part of its route.
The walk only moves outward, so an owner appears at most once. A saved
root and a redundant wrapper are the same owner as what they wrap.

**F5. Edge requests.** (L4, Confirm) A request on the edge that inserts
`U` acts as a request of `U` for the uses inside `U`. It is live while
a site of its key on `U` is live. This lets an owner redirect a read
that a child had already bound.

## 5. Bindings and execution

**X1. Locals are private.** (L5, Doc, Decided) A local belongs to the
piece use that writes it. Ordinary code in that same use can read it.
A use in a descendant reaches it only through F1 step 3. No sibling,
ancestor or unrelated piece ever reads or writes it, whatever its
spelling. This holds when the symbol is also a parameter of an
enclosing function or the target of some request. X4 is the one
exception.

**X2. Spellings do not matter.** (L5) The rendering may spell a local
like any symbol in play, including the target of a request or a name
outside the tree. The expected outcome does not change. This is how
capture is provoked. The obligation falls on Astichi: it must rename a
plain local apart from every use that X1 forbids it to reach. A plain
local write never triggers X4.

**X3. Shared writes.** (L5, Doc) A write through an import updates the
binding that import resolves to, except as X4 says.

**X4. Python's function rule.** (Confirm) Statements run in tree order.
A parameter holds its argument. Reading a local before any write in
that call is an unbound local. When a function contains a shared write
whose import resolves outside that function, Python makes the symbol
that import resolves to a local of that function. Every use in that
function that resolves to the same outside binding, including a use in
a piece inserted into it, then reads that local: the written value after
the write, an unbound local before it. The local belongs to the
function, not to the piece that writes it. A write in a piece inserted
into the function's hole counts. This overrides X1 and X3 for that
symbol in that function.

**X5. Free names.** (Doc, Confirm) An ordinary read of a symbol that a
root piece does not declare at that point reads the outside binding. A
declaration inside a default suite does not count outside the suite
(Q3). The same read
in an inserted piece is outside the first version.

## 6. What is compared

**C1. Value.** The outcome under M6 must match on both engines, with
and without observation, and from either cache warm-up order.

**C2. Invariance.** (L1 to L4) The outcome must not change when a save
is added or moved across actions that leave S1 to S4 unchanged, when a
redundant wrapper is added, or when one shared bound piece is replaced
by separately bound equal pieces.

**C3. Route.** (L6) The observer's forwarding record for each reader
must equal the route of F4: same owners, same order, same applied or
declined flag, each once. Owners are matched to insertion paths and
requests to operation numbers by a one-to-one renaming.

**C4. Supplies and selections.** (L6) The reported supply sites are the
sites of Q2 and nothing else. The reported default selections
are those of S4.

## 7. Worked example

Top is `def record(cost): hole top`. Layer has two items at piece
level: a hole with a default suite holding `pass cost`, and after it a
plain `hole inner`. Layer is bound `cost → price`. Layer is used as
A in `top` and again as B in A's `inner`. A reader `return pass cost
outer` sits in B's `inner`. B's default is replaced. The argument for
`cost` is 7 and the outside `price` holds 41.

| Step | Rule | Result |
|---|---|---|
| The reader starts at B with symbol `cost` | F0 | |
| B's request has no live declaration | S5, Q5, F3 | B declines |
| B declares no `cost` | F1 step 4 | continue at A |
| A's request is live | F1 step 1 | A applies, symbol is `price` |
| Top has no request and no `price` | F1 step 4 | continue past the root |
| Outside binding of `price` | F2 | **41** |

The route is B declined, then A applied. Replace both defaults and A
declines too. The walk reaches Top with `cost`, and step 3 stops at the
parameter: **7**. Use two separately bound layers in place of the
shared one and nothing changes (C2).

## 8. Outside the first version

`builder.assign`, exports, unrolling, expression, parameter and clause
holes, managed imports, keep overlays, classes, more than two levels of
function, identifier slots, and any claim about wiring that survives
emit and recompile.

## 9. Open points

- **X4, X5, F5 and the root clause of F0** are marked Confirm. Astichi
  now agrees with X4, X5 and F5 on every case that exercises them. The
  root clause of F0 is still untested.
- **Import and pass differ on purpose.** A pass reaches a function's
  parameter or local through a piece that did not ask for it, and an
  import does not. Decided on 19 December. The nested-reuse witness
  with both defaults replaced relies on it: its reader is a pass and
  returns the parameter through two layers.
- **A root piece's own outer site.** F0 starts it past the root, so a
  parameter of the root's own function cannot satisfy it. The generated
  Python would read that parameter. The first version avoids the case.
- **F1 step 2** treats a child's read as joining its owner's import.
  The laws say an import chain is followed outward. They do not use
  these words.
- **F2** refuses a plain demand that no request touched. The laws allow
  an implicit same-key supplier in some cases. The first version keeps
  implicit supply to the outer forms.
