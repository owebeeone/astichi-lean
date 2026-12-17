# Astichi Lean name phase — STATE-AXIS REVIEW

**Review object:** `astichi-lean@1fc4fdc046bbd35adc33d3fa7d046aacf28c1971`, DRAFT `dev-docs/AstichiLeanNamePhase.md`.
**Baseline:** `2b5a1ff8a66f8886e67677e90aab5d0eb142cf8d`. Read checkout and Git diff. Verified clean main twice.
**Date:** 2026-12-18
**Axis:** Composition and failure direction. Independent, adversarial, read-only replacement reviewer. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — two P0 findings block.

---

## 0. Evidence base

Read checkpoint, README, VALIDATION, DRAFT, historical findings, State reports, remediation plan and changed sources. Survey help passed. Adapted historical script in memory. Lean accepted 465 Scope examples and 11 additional equations via stdin with warnings fatal.

## Problem, requirement provenance, and scope

The user requires open terms to compose through filling. README promises live binding checks and retained projection constraints. Local translator fixes suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite.

## 1. Findings

### [P0-27] Function-local imports escape collision checks

`resolution.py:332–341,428–431`. In `def fn(a__astichi_param_hole__): astichi_import(x); return x`, insert `def astichi_params(x): pass` and bind `x="renamed"`. Independent application matched assembly. Lean proved projected return 5 with `x=5` in both orders. Astichi read unbound `x__astichi_scoped_1`. Inserting `x=5` before the return likewise failed. Reject contributed collisions with local import sources. Regress both forms and distinct names.

### [P0-28] Function-body slices lose excluded binders

`resolution.py:401–428`, `projection.py:23–28`. Compile `astichi_import(x)` above `def fn(): astichi_hole(a); return x` with `function="fn"`. Fill `a` with `renamed=5`. Slice `root.body` using `start=-1` before or after binding `x="renamed"`. Both bypassed rejection. Lean proved 22 with `renamed=22`. Astichi’s slice read unbound `renamed__astichi_scoped_1`. Record the block’s suite after checking it. Regress both orders against whole-function projection.

## 2. Invariant analysis

Nested rows, prefilled suppliers and reverse renames passed. No persistence changes.

## 3. Risks and next action

Correct both local failures before acceptance.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-26 | Live binders | Both original collisions rejected | Closed witnesses |
| P2-9 | Drop defaults | `pass` removed `p` | Closed |
| P2-10 | Inspect keywords | Independent forwarding and both orders matched | Closed |

## Changed-range analysis

Shared IR, binder collection, projection, dispatch emission, fixtures and documentation changed within scope. Resolution remains centralized. Both failures are local recurrences. No new architectural cause identified.
