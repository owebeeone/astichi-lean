# Astichi Lean — STATE-AXIS REVIEW

**Review object:** `astichi-lean` initial package, examples and tests at `4eda8b5d00ff8a3f27d643384da1a453c0ab07d5`, with DRAFT `README.md` and `VALIDATION.md`.  
**Baseline:** Clean working tree at that SHA, verified before and after inspection. Sources read directly from the checkout.  
**Date:** 2026-12-18  
**Axis:** State transitions, composition, proof semantics and failure direction. Independent, adversarial, read-only. The other axis runs in parallel and nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — two P0 and three P2 findings block acceptance. One P3 concerns the graph proof's trusted interpretation.

---

## 0. Evidence base

Read `README.md` and `VALIDATION.md` throughout, `examples/graph/{Graph.lean:1–273,Proof.lean:1–407,__init__.py:1–87,Compare.lean:1–12}`, bindings, survey, exercise, guard and factory examples, all package sources and four test modules.

Ran `survey.py --help`, `unittest discover -s tests -q` (22 passed) and `lean -DwarningAsError=true dist/Cycle.lean`. Regenerated the graph module in memory and confirmed byte equality. Lean via `--stdin` accepted the 121-definition survey, guard, factory, graph and renamed graph. All 1,062 Python comparisons agreed. All 13 supplied mutations failed inside the proof. An added unsupported resource stopped generation. Leanchecker replay was outside the permitted commands.

## Problem, requirement provenance, and scope

The operator requested every LifecycleBase composable represented with open holes, compositional filling and a generic cycle-checker proof. The snapshot achieves the 121-definition count. The blocking failures concern generic model composition and advertised expression semantics (`README.md:3–5,106–140,160–204`). Existing Astichi materialization and Lean supplied direct counterexamples. Local generator and semantics fixes suffice. No dependency or infrastructure changes are necessary. Only `astichi-lean` is an authorized implementation target. Astichi, YIDL and Lifecycle remain reference-only.

## 1. Findings

### [P0-1] Imported names disappear across declaration boundaries

`src/astichi_lean/declarations.py:52–75` creates a fresh lowerer without inherited imports. Bind `x="renamed"` in `astichi_import(x)` followed by `def f(): return x`. The fragment claims closure but reads `"x"`. Astichi emits `return renamed`. A Lean closure observing the body returned 11 versus 22 with those respective bindings. Preserve free imported references through declarations while respecting shadowing, or reject unresolved cases. Regress against the materialized tree and both values.

### [P0-2] Open comprehension holes bypass the iteration environment

`src/astichi_lean/lean.py:129–137,185–191,250–254,289` emits an already-instantiated expression inside a locally rebound machine. For `result = [astichi_hole(element) for x in [1,2]]`, supply `astichi_pass(x,outer_bind=True)+1`. Lean proved that plugging the child into the open term yields `[100,100]` with outer `x=99`. Filling through the API and Astichi materialization both yield `[2,3]`. Pass the iteration machine to contextual contributions. Regress open, filled and materialized equivalence.

### [P2-1] Short-circuit conditions repeat observable truth tests

`Semantics.lean:87–91` applies `truth` again to the short-circuit operand. With truth returning true only on its first call, `if x or False: return 7` followed by `return 8` returns 7 in Python after one call. Lean proved 8 after two. Lower conditional Boolean expressions with direct control flow. Test both results and invocation counts.

### [P2-2] Singleton unpacking loses its target shape

`lower.py:264–287`, `Semantics.lean:260–268` give `{i:i for i, in [(1,)]}` the identical term as the scalar-target variant. Python produces integer versus tuple keys. Preserve unpacking shape or reject unsupported targets. Regress both outputs.

### [P2-3] Repeated comprehension targets select the first assignment

`Semantics.lean:265–268` uses first-match lookup. For `{x:x for x,x in [(1,2)]}`, Lean observed key 1 and Python key 2. Apply last-write precedence or reject duplicate targets. Regress this witness.

### [P3-1] Graph interpretation aliases separate cursors

`examples/graph/Proof.lean:37–50,63` shares `row` between root and provider. Replacing the recursive argument with `field.field_id` still passes Lean, while Python reports `cycle 0` instead of `[1,0]` on comparison case 10. Separate these roles or reject unavailable reads. Add this mutation to the proof controls. The independent comparison catches it today.

## 2. Invariant analysis

The checked graph theorem is substantive. `refinement` and `driverRefinement` connect generated projections to DFS. `visitCorrect` uses active-stack distinctness, ancestor paths and closure to exclude fuel exhaustion. `Verdict` excludes unsupported outcomes and establishes a cycle witness or exact dependency-first ordering with no duplicates. Printed dependencies were standard axioms only.

`firstReport` checks the isolated clean-counter transition. Diagnostic writes, later unwinding, graph resolution and correspondence to Python remain trusted as documented. Removing the initial cycle-flag check passed Lean but produced duplicate Python diagnostics, illustrating that boundary.

## 3. Risks and next action

The optional survey saves its standalone proof before completing optional exercises. File presence alone cannot establish exercise success. Remediate the five blocking generator findings together and rerun the demonstrated counterexamples and graph gates.
