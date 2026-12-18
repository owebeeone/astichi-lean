# Plan for a reference evaluator of Astichi composition

18 December 2026 · **Phases 0 to 3 are done, and steps 4.1 and 4.2 of
Phase 4. The independent review of step 4.3 has not been run. What
Astichi does differently from the rules is in the
[findings](ReferenceFindings.md). None of it is fixed.**

| Phase | Result |
|---|---|
| 0 | [Rules](ReferenceRules.md) and [witness table](ReferenceWitnesses.md). The second [blind reading](ReferenceWitnesses.md#blind-readings) agreed on all 44 variants |
| 1 | The evaluator reproduces every in-scope witness with no Astichi import |
| 2 | 46 witnesses agree on both engines, 42 observed builds match on routes. Four open cases fail for the stated reasons |
| 3 | 1,269 chains and 52 nested-default cases agree. Of 192 writer cases, 132 agree, 12 differ from one cause and 48 are the author's mistake under the rules. A reducer prints the smallest of each kind |
| 4.1, 4.2 | Ten kinds of forged evidence are noticed. Lean's model matches the evaluator's value on 37 programs |

The code is Astichi `tests/reference/`, about 2,000 lines, and Astichi
Lean `examples/reference.py`. The estimate was 5,300.

Astichi `aadca3dd5a44315f112d5ea505fa79a820c72a13`, Astichi Lean
`1b90f2380fc3993257491cf6ab77661dac459ca2`.

## What this is for

Every binding defect found so far was found by someone constructing a
witness. Each fix was then checked against that witness. Nothing states
what the right answer is in general, so a review can only search for the
next case. This plan builds the missing piece: a small program that
computes the expected result of a composition **from the author's wiring
alone**, and a harness that compares Astichi with it over every small
assembly.

The [composition laws](CompositionLaws.md) already define the rules and
passed design review. Their [decision](CompositionLaws-Decision.md) names
this as the next step: an executable reference, with the known defects
required to fail against it before lowering changes. This plan turns
that into phases.

## Why now

The listed findings from both review ledgers are fixed at the revisions
above. Three related cases are still open, and they share one cause.
Astichi's hygiene decides by spelling. One spelling can stand for a
function's own local, a name an owner supplied, or a name outside the
tree.

| Open case | Today |
|---|---|
| An owner supplies a name to an outer import in a function that already has a local of that spelling | The import is left unredirected, so a read through it sees the old name |
| A function's own local has the spelling of a name bound into a child placed directly in that function | The child's read is captured. The existing fixture passes only because of statement order |
| A child's bound import under an enclosing pass supplier, in the source-only Lean model | Untested. Only the pass form is refused |

A reference that tracks each binding as an identity has no such
ambiguity. It decides these three and exposes others of the same kind.

## Authority and boundary

The operator asked for this plan on 18 December 2026. Earlier direction
requires actual Astichi decisions to agree across Python, native and
Lean, and explicit failure on unsupported evidence. The laws decision
authorised planning within its rules and nothing more.

| | |
|---|---|
| Deliverables | The reference model and evaluator, a renderer, comparators, generated families, a reducer and a report. All are test code. |
| May change | Astichi `tests/` only, plus fixtures, tests and `dev-docs` in Astichi Lean. |
| Reference only | Astichi `src/` and `native_engine/`, YIDL, Lifecycle and GWZ configuration. |
| Not authorised here | Any runtime fix the evaluator exposes. Each needs separate direction under Astichi's review rule. No new dependency, public API, wire format or release. |

## Decisions

The operator accepted all three as written on 18 December 2026.

1. **What a bound name denotes.** When a request maps a key to a
   spelling on a piece, the spelling denotes the binding visible under
   that spelling where the piece is inserted. It never denotes a
   binding inside the piece or in a sibling. A piece's own local of the
   same spelling is private. This matches the existing binding-snapshot
   fixture and decides the first two open cases. The function-local
   capture is a defect, and so is the unredirected outer import.
2. **Where the code lives.** Astichi `tests/reference/`. The evaluator
   specifies Astichi's behaviour and gates Astichi's own suite. On
   18 December that suite missed a regression that an Astichi Lean
   fixture caught. Astichi Lean fixtures import it from the sibling
   checkout, as they import `astichi` now. The laws decision said "in
   the existing parity harness", which is in Astichi Lean. This
   decision replaces that wording.
3. **Scope of the first version.** As listed in the next section.

## Design in brief

The model has no spellings in it. A piece declares ports, declarations,
uses and writes. A request connects a use to a binding. Every binding
carries a distinct value, so the value a read returns identifies the
binding it reached. Capture, a lost owner and a doubled swap all show as
a wrong value or a wrong ordered route, without inspecting any name.

| Part | Role | Imports Astichi |
|---|---|---|
| Fact model | Pieces, holes with and without defaults, declarations, uses, private and shared writes, Python scopes, requests, ordered builder actions, saves, the root and external values | No |
| Evaluator | Applies laws L1 to L6 to the facts. Produces, for each use, the ordered owner applications and the final binding, and for each program the expected value or refusal | No |
| Renderer | Turns facts into Astichi snippets and builder calls. Chooses spellings, including deliberately colliding ones | Yes |
| Comparators | Run the rendered assembly on both engines and compare values, and observer routes up to renaming of identities | Yes |
| Enumerator | Generates every assembly in bounded families | No |
| Reducer | Shrinks a failing case and saves it as a replayable fixture | Yes |

The evaluator must never read Astichi's output to form an expectation.
That is the independence the reviews lacked.

**First version covers:** block holes with and without defaults,
ordinary functions including one nested function, imports and passes in
plain and outer-bound form, parameters and locals, piece binds and
edge-level `arg_names`, private and explicitly shared writes, reuse of
one bound piece, saved builds at every cut, late fills and replacement.

**Left for later:** `builder.assign`, unrolling, expression, parameter
and clause holes, managed imports, keep overlays, classes, and claims
about wiring surviving emit and recompile.

## Phases

Each phase is a milestone. Each step is one goal, sized to stay under
about 500 lines. Sizes are estimates.

### Phase 0. Rules settled

| Step | Goal | Size | Depends on |
|---|---|---:|---|
| 0.1 | A rule sheet that restates L1 to L6 precisely enough to execute for the first version's scope, including the three decisions above | document | decisions |
| 0.2 | A table mapping every recorded witness to the rule that decides it and its expected result: F1 to F11, the older P0s and P2s, and the three open cases | document | 0.1 |

Milestone: a rule sheet that two readers apply to the witnesses and get
the same answers. No code.

### Phase 1. Model and evaluator

| Step | Goal | Size | Depends on |
|---|---|---:|---|
| 1.1 | Fact model as immutable records, with well-formedness checks | 300 | 0.1 |
| 1.2 | Expansion and selection, L1 and L2: one physical use per target instance, ordering, which defaults survive | 350 | 1.1 |
| 1.3 | Requests and forwarding, L3 and L4: simultaneous substitution and the ordered walk through owners | 400 | 1.2 |
| 1.4 | Lexical resolution, L5: private and shared writes, Python scopes, the value each read observes or the refusal | 400 | 1.2 |
| 1.5 | Evaluator tests from the witness table, with expectations written by hand | 400 | 1.3, 1.4 |

Steps 1.3 and 1.4 can run in parallel once 1.2 fixes the expanded
tree's shape.

Milestone: the evaluator alone, with no Astichi import, reproduces the
expected column of every in-scope witness.

### Phase 2. Connection to Astichi

| Step | Goal | Size | Depends on |
|---|---|---:|---|
| 2.1 | Renderer from facts to snippets and builder calls, with saves and overlays | 350 | 1.1 |
| 2.2 | Value comparator: both engines, observed and ordinary builds, both cache warm-up orders | 300 | 2.1 |
| 2.3 | Route comparator: observer owner applications, supply sites and default selections against the evaluator's routes | 350 | 2.1, 1.3 |
| 2.4 | Every recorded witness as a fact-model case in Astichi's suite | 400 | 2.2 |

Step 2.1 can start as soon as 1.1 lands. Steps 2.2 to 2.4 can run in
parallel.

Milestone: every fixed witness passes end to end on both engines, and
the three open cases fail for the reason the rule sheet gives. That
second half is the check that the evaluator can see a defect at all.

### Phase 3. Search

| Step | Goal | Size | Depends on |
|---|---|---:|---|
| 3.1 | Family A: chains of one to four owners, each an identity, an exchange or a second exchange on three names. Fresh and shared owners, every save point, redundant wrappers | 350 | 2.2 |
| 3.2 | Family B: one function with two insertion sites, a writer and a reader. Sibling or nested, either order, private or shared, pass or import, default selected or replaced | 400 | 2.2 |
| 3.3 | Report: generated, legal, checked, refused by reason, failing. Stable case names, bounds and seeds | 250 | 3.1 or 3.2 |
| 3.4 | Reducer that deletes owners, branches, cuts and mappings while the failure persists | 350 | 3.1 or 3.2 |

Steps 3.1 and 3.2 are independent. Steps 3.3 and 3.4 are independent of
each other.

Milestone: either zero unexplained differences over the bounded
families, or a reduced list of counterexamples with the rule each one
breaks. A small subset runs in Astichi's suite. The full families run
on request, with a stated time bound.

### Phase 4. Evidence checks and the gate

| Step | Goal | Size | Depends on |
|---|---|---:|---|
| 4.1 | Corrupt one evidence link at a time and require rejection by the layer that owns the check: deleted, duplicated, reordered, wrong owner, stale path, forged selection | 400 | 2.3 |
| 4.2 | Astichi Lean fixtures take expected values and routes from the evaluator in place of hand-written numbers | 300 | 2.4 |
| 4.3 | Independent dual review, first of the evaluator against the rule sheet, then of Astichi against the evaluator | review | 3.x, 4.1 |

Milestone: a GO or NO-GO on binding correctness for the first version's
scope, stated with its bounds.

## What a pass would and would not mean

A pass means Astichi agrees with the rule sheet on every assembly in the
bounded families, on both engines, at every save point. It is exhaustive
within those bounds and silent outside them. It is not a proof.

Three things stay trusted: the rule sheet itself, the renderer, and
Python's execution of the result. Step 4.3 reviews the first two. A
later proof by induction over owner paths could use the same model, and
is not part of this plan.

## Cost

About 5,300 lines of test code across 15 steps, plus two documents and
one review. Phase 1 is the foundation and is mostly sequential. Phases 2
and 3 each allow up to three steps in parallel. Phase 0 needs the three
decisions and is otherwise small.

The search in Phase 3 has no fixed size until the families are counted.
Step 3.3 reports the counts before any long run, so the bound can be set
with real numbers.

Fixes are not costed here. The first version is expected to expose
defects beyond the three known ones. Each exposed defect is a separate
decision.

## Not in this plan

Housekeeping that the record still needs and that does not depend on
any of the above: the [checkpoint](CurrentProgramCheckpoint.md) and the
handoff note still describe fixed defects as open, the workspace lock
does not record the commits of 18 December, and the native extension is
rebuilt only for Python 3.14 and the stable ABI.
