# Astichi Lean binding identity — STATE-AXIS REVIEW

**Review object:** `astichi-lean@1f4d470090600a8f0994c037d600453d8be0cc4f`, DRAFT `dev-docs/AstichiLeanBindingIdentity.md`.
**Baseline:** `5f2d542ab1b06e5f068569e129bfad5f2b2230dc`. Read checkout and Git diff. Verified clean HEAD twice.
**Date:** 2026-12-18
**Axis:** Composition and failure direction. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — two P0 findings block.

---

## 0. Evidence base

Read checkpoint, DRAFT, State-2, remediation plan, README, VALIDATION and changed sources. Replayed Astichi and CPython witnesses. Lean accepted 563 Scope examples and 221 additional equations with warnings fatal.

## Problem, requirement provenance, and scope

The user requires independent terms to compose through filling. README promises collision checks. Local resolver corrections suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite.

## 1. Findings

In `fn()`, insert block `a`, assign `renamed=5`, then `return astichi_pass(k)`. Bind `k="renamed"`. Both witnesses start with `renamed=22`. Astichi privatizes the assignment and returns 22. Lean proves 5.

### [P0-38] Class-local declaration falsely bridges ownership

`resolution.py:320–327`. Insert `if False:` containing class C with `astichi_import(x)` and hole `b`. Bind `x="renamed"`. Fill `b` with `astichi_import(x,outer_bind=True)` then `z=x`. Only shell imports should bridge intervening blocks. Regress all six orders and slices.

### [P0-39] Projection checks stale supplier facts

`resolution.py:477–482`. Instead insert `if False: astichi_hole(b)` with the same reader. Give `fn` an outer-bound import of `x`. Project its last two statements before inserting into a module importing `x` as `renamed`. The checker uses unresolved facts despite visiting their replacements. Check resolved exclusions in both binding orders.

## 2. Invariant analysis

The unsliced second assembly rejected capture. Both distinct-destination controls agreed.

## 3. Risks and next action

Withhold acceptance at the review cap.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-36 | Check chain | Five orders rejected, linked control returned 5 | Closed |
| P0-37 | Class scope | Six permutations and projections rejected, Python 22 | Closed |

## Changed-range analysis

Collector, resolver, fixtures and documentation stayed within scope. Both findings are local misuse of existing declaration flags or resolved facts. No persistence changes.
