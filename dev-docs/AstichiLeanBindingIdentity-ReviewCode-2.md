# Astichi Lean binding identity — CODE-AXIS REVIEW

**Review object:** `astichi-lean` `5f2d542ab1b06e5f068569e129bfad5f2b2230dc`, DRAFT `dev-docs/AstichiLeanBindingIdentity.md`.

**Baseline:** `c8027c13c089739fafc304afa42478ed527ad8c6`. Read checkout and diff. Verified unchanged clean HEAD twice.

**Date:** 2026-12-18

**Axis:** Code and Surface. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — One P0 blocks. I pre-commit to GO on a revision resolving P0-35 as specified.

---

## 0. Evidence base

Read checkpoint, survey help, README, VALIDATION composition checks, draft, historical findings, Code-1 and RemPlan-2. Ran adapted original witnesses, `examples/identity.py:155–340` through Scope and independent applications. Lean accepted 541 examples with warnings fatal.

## Problem, requirement provenance, and scope

The user requires binding identity through fills. README:133–138,164–179 covers class suppliers and unreachable collisions. Local translator changes suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-35] Enclosing collection skips class-local suppliers

`binders.py:83–89` traverses classes without declaring their imports as `resolution.py:494–498` does.

```python
def fn():
    if False:
        class C:
            astichi_import(x)
            astichi_hole(a)
    return renamed
```

Bind `x="renamed"`. Insert `astichi_import(x,outer_bind=True)` followed by `z=astichi_hole(b)`. Fill `b` with expression `x`.

All five orders accept. Astichi emits `return renamed__astichi_scoped_1`. With only `renamed=22`, Python raises `NameError`. Lean proves 22 for independent `inScope`, assembled bodies and return slices. Class projection alone rejects.

Declare class suppliers during enclosing collection while preserving ownership. Regress rejection across those orders and projections alongside a distinct-name control.

## 2. Invariant analysis

Guard and factory applications passed from source. Duplicate keywords, parameters and wrong argument lanes reject. Survey defaults and cleanup are documented.

## 3. Risks and next action

Correct class traversal before acceptance.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-33 | Resolve occurrences | Both reject, Python `[2]` and 23 | Closed |
| P0-34 | Replay enclosing checks | Both orders reject, materialized `z=22` | Closed |
| P3-3 | Separate optimization | Six nestings emit 1,337,973 characters | Open, nonblocking |

## Changed-range analysis

`c8027c1..5f2d542` changes collection, projection replay, fixtures and documentation within scope. P0-35 is a local omission using existing declaration machinery. No new architectural cause.
