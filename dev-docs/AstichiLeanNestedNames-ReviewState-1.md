# Astichi Lean nested names — STATE-AXIS REVIEW

**Review object:** `astichi-lean` at `554a41f8d353446f8b6c2b43f32f4cbe277a25c2`, DRAFT `dev-docs/AstichiLeanNestedNames.md`, 2026-12-18.
**Baseline:** `3d9363773b4bf892d06abe8093a955d3c34498ff`. Read checkout and Git diffs. Verified HEAD and clean status before and after.
**Date:** 2026-12-18
**Axis:** Composition, state and failure direction. Independent, adversarial, read-only replacement reviewer. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — two P0 findings block.

---

## 0. Evidence base

Read checkpoint, DRAFT, State reviews 2–3, original focused State review, remediation plan 1, README, VALIDATION, `src/astichi_lean/{fragment.py:50–156,lower.py:265–327,lean.py:309–386}`, `examples/{scope.py:47–253,Guard.lean:9–70}` and `tests/test_review.py:86–226`.

Survey help passed. Lean with warnings fatal accepted all 121 definitions, Scope, Guard, Factory and both counterexamples via stdin.

## Problem, requirement provenance, and scope

The user requires open representations to compose as holes are filled. The emitter now preserves free parameters, but scope resolution still changes reads contrary to DRAFT lines 25–30 and README lines 153–182. Both witnesses use one explicit rename and distinct materialized bindings. Neither involves sibling wiring. Local corrections in `astichi-lean` suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-9] A renamed host row collapses into a child row

`fragment.py:132–143`, `lower.py:318–327`, `lean.py:309–313` retain the source spelling for both row machines.

Bind `x="renamed"` in `astichi_import(x)` followed by `return [astichi_hole(n) for x in [1,2]]`. Insert `[astichi_hole(b) for x in [9,10]]`, then `astichi_pass(x,outer_bind=True)+1`.

Astichi emits `[[renamed+1 for x in [9,10]] for renamed in [1,2]]`. Lean proved `[[2,2],[3,3]]` there, versus `[[10,11],[10,11]]` in all five assembly orders. Open application with `"renamed"` reads ambient 22 instead. Preserve the effective row binding through lowering and insertion. Regress all routes against materialization.

### [P0-10] A local export captures an explicit outer read

`fragment.py:62–64,78–90` fixes the leaf to an intervening export. Prefix P0-6’s mixed middle with `x=9` and `astichi_export(x)` on separate lines. Astichi emits `x=9` then `return renamed+(renamed+1)`. With matching `"renamed"` arguments, Lean proved 45 for open application and materialization, 32 for independent intermediate emission and all five completed orders. Distinguish explicit outer references from ordinary import demands. Regress both against this export.

## 2. Invariant analysis

Guard preserved pending state on rejection. Active writes succeeded. Missing locals and equal integer identity stopped unsupported. Hardcoding one read broke `plugIdentity`.

## 3. Risks and next action

No persistence boundary changed. Correct both capture paths and rerun the scope witnesses.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-5 | Carry ancestor | Open, intermediate, five orders and Astichi gave 24 | Closed witness |
| P0-6 | Preserve free names | Historical 11 and 34 rejected, 22 and 45 proved | Closed witness |
| P0-7 | Defer row capture | Five orders gave `[45,45]` | Closed witness |
| P0-8 | Retain payload imports | Both orders gave `[23,23]` | Closed witness |

## Changed-range analysis

Since `924ed141398d51b33dbe6765f19fafd8804457a4`, row masking, payload inheritance, fixtures, tests and documentation changed. Both findings extend existing name-resolution defects. No new architectural cause identified.
