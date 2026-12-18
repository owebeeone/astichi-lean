# Findings from the reference evaluator

18 December 2026 · Astichi `aadca3dd5a44315f112d5ea505fa79a820c72a13`,
Astichi Lean `1b90f2380fc3993257491cf6ab77661dac459ca2`, both engines.

The [evaluator](ReferenceEvaluatorPlan.md) computes what an assembly
means from the author's wiring under the [rules](ReferenceRules.md).
This note lists every place where Astichi gave a different answer.
**Nothing here has been fixed.** Each item needs its own decision.

Reproduce any of them from the Astichi root:

```sh
PYTHONPATH=src:. python -m tests.reference.survey
uv run --with pytest pytest tests/reference -q
```

The survey prints the smallest failing assembly of each kind. The test
suite marks each open case as an expected failure. It fails if a new
difference appears or a recorded one stops occurring.

## What agreed

| Checked | Count | Result |
|---|---:|---|
| Recorded witnesses | 46 in scope | All agree on outcome, on both engines |
| Observation of those builds | 42 observed | Routes, default selections and supply sites all match. One more build is refused by the observer (finding 8) |
| Family A: chains of one to four renaming owners, shared or fresh, at every save point | 1,269 | All agree. The evaluator also agrees with plain arithmetic on every one |
| Family C: one request on one to three nested layers, any defaults replaced | 52 | All agree |
| Family B: a writer and a reader of one spelling in one function | 192 | 132 agree, 12 differ, 48 are the author's mistake under the rules |
| Lean's model of the observed build against the evaluator's value | 37 | All agree, checked by Lean and Leanchecker |

One cache served every witness in both orders with no change of
result.

## Confirmed defects

Each of these produces a wrong program, a program that cannot run, or
a refusal of a legal assembly.

### 1. A private write captures an outer-bound read

**Observation.** A function has one hole. One piece writes `renamed`
privately. Another reads `astichi_pass(renamed, outer_bind=True)`. The
read returns the private 5 where the outside `renamed` holds 23. With
the reader first it raises an unbound local. With an outer import as
the reader it raises `NameError`.

**Evidence.** 12 of the 192 writer cases. The fix of 18 December for
private writers covered readers that were explicitly bound. It did not
cover the outer-bound forms.

**Rule.** X1: a local is private to the piece use that writes it.

**Impact.** The same silent capture as the older P0s, through the form
of read that needs no request.

### 2. Withdrawn: an import behind a piece that did not ask

**First reading.** `def fn(renamed)` has one hole. A piece with
nothing but a hole goes into it. Inside that, a piece reads through
`astichi_import(x)` bound `x → renamed`. The result raises `NameError`
for a name Astichi invented. I recorded this as a defect, on the
reading that such a wrapper is transparent.

**Operator decision, 19 December 2026.** Astichi is right and the
assembly is wrong. An import means the name comes from elsewhere, and
Astichi made it come from elsewhere. To use the function's parameter,
the wrapper has to ask for it too. With
`astichi_import(renamed, outer_bind=True)` in the wrapper, all four
ways of writing the reader return the parameter.

**Now.** The rules call these assemblies the author's mistake (F1a)
and expect nothing of them. That covers 48 of the 192 writer cases.
Astichi's behaviour on them is recorded, not judged: 24 return a
value, 16 raise `NameError` and 8 raise an unbound local.

**The pass form.** A pass reaches the function's own name through the
same silent wrapper, in Astichi and in the rules. The operator
confirmed on 19 December that this stays: a pass reads the name where
it stands.

### 3. The check for unfilled holes goes by name

**Observation.** A function has holes `a` and `b`. A piece that has its
own hole `b` goes into `a`, and that inner `b` is filled. The
function's own `b` is never filled. Astichi builds the program and
drops the hole. With no inner `b` it refuses, as documented.

**Rule.** S6: an unfilled plain hole is refused at the final build.

**Impact.** A missing contribution goes unreported whenever any other
piece has a filled hole of the same name.

### 4. A use below a sole root saved twice cannot be addressed

**Observation.** Save an assembly, register the result alone and save
again. The inner shell is still indexed as `Mid.Root.A`, but
`Final.Mid.Root.A` is refused as an unknown path, because the second
save removed the `Mid.Root` level it passes through. The root's own
holes stay reachable.

**Impact.** A staged build that wraps a sole root twice loses access
to everything below the root. One save is unaffected.

### 5. An outer import beside a local of the same spelling

Recorded before the evaluator existed. An owner supplies `x` as
`renamed` to an outer import in a function that has its own local
`renamed`. The read through the import returns 11 where the rules
give 23. Decided on 18 December: a bound name never denotes a binding
inside the piece.

### 6. A function's local captures a read bound into it

Recorded before the evaluator existed. The same function, with a
reader placed directly in its hole. The call raises an unbound local.
An existing Astichi Lean fixture expects the right answer and gets it
only through statement order.

## Limitations of the evidence checks

### 7. The Lean consumer accepts two kinds of forged route

The [fixture](../examples/reference.py) corrupts one link at a time.
The consumer refuses four of six. It accepts a route with a declined
step deleted, and a route where a step cites another owner that also
holds a live offer for that key. It validates each step it is given
and has nothing to compare the whole route with. The evaluator's
comparison in Astichi `tests/reference/test_evidence.py` notices all
of these and four more kinds.

### 8. The observer refuses an edge redirect of a bound read

Recorded on 18 December. The build is correct and returns the
redirected value. Observation refuses it. The suite pins the refusal.

## Observed outside the first version

### 9. A private variable captures a managed Python import

Checked by hand on 19 December 2026, on both engines. Managed imports
are outside the evaluator's first version, so no generated case covers
this.

**Observation.** One piece in a function declares
`astichi_pyimport(module=math, names=(sqrt,))` and calls `sqrt(4)`. A
sibling piece has its own `sqrt = 5`. The import is emitted once at
the top of the module, as intended. The sibling's variable keeps the
spelling `sqrt` inside the function, so Python makes `sqrt` a local of
that function. The call then raises an unbound local, or "int is not
callable" when the sibling comes first.

**What works.** The import is collated at the top and is declared once
when two pieces ask for it. A sibling can use the name with no marker,
with `astichi_import(sqrt, outer_bind=True)`, or by declaring the same
import, directly or through a wrapper piece.

**Rule.** The reference page says imported names take part in hygiene
and are renamed on a collision. Here the collision is not separated.
This is the same capture as finding 1, for a name that is meant to be
available everywhere.

## Rules to confirm

The rule sheet marked four rules as my reading. Astichi's behaviour
now bears on each.

| Rule | Evidence | Standing |
|---|---|---|
| S6, unfilled holes are refused | Astichi refuses in five direct probes. Finding 3 is the exception | Established. The sheet is updated |
| X4, Python's function rule | Every shared-writer case outside finding 2 agrees, including the 16 unbound-local outcomes | Agrees with Astichi |
| X5, free names in a root piece | The nested-definition witnesses agree | Agrees with Astichi |
| F5, edge requests | The edge-redirect witness returns the redirected value | Agrees by value |
| F1 step 3, who may take a name | Decided on 19 December. An import takes a name only through pieces that asked. A pass reads the name where it stands | Decided. Astichi agrees on both |

## What this does not show

Agreement is exhaustive inside the three families and says nothing
outside them. The first version leaves out `builder.assign`, exports,
unrolling, expression and parameter holes, classes, keep overlays and
emit and recompile. The rule sheet, the renderer and Python's own
execution are trusted. The independent dual review in step 4.3 of the
plan has not been run.
