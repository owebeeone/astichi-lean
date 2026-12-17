# Astichi Lean binding identity — STATE-AXIS REVIEW

**Review object:** `astichi-lean@6815ce63c59be3427cef9d4c22ac5fe5c5212da2`, DRAFT `dev-docs/AstichiLeanBindingIdentity.md`.
**Baseline:** `21d7e2012831620cab7661462dfdaf371b9c1e72`. Read checkout and Git diff. Verified clean HEAD twice.
**Date:** 2026-12-18
**Axis:** Composition and failure direction. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — four P0 findings block.

---

## 0. Evidence base

Read checkpoint, DRAFT, State-3, README composition, VALIDATION and changed sources. Adapted `NamePhaseReviewFindings.md` in memory. Lean accepted 515 Scope examples and 30 additional equations with warnings fatal.

## Problem, requirement provenance, and scope

The user requires independent terms to compose through filling. Private capture and rejected imported writes justify local resolver changes. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite.

## 1. Findings

In `fn()`, start with `astichi_import(x)` then `astichi_hole(a)`. Bind `x="renamed"` with `renamed=22`. Let `P` denote `astichi_pass(x,outer_bind=True)`. Regress each witness across binding orders and projections.

### [P0-30] Supplier exemption erases ownership

`resolution.py:228–232,264–272`. Insert `astichi_import(x,outer_bind=True)`, `x=5`, then block `b` returning `renamed+1`. Astichi privatizes the write and returns 23. Lean proves 6. Check supplied writes against unrelated contributed reads.

### [P0-31] Inline expressions inherit writer identity

`binders.py:71–74`. Insert `renamed=5` then `return astichi_hole(b)` with `b=renamed+1`. Astichi freshens the read, producing NameError. Lean proves 6. Preserve expression ownership.

### [P0-32] Row identity disappears

`binders.py:102–107`. Insert `renamed=5`. Append host `return [astichi_hole(b) for renamed in [17]]` with `b=P+1`. Astichi freshens the row, returning `[6]`. Lean proves `[18]`. Check competing row bindings.

### [P0-33] Class headers escape collection

`binders.py:75–77`. Append host `class C(renamed): pass`. Insert `renamed=5` then `return P`. Astichi returns 22. Lean proves 5. Collect enclosing base reads.

## 2. Invariant analysis

Independent terms matched erroneous fills. Both nested failures survived five orders. Nine private-capture slices rejected correctly.

## 3. Risks and next action

Withhold acceptance pending correction.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-29 | Reject capture | Original rejected, supplied key preserved 22 | Closed |
| P2-11 | Link writer | Original stored 5 and returned 11, reader variant returned 2 | Closed |

## Changed-range analysis

Collector, IR, resolver, fixtures and documentation stayed within scope. All four causes are local to occurrence collection or collision checking. No persistence changes.
