# Astichi Lean binding identity — CODE-AXIS REVIEW

**Review object:** `astichi-lean` `1f4d470090600a8f0994c037d600453d8be0cc4f`, DRAFT `dev-docs/AstichiLeanBindingIdentity.md`.

**Baseline:** `5f2d542ab1b06e5f068569e129bfad5f2b2230dc`. Read checkout and Git diff. Verified unchanged clean HEAD twice.

**Date:** 2026-12-18

**Axis:** Code and Surface. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — One new P0 blocks.

---

## 0. Evidence base

Read checkpoint, survey help, README, VALIDATION composition checks, draft, Code-2 and RemPlan-3. Reran P0-35 and adjacent Astichi assemblies. Lean accepted 563 Scope examples and independent comparisons with warnings fatal.

## Problem, requirement provenance, and scope

The user requires binding identity through fills. README:133–138,164–183 distinguishes class suppliers from lexical storage sharing. Local translator corrections suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-36] Class-local imports incorrectly bridge lexical ownership

`src/astichi_lean/resolution.py:320–328,357–359` shortens the owner path for any matching parent import, including `shell=False`.

Compile `def fn():` containing `astichi_hole(a)` followed by `return renamed`. Insert this block at `a`.

```python
class C:
    astichi_import(x)
    astichi_hole(b)
```

Bind `x="renamed"`. Insert `astichi_import(x,outer_bind=True)` then `z=x` at `b`. All five orders accept. Astichi emits `z=renamed__astichi_scoped_1`, raising `NameError`. The projected class proves `z=22` with only `renamed=22`.

Replacing `z=x` with `x=5` proves projected `renamed=5` while the materialized class preserves 22. Require a shell import to extend lexical ownership. Regress both collisions before and after projection.

## 2. Invariant analysis

Guard and factory applications passed. Duplicate parameters, keywords and wrong argument lanes reject. Survey defaults and cleanup are documented.

## 3. Risks and next action

The local correction cap is exhausted. Withhold acceptance pending operator disposition.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-35 | Declare class suppliers | Five orders and slices reject, distinct controls return 22 | Closed |
| P3-3 | Separate optimization | Six nestings emit 1,337,973 characters | Open, nonblocking |

## Changed-range analysis

`5f2d542..1f4d470` changes class collection, ownership checks, fixtures and documentation within scope. P0-36 is local to the parent-import predicate. No new architectural cause.
