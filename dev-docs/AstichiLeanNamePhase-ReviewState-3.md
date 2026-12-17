# Astichi Lean name phase — STATE-AXIS REVIEW

**Review object:** `astichi-lean@30e664fcdf3a75de4aa84d299860dc77c1ed9837`, DRAFT `dev-docs/AstichiLeanNamePhase.md`.
**Baseline:** `1fc4fdc046bbd35adc33d3fa7d046aacf28c1971`. Read checkout and Git diff. Verified clean main twice.
**Date:** 2026-12-18
**Axis:** Composition and failure direction. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — one P0 and one P2 block.

---

## 0. Evidence base

Read checkpoint, DRAFT, README, VALIDATION, State-2, remediation plan and changed sources. Survey help passed. Lean accepted 475 Scope examples and additional Astichi comparisons via stdin with warnings fatal.

## Problem, requirement provenance, and scope

The user requires independent terms to compose through filling. README promises live collision checks and explicit suppliers. Local resolver corrections suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite.

## 1. Findings

### [P0-29] Local checks overlook capture of the effective spelling

`resolution.py:339–350`. In `def fn(): astichi_import(x); astichi_hole(a); return renamed`, bind `x="renamed"` and insert `renamed=5` followed by `z=astichi_pass(x,outer_bind=True)`. Astichi writes `renamed__astichi_scoped_1`. With `renamed=22`, Lean proved the materialized body returns and stores 22 in `z`. Independent and filled bodies return and store 5. Detect collisions involving authored reads of the destination. Regress both orders and projections.

### [P2-11] Contributed targets are checked before substitution

`binders.py:23–25,38–41`, `resolution.py:348`. Change the host return to `x`. Insert `astichi_import(x,outer_bind=True)` followed by `x=5`. Astichi writes `renamed` and reads `x`. Lean proved independent application equals materialization for every machine. Both fill orders incorrectly reject shadowing. Check resolved contribution targets. Regress assignment and loop variants alongside P0-27.

## 2. Invariant analysis

Repeated slices retained excluded binders. Distinct-name controls matched materialization. No persistence changes.

## 3. Risks and next action

Withhold acceptance and record both remaining failures.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-27 | Check local sources | Both original collisions rejected in both orders | Closed |
| P0-28 | Preserve checked suite | Named and node slices rejected through reprojection | Closed |

## Changed-range analysis

Resolver, projection, fixtures and documentation changed within scope. Resolution remains centralized. Both findings are local collision-check defects. No new architectural cause identified.
