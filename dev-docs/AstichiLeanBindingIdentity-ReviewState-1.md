# Astichi Lean binding identity — STATE-AXIS REVIEW

**Review object:** `astichi-lean@c8027c13c089739fafc304afa42478ed527ad8c6`, DRAFT `dev-docs/AstichiLeanBindingIdentity.md`.
**Baseline:** `6815ce63c59be3427cef9d4c22ac5fe5c5212da2`. Read checkout and Git diff. Verified clean HEAD twice.
**Date:** 2026-12-18
**Axis:** Composition and failure direction. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — two P0 findings block.

---

## 0. Evidence base

Read checkpoint, DRAFT, prior State reports, remediation plan, README composition, VALIDATION and changed sources. Ran real Astichi and CPython witnesses. Lean accepted Scope and 70 additional equations via stdin with warnings fatal.

## Problem, requirement provenance, and scope

The user requires independent terms to compose through filling. README promises rejection of unshared overlaps. Local resolver corrections suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite.

## 1. Findings

### [P0-34] Inline ownership loses late substitution

`binders.py:75–80,119–123`. In `fn()`, import `x` as `renamed` and fill block `a` with `astichi_import(x,outer_bind=True)`, `x=5`, then `return astichi_hole(b)`. Insert `[astichi_pass(x,outer_bind=True)+1 for x in [17]]`. Astichi freshens the row and returns `[6]`. Lean proves `[18]`. With `b=x+1`, Python raises NameError while Lean proves 6. Compare effective inline keys while preserving ownership. Regress both variants.

### [P0-35] Supplier lookup ignores child bindings

`resolution.py:228–232`. Start `fn()` with only hole `a`. Insert `astichi_import(y)`, `y=5`, then block `b` returning `renamed+1`. Bind `y="renamed"` with `renamed=22`. The checker compares `y`. Astichi privatizes the write and returns 23. Lean proves 6. Retain the declaring supplier’s destination and require rejection before and after filling.

## 2. Invariant analysis

Independent applications matched erroneous fills across five orders and projections.

## 3. Risks and next action

Withhold acceptance pending correction.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-30 | Supplied writes | Rejected, Python 23 | Closed |
| P0-31 | Operand owner | Rejected, NameError | Closed |
| P0-32 | Row target | Rejected, Python `[6]` | Closed |
| P0-33 | Class base | Rejected, Python 22 | Closed |
| Owner A | Class suite | Rejected, materialized `z=22` | Closed |
| Owner B | Parameter | Rejected, explicit pass returned 1 | Closed |

## Changed-range analysis

Collector, pass provenance, resolver, fixtures and documentation stayed within scope. Both causes are local omissions in applying existing substitutions to collision checks. No persistence changes.
