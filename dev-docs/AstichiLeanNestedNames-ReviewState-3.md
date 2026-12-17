# Astichi Lean nested names — STATE-AXIS REVIEW

**Review object:** `astichi-lean` at `df9e3235036cc0e3182efc7b54152652bddd2993`, DRAFT `dev-docs/AstichiLeanNestedNames.md`, 2026-12-18.
**Baseline:** `3d9363773b4bf892d06abe8093a955d3c34498ff`. Read checkout and Git diffs. Verified exact HEAD and clean `main` before and after.
**Date:** 2026-12-18
**Axis:** Composition, state and failure direction. Independent, adversarial, read-only replacement reviewer. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — one P0 and one P2 block.

---

## 0. Evidence base

Read checkpoint, DRAFT, README, VALIDATION, historical reproduction, State reviews 2–3, all focused State reports and plans, `src/astichi_lean/{fragment.py:50–189,lower.py:32–111,318–333,lean.py:309–388}`, `examples/{scope.py:8–486,Guard.lean:9–71}` and `tests/test_review.py:22–250`.

Survey help passed. Lean with warnings fatal accepted 121 definitions, Scope’s 168 examples plus three concrete checks, Factory, Guard and both reproductions via stdin.

## Problem, requirement provenance, and scope

The user requires open representations to compose as holes are filled. DRAFT lines 25–30 and README lines 130–137,199–203 require visible suppliers and correct row identity. Both failures concern `astichi-lean` composition. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-12] An intermediate import loses its effect on an inserted expression’s row

`lower.py:328–333` fixes the leaf binder to `"x"`. `fragment.py:116–139` relinks only its read.

Reuse P0-6’s root and environment. Insert `astichi_import(x,outer_bind=True)` followed by `return astichi_hole(b)`, then `[astichi_pass(x,outer_bind=True)+1 for x in [9]]`. Astichi emits `return [renamed+1 for renamed in [9]]`. Lean proved `[10]` there, versus `[23]` for matching `"renamed"` arguments, intermediate emission and all five completed orders. Serialized and API-bound passes reproduced it.

Removing only the middle import restores `[23]` in Astichi. Lean proved both assembled programs identical for every machine. No sibling wiring or generated hygiene suffix participates. Preserve effective expression binders through intermediate substitution and regress both controls.

### [P2-7] Class bases and decorators miss class-local suppliers

`fragment.py:142–161` handles only functions. Use `class Cl(astichi_hole(a)):` containing `astichi_import(x)` and `pass`. Insert `astichi_hole(b).__base__`, then `astichi_pass(x).Base`. Astichi emits `Cl(renamed.Base.__base__)`. Binding before the leaf leaves `ImportedName("x")` open in three orders. Both late orders close. Lean requires a redundant string for early equality. Include class declarations during descent and regress bases and decorators across all five orders.

## 2. Invariant analysis

Guard preserved pending state on rejection and completed active writes. Missing locals and equal integer identity stopped unsupported. Hardcoding one read broke `plugIdentity`.

## 3. Risks and next action

No persistence boundary changed. Keep the correction unaccepted pending disposition.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-5 | Carry ancestor | Five orders gave 24 | Closed |
| P0-6 | Preserve parameters | 11 and 34 rejected, 22 and 45 proved | Closed |
| P0-7 | Defer row capture | `[45,45]` | Closed |
| P0-8 | Positional imports | Both orders `[23,23]` | Closed |
| P0-9 | Rename rows | `[[2,2],[3,3]]` | Closed witness |
| P0-10 | Preserve export crossings | 45, standalone 9 | Closed |
| P0-11 | Relink bound markers | Both forms 45, 34 rejected | Closed |

## Changed-range analysis

Since `e28f79abd253e4964a67a0493931359028322bd7`, marker lowering, import propagation, signature scope, fixtures and documentation changed. P0-12 extends the existing row-identity architectural cause. P2-7 is local. No new architectural root cause identified.
