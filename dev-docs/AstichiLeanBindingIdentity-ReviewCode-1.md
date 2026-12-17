# Astichi Lean binding identity — CODE-AXIS REVIEW

**Review object:** `astichi-lean` `c8027c13c089739fafc304afa42478ed527ad8c6`, DRAFT `dev-docs/AstichiLeanBindingIdentity.md`.

**Baseline:** `6815ce63c59be3427cef9d4c22ac5fe5c5212da2`. Read checkout and diff. Verified clean unchanged HEAD twice.

**Date:** 2026-12-18

**Axis:** Code and Surface. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Two P0s block.

---

## 0. Evidence base

Read checkpoint, survey help, README, VALIDATION, draft, historical findings, Code reports and RemPlan-1. Ran adapted witnesses, 535 Scope examples and independent comparisons through `lean -DwarningAsError=true --stdin`.

## Problem, requirement provenance, and scope

The user requires binding identity through fills. README:164–179 promises collision rejection. Local translator corrections suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

Use `fn()` with local `astichi_import(x)`, bind `x="renamed"` and initialize `renamed=22`.

### [P0-33] Collision checking loses the occurrence’s substitution environment

`binders.py:26–40,75–80`, `resolution.py:221–233` reconstruct destinations from suite names. Fill `astichi_hole(a)` with `astichi_import(x,outer_bind=True)`, `x=1`, `return astichi_hole(b)`. Insert `[astichi_pass(x,outer_bind=True)+1 for x in [17]]`. Astichi privatizes the row and returns `[2]`. Independent `inScope`, projections and both orders prove `[18]`.

Also omit the host import, bind the writer’s own `astichi_import(y)` to `renamed`, write `y=1` and insert `return renamed+1` as a nested block. Python returns 23, Lean proves 2. Compare resolved occurrence keys while preserving ownership. Regress both rejections.

### [P0-34] Class projection freezes enclosing checks

`resolution.py:157–176` refreshes only the innermost suite. Project the body of `class C: astichi_hole(a)` preceding `return C.z+renamed`. Insert `renamed=5` then `z=astichi_pass(x,outer_bind=True)`. Lean proves `z=5`, materialization gives 22. Filling first rejects. Replay enclosing collision checks and regress both orders.

## 2. Invariant analysis

Guard and factory applications passed. Duplicate parameters, keywords and wrong argument lanes reject. Survey defaults and cleanup are documented.

## 3. Risks and next action

Correct both before acceptance.

## Prior-finding closure table

Fresh same-axis reruns.

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-30 | Include supplied writes | Rejects, Python 23 | Closed |
| P0-31 | Preserve operands | Rejects, NameError | Closed |
| P0-32 | Collect bases | Rejects, Python 22 | Closed |
| Owner A | Class suite | Slice rejects | Closed |
| Owner B | Parameter | Implicit rejects, explicit returns 1 | Closed |
| P3-3 | Separate | Six nestings emit 1,337,973 characters | Open, nonblocking |

## Changed-range analysis

`6815ce6..c8027c1` changes provenance, collision checks, fixtures and documentation within scope. P0-33 is architectural because collection separately reconstructs resolution. P0-34 is local to projection replay.
