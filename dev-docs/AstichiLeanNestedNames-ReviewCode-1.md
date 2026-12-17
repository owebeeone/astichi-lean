# Nested name composition — CODE-AXIS REVIEW

**Review object:** `astichi-lean` at `554a41f8d353446f8b6c2b43f32f4cbe277a25c2`, DRAFT `dev-docs/AstichiLeanNestedNames.md`.
**Baseline:** `3d9363773b4bf892d06abe8093a955d3c34498ff`. Read checkout and Git diffs. Verified unchanged HEAD and clean `main` before and after.
**Date:** 2026-12-18
**Axis:** Code and Surface. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Two P0 and one P2 block.

---

## 0. Evidence base

Read checkpoint, README, survey help, VALIDATION, draft, remediation plan and prior Code reports. Traced `src/astichi_lean/fragment.py:54–156`, `lower.py:310–425`, `lean.py:309–386`. Lean with warnings as errors accepted 121 definitions, Guard, Factory, Scope and `tests/test_review.py:85–226` through stdin.

## Problem, requirement provenance, and scope

The user requires independently generated terms to compose as holes are filled. Free parameters survive emission, but row capture and inconsistent relinking still defeat composition. All remedies belong in `astichi-lean`. Astichi, YIDL and Lifecycle supplied reference inputs only. No dependency or infrastructure prerequisite emerged.

## 1. Findings

### [P0-10] Function-local imports incorrectly trigger row masking

`fragment.py:128–143` assumes every local import renames the row. Compile `def fn():\n    astichi_import(x)\n    return [astichi_hole(b) for x in [1,2]]`. Bind `x="renamed"` and fill `b` with `astichi_pass(x,outer_bind=True)+1`.

Astichi retains target `x` and reads `renamed`. With `renamed=22`, Lean proved matching open application and materialization yield `[23,23]`, both fill orders `[2,3]`. Preserve declaration scope when deciding masks. Regress whole-function and `function="fn"` projections.

### [P0-11] Fixed row keys erase an explicit rename

`ir.py:228–232`, `lean.py:309–313` retain literal row keys. Bind `astichi_import(x)\nreturn [astichi_hole(b) for x in [1,2]]` to `renamed` before inserting `[astichi_pass(x,outer_bind=True)+1 for x in [9]]`.

Astichi distinguishes outer `renamed` from inner `x`. Lean proved materialization yields `[[2],[3]]`, both fills `[[10],[10]]`, matching open `"renamed"` arguments `[[23],[23]]`. The client already supplied distinct names. Carry resolved row identities through emission and regress all routes.

### [P2-13] Prefilled clauses lose their supplier

`fragment.py:95–98` relinks against `Clause` instead of its branch. Bind `astichi_import(x)\nif False: pass\nelif astichi_elif(n): pass` to `renamed`. Insert `def astichi_elif():\n    astichi_import(x)\n    if True: value=[astichi_hole(b) for y in [1,2]]` with P0-10’s leaf. Prefilling leaves `port_x` unresolved. Lean rejected equality against the opposite order (`String → Block S` versus `Block S`). Relink through branch declarations and require both closed definitions to match materialization.

## 2. Invariant analysis

Lean rejected historical 11, 13 and 34. Distinct-name controls passed.

### Surface

Survey defaults and README migration, installation and cleanup are documented. Both checkout-only examples passed in memory.

## 3. Risks and next action

Correct all three cases and rerun independent comparisons.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-8 | Preserve names | Explicit 22, leaf 24, shared 45 | Closed |
| P0-9 | Retain payload imports | Both orders `[[23],[23]]`, no extra parameter | Closed |
| State P0-7 | Defer row capture | Five orders `[45,45]` | Closed |
| State P0-8 | Preserve positional import | Both orders `[23,23]` | Closed |

## Changed-range analysis

`924ed141398d51b33dbe6765f19fafd8804457a4..554a41f8d353446f8b6c2b43f32f4cbe277a25c2` changes masking, fixtures, tests and documentation within scope. P0-11 is a **new architectural root cause** involving row identity across independent machines. P0-10 and P2-13 are local scope errors.
