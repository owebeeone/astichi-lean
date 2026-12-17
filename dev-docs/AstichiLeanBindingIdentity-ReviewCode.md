# Astichi Lean binding identity — CODE-AXIS REVIEW

**Review object:** `astichi-lean` `6815ce63c59be3427cef9d4c22ac5fe5c5212da2`, DRAFT `dev-docs/AstichiLeanBindingIdentity.md`.
**Baseline:** `21d7e2012831620cab7661462dfdaf371b9c1e72`. Read checkout and diff. Verified clean unchanged HEAD twice.
**Date:** 2026-12-18
**Axis:** Code and Surface. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Three P0s block.

---

## 0. Evidence base

Read checkpoint, survey help, README, VALIDATION, draft, prior Code report and findings. Ran adapted historical witnesses, all 515 Scope examples and independent counterexamples through `lean -DwarningAsError=true --stdin`.

## Problem, requirement provenance, and scope

The user requires binding identity across fills. README:164–172 promises collision rejection. Local translator fixes suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisites emerged.

## 1. Findings

Each witness starts with `def fn():` containing `astichi_import(x)` then `astichi_hole(a)`. Bind `x="renamed"` with initial value 22. Independent application, both orders and projection agree on the wrong result.

### [P0-30] Supplied writes escape collision checks

`resolution.py:231–272` discards supplied writers. Insert `astichi_import(x,outer_bind=True)`, `x=1`, `astichi_hole(b)`. Fill `b` with `return renamed+1`. Astichi privatizes the write and returns 23. Lean proves 2. Check supplier destinations against contributed ordinary reads. Regress alongside explicit reads.

### [P0-31] Inline expressions lose ownership

`binders.py:71–74` merges inline owners. Insert `renamed=5` then `return astichi_hole(b)+astichi_pass(x,outer_bind=True)`. Fill `b` with `renamed`. CPython raises `NameError`. Lean proves 10. Preserve expression provenance and regress rejection.

### [P0-32] Class bases escape collection

`binders.py:75–77` skips bases. Before `a` add `if False:` containing `class C(renamed): pass`. Insert `renamed=5` then `return astichi_pass(x,outer_bind=True)`. Astichi returns 22. Lean proves 5. Collect header reads and regress rejection.

## 2. Invariant analysis

Source-only guard and factory applications passed. Duplicate parameters, keywords and unimported shadows reject. Survey defaults and cleanup are documented.

## 3. Risks and next action

Correct all three before acceptance.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P2-25 | Resolve writer | Both orders return 2 | Closed |
| P3-3 | Separate | Six nestings emit 1,337,973 characters | Open, nonblocking |

## Changed-range analysis

`21d7e20..6815ce6` changes binding facts, resolution, fixtures and documentation within scope. All three causes are local to collection or comparison. No new architectural cause.
