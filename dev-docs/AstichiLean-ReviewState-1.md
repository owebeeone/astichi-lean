# Astichi Lean — STATE-AXIS REVIEW

**Review object:** Round 2, `astichi-lean` at `ec5ff9aa84f6f2ef96bfe5a9b35f4256441bf68b`, DRAFT `README.md` and `VALIDATION.md`.
**Baseline:** `4eda8b5d00ff8a3f27d643384da1a453c0ab07d5`. Read the checkout and Git diff. Corrected HEAD and clean status verified before and after.
**Date:** 2026-12-18
**Axis:** State, composition, proof semantics and failure direction. Independent, adversarial, read-only. I replace the prior reviewer because shared interfaces changed. Nothing here relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — two P0 and one P2 block. Two P3 findings concern the trusted graph interpretation.

---

## 0. Evidence base

Read both drafts, prior State review, remediation plan, `src/astichi_lean/` lowering, composition and semantics, `tests/test_review.py:1–131`, `examples/{survey,lifecycle_checks,scope}.py`, `examples/graph/{__init__.py:1–94,Graph.lean:1–273,Proof.lean:1–483,Compare.lean:1–12}` and bindings.

Survey help and 26 tests passed. Regeneration matched `dist/Cycle.lean` byte-for-byte. Lean with warnings fatal accepted it and the in-memory 121 definitions, scope, factory, guard and renamed proof. All 1,062 Python comparisons agreed. All 23 supplied mutations failed inside the proof. Additional probes below used Lean stdin and Python 3.12.12. No Leanchecker replay.

## Problem, requirement provenance, and scope

The operator requested open composition, all 121 translations and a generic closed-graph proof with a standard-library runtime. `README.md:3–5,119–148,185–194` supports the blocking invariants. Existing Astichi materialization and Lean demonstrate the defects. Remedies belong in `astichi-lean` alone. Astichi, Lifecycle and YIDL remain reference-only. No infrastructure prerequisite emerged.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-1 | Forward free imports | Nested `f` observed 22, matching `return renamed` | Closed |
| P0-2 | Pass row machine | Original assignment with outer 99 yielded `[2,3]` across all three forms | Closed witness |
| P2-1 | Branch directly | Original `if x or False` returned 7 after one test | Closed witness |
| P2-2 | Preserve unpacking | Integer versus tuple keys, wrong arity unsupported | Closed |
| P2-3 | Last assignment wins | Repeated `x,x` selected 2 | Closed |
| P3-1 | Separate cursors | Root-as-child failed `childBinding`, Python case 10 gave `cycle 0` versus `[1,0]` | Closed |

## Changed-range analysis

The range adds contextual row ports, inherited imports, branch lowering, unpacking fixes, tagged graph values, path and reporter checks, controls and exclusive output after checks. `Graph.lean` is unchanged. **NEW ARCHITECTURAL root cause P0-3** concerns the open expression contract. A value computation alone loses the distinction between testing and returning an operand. The other findings have localized remedies.

## 1. Findings

### [P0-3] Open guards retest short-circuited values

`src/astichi_lean/lean.py:147–161,269–274,339–341`. Fill `if astichi_hole(body): return 7` followed by `return 8` with `astichi_pass(x,outer_bind=True) or False`. Let `x` be true only on its first truth call. Lean proved open application returns 8 after two calls. Filled Lean and materialized Python return 7 after one. Supply a predicate interpretation for guard ports alongside value interpretation where needed. Regress three-way equality including call counts.

### [P0-4] Insertion ignores row shadowing

`fragment.py:50–79,93–110` and `lower.py:279–296,318–327` under `src/astichi_lean/`. Prepend `astichi_import(x)` to the prior row witness and bind `x="renamed"`. Both fill orders claim closure and produce `[100,100]` with outer 99. Open application and Astichi’s `[renamed+1 for renamed in [1,2]]` produce `[2,3]`. Mask row-bound imports during filter/result linking or reject ambiguity. Regress both orders against materialization.

### [P2-4] Value negation uses branch semantics

`src/astichi_lean/lean.py:267–268`. With P0-3’s object, `return not (x or False)` returns true after two tests in Python. Lean proved false after one. Evaluate the operand as a value before negating. Regress alongside conditional `not`.

### [P3-2] Visitor fabricates an empty root collection

`examples/graph/Proof.lean:64,157,240`. Insert `[visited.add(field_id) for item in factory_fields]` after `visiting.add(field_id)`. Lean still proves correctness and reports `cycle 0` for case 4. Python accepts `[0]`. Reject unavailable root reads or supply actual roots. Require this mutation to fail.

### [P3-3] Flag writes remain invisible to the same callback

`examples/graph/Proof.lean:65,76–78,263–271`. Follow `cycle_found = True` with `if cycle_found: [].index(field_id)`. Lean still passes. Python raises `ValueError` before returning in case 4. Read the stored flag or reject post-write reads. Regress this conditional fault.

## 2. Invariant analysis

`refinement` and `driverRefinement` equate the generated callback and driver under the client machine to DFS. For arbitrary finite closed inputs, distinct active ancestors bound recursion to `nodes.length + 1`. `correct` excludes exhaustion, rejection witnesses a positive cycle, and success gives exactly the vertices once, providers first. Printed axioms were standard only.

`firstReport` checks an isolated clean-counter transition. Neither `fromRecords` nor the traversal theorem executes `operation`. Resolution, delivery, later unwinding and Python correspondence remain trusted. Both P3 mutations are caught by comparison.

## 3. Risks and next action

Exclusive creation protects existing files. Interrupted writes can leave a partial fresh file. Correct the open composition contract and rerun these witnesses and graph gates.
