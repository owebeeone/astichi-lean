# Astichi Lean — STATE-AXIS REVIEW

**Review object:** Round 3, `astichi-lean` at `1a1fe15bbe254a17cb573fd5aaa29dab6199b6b2`, DRAFT `README.md` and `VALIDATION.md`.
**Baseline:** `ec5ff9aa84f6f2ef96bfe5a9b35f4256441bf68b`. Read checkout and Git diff. Verified corrected HEAD and clean status before and after.
**Date:** 2026-12-18
**Axis:** State, composition, failure direction and proof semantics. Independent, adversarial, read-only. I replace the previous reviewer because shared interfaces changed. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — one P0 and two P2 block. Two P3 findings concern the trusted graph interpretation.

---

## 0. Evidence base

Read both drafts, both prior State reports, remediation plan 2, package lowering, composition, emitter and semantics, `tests/test_review.py:1–165`, `examples/{survey,scope,lifecycle_checks}.py`, bindings and `examples/graph/{__init__.py:1–94,Graph.lean:1–273,Proof.lean:1–485,Compare.lean:1–12}`.

Survey help and `test_semantics` passed. Regeneration matched `dist/Cycle.lean` byte-for-byte. Lean with warnings fatal accepted that file and the in-memory 121 definitions, scope, factory, guard and renamed proofs. All 1,062 Python comparisons agreed. All 26 supplied mutations failed inside the proof. No disk-writing tests or Leanchecker replay.

## Problem, requirement provenance, and scope

The operator requested open composition, all 121 translations and a generic closed-graph proof with standard-library runtime. Astichi materialization and Lean expose defects in composition and advertised call handling. Local changes in `astichi-lean` suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-1 | Forward imports | Nested `f` observed 22 | Closed |
| P0-2 | Pass row machine | Assignment yielded `[2,3]` across three forms | Closed |
| P2-1 | Branch directly | `if x or False` returned 7 after one test | Closed |
| P2-2 | Preserve unpacking | Integer versus tuple keys, wrong arity unsupported | Closed |
| P2-3 | Last write wins | Repeated `x,x` selected 2 | Closed |
| P3-1 | Separate cursors | Root-as-child failed `childBinding`, Python case 10 gave `cycle 0` versus `[1,0]` | Closed |
| P0-3 | Operand pair | Open and filled returned 7 after one test, materialized equivalent | Closed |
| P0-4 | Row precedence | Both orders matched materialization with outer 7 and 99 | Closed |
| P2-4 | Value negation | True after two calls, guard used one | Closed |
| P3-2 | Reject missing roots | Both mutations failed `one` | Closed |
| P3-3 | Read stored flag | Post-write fault failed `backEdge` | Closed |

## Changed-range analysis

The range adds operand pairs, outer-name parameters, row masking, keyed argument handling and callback state corrections. `Graph.lean` is unchanged. P0-5 extends the previously identified name-resolution defect across nested insertions. The remaining defects have localized causes. No new architectural root cause identified.

## 1. Findings

### [P0-5] An intermediate insertion loses its enclosing name

`src/astichi_lean/fragment.py:81–95,103–104`. Compose `astichi_import(x)` followed by `astichi_hole(n)` with `return astichi_hole(b)+1`, then `astichi_pass(x,outer_bind=True)+1`. Bind `x="renamed"`. With `x=11`, `renamed=22`, Lean proved both closed fill orders return 13. Open application and Astichi’s `return renamed+1+1` return 24. Preserve unresolved outer references through intermediate parts until enclosing bindings are available (`README.md:153–159`). Regress both orders against all three forms.

### [P2-5] Specialized sorting drops the authored keyword during validation

`src/astichi_lean/lower.py:455–461`. Fill `sorted(astichi_hole(body),key=lambda v:v.rank)` with `astichi_funcargs(xs,key=3)`. Astichi rejects the duplicate. The generator claims closure and postpones failure to execution, violating `README.md:99–102`. Reserve `key` during validation. Test direct and late-bound collisions.

### [P2-6] Forwarded sort arguments cannot emit

`src/astichi_lean/lean.py:255–272`. `def f(*xs): return sorted(*xs,key=lambda v:v.rank)` reports closed without issues, then raises `Unsupported('no interpretation for Spread')`. Support forwarding as documented. Regress one forwarded list and invalid arities.

### [P3-4] Lambda parameters leak into traversal

`examples/graph/Proof.lean:69–71,129–136`. Insert `field_order[item]` after `visiting.add(field_id)`. Lean passes while Python raises `NameError` on case 2. Restrict `item` to the key closure and require this mutation to fail.

### [P3-5] Diagnostic generator abstraction hides traversal writes

`examples/graph/Proof.lean:110,142`. Insert `' -> '.join(visited.add(field_id) or '' for item in path)` after the same push. Lean passes and reports `cycle 0` on case 4. Python accepts `[0]`. Restrict ignored generator execution to diagnostic rendering. Regress this mutation.

## 2. Invariant analysis

`refinement` and `driverRefinement` equate generated projections to DFS. Distinct active ancestors bound recursion to `nodes.length + 1`. `correct` gives a positive cycle witness or exactly the vertices once, providers first. Acceptance iff acyclic holds. Printed axioms were standard only.

`firstReport` checks an isolated clean-counter transition. Neither traversal nor `fromRecords` executes `operation`. Resolution, delivery, unwinding and Python correspondence remain trusted. Independent comparison caught both P3 mutations.

## 3. Risks and next action

Exclusive creation protects existing files. Interruption can leave partial fresh output. Correct the three blockers and rerun these witnesses and graph gates.
