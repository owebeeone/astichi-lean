# Astichi Lean binding identity — STATE-AXIS REVIEW

**Review object:** `astichi-lean@5f2d542ab1b06e5f068569e129bfad5f2b2230dc`, DRAFT `dev-docs/AstichiLeanBindingIdentity.md`.
**Baseline:** `c8027c13c089739fafc304afa42478ed527ad8c6`. Read checkout and Git diff. Verified clean HEAD twice.
**Date:** 2026-12-18
**Axis:** Composition and failure direction. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — two P0 findings block.

---

## 0. Evidence base

Read checkpoint, DRAFT, prior State reports, remediation plan, README composition, VALIDATION and changed sources. Replayed Astichi and CPython witnesses. Lean accepted 541 Scope examples and additional equations via stdin with warnings fatal.

## Problem, requirement provenance, and scope

The user requires independent terms to compose through filling. README promises collision checks. Local corrections suffice in `astichi-lean`. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite.

## 1. Findings

Both witnesses start with `renamed=22`. Astichi privatizes the write and returns 22. Lean proves 5 for independent and filled terms.

### [P0-36] Supplier normalization skips intermediate ownership

`resolution.py:309–317,346–349`. In `fn()`, import `x` as `renamed`, insert block `a`, then `return renamed`. Fill `a` with `astichi_hole(b)` and `b` with `astichi_import(x,outer_bind=True)` followed by `x=5`. Check intervening declarations before assigning root ownership. Reject all five orders and slices. Adding the same import to the wrapper correctly yields 5.

### [P0-37] Enclosing collection skips class declarations

`binders.py:83–89`. In `fn()`, put `class C` under `if False`. Inside C import `x` as `renamed` and fill `b` with `astichi_import(x,outer_bind=True)` then `z=x`. After the conditional insert `renamed=5` then `return astichi_pass(k)` with `k="renamed"`. Collect under the class environment. Regress all six orders and projections.

## 2. Invariant analysis

Class projection detected P0-37. The enclosing function missed it.

## 3. Risks and next action

Withhold acceptance pending correction.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-34 | Late substitution | Both rejected, Python `[6]` and NameError | Closed |
| P0-35 | Child supplier | Rejected, Python 23, distinct destination accepted | Closed |

## Changed-range analysis

Collector, resolver, fixtures and documentation stayed within scope. Both causes are local omissions using existing owner paths and declaration frames. No persistence changes.
