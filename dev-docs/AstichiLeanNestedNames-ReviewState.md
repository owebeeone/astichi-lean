# Astichi Lean nested names — STATE-AXIS REVIEW

**Review object:** `astichi-lean` at `924ed141398d51b33dbe6765f19fafd8804457a4`, DRAFT `dev-docs/AstichiLeanNestedNames.md`, 2026-12-18.
**Baseline:** `3d9363773b4bf892d06abe8093a955d3c34498ff`. Read checkout and Git diff. Verified HEAD and clean status before and after.
**Date:** 2026-12-18
**Axis:** State, composition and failure direction. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — two P0 findings block.

---

## 0. Evidence base

Read the checkpoint, DRAFT, historical reproduction, State reviews 2–3, README composition contract, VALIDATION, `src/astichi_lean/{fragment.py:50–152,lean.py:321–386,lower.py:265–327,368–417}`, `examples/{scope.py:47–184,Guard.lean:9–70}` and `tests/test_review.py:86–226`.

Survey help passed. Lean with warnings fatal accepted all 121 definitions, Scope, Guard and the counterexamples below via stdin.

## Problem, requirement provenance, and scope

The operator requires independently generated terms to compose as holes are filled. The emitter correction preserves surviving free names. Earlier scope resolution still destroys required distinctions, violating DRAFT lines 25–30 and README lines 130–175. Local resolution changes in `astichi-lean` suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-7] Intermediate row captures the leaf’s explicit outer reference

`fragment.py:78–88,132–147` fixes an inserted read to the row spelling before accounting for its enclosing insertion.

Reuse P0-6’s root, leaf and environment. Change the middle to `return [astichi_pass(x,outer_bind=True)+astichi_hole(b) for x in [1,2]]`. Astichi emits `return [renamed+(renamed+1) for x in [1,2]]`. Lean proved the open application with both names `"renamed"` returns `[45,45]`. Separately emitted middle and all five completed orders return `[24,25]`.

Preserve insertion provenance through row resolution. Regress all routes against Astichi while retaining direct host-row masking.

### [P0-8] Entering a row drops argument-payload imports

`fragment.py:133` inherits only block declarations. Use `return [fn(astichi_hole(n)) for x in [1,2]]` and `astichi_funcargs([astichi_hole(b) for y in [0]],__astichi_ph_0__=astichi_import(x))`. Bind payload `x="renamed"` before insertion. Reuse P0-6’s leaf. Let `fn` extract its singleton list’s element.

Lean proved filling `n` then `b` returns `[2,3]`. Prefilling `b`, open application and Astichi give `[23,23]`. Carry payload imports into row scope and regress both orders against materialization.

## 2. Invariant analysis

Guard rejected inactive edits with pending state preserved. Active writes succeeded. Missing locals and equal integer identity produced unsupported exits. Hardcoding one comparison read broke `plugIdentity`.

## 3. Risks and next action

Correct both scope paths together and rerun these witnesses. No persistence boundary changed.

## Prior-finding closure table

Fresh same-axis verification.

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-5 | Carry ancestor binding | Both original orders, open, intermediate and Astichi returned 24 | Closed witness |
| P0-6 | Preserve free names | Historical 11 and 34 rejected, corrected 22 and 45 proved | Closed witness |

## Changed-range analysis

The range changes emission, proof consumers, tests and documentation. Both findings extend the existing outer-name resolution defect upstream of emission. No new architectural root cause identified.
