# Astichi Lean name phase — STATE-AXIS REVIEW

**Review object:** `astichi-lean@2b5a1ff8a66f8886e67677e90aab5d0eb142cf8d`, DRAFT `dev-docs/AstichiLeanNamePhase.md`.
**Baseline:** `0cf4b21e1f98f10aa3afd1c3606c94a2331060c4`. Read checkout and Git diff. Verified clean HEAD twice.
**Date:** 2026-12-18
**Axis:** Composition and failure direction. Independent, adversarial, read-only replacement reviewer. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — one P0 and two P2 findings block.

---

## 0. Evidence base

Read checkpoint, DRAFT, README, VALIDATION, historical findings, State-3, preceding State report, remediation plan and changed sources. Survey help passed. Adapted historical script in memory. Lean accepted 456 Scope examples and counterexamples via stdin with warnings fatal.

## Problem, requirement provenance, and scope

The user requires open terms to compose through filling. README promises binding checks, fallback replacement and independent application. Local translator fixes suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite.

## 1. Findings

### [P0-26] Shadow checks omit inserted binders

`resolution.py:373–379`. Under `astichi_import(x)`, fill `def fn(a__astichi_param_hole__): return x` with `def astichi_params(renamed):pass`. Bind `x="renamed"`. Lean proved projected return 22 with `renamed=22`. Astichi read unbound `renamed__astichi_scoped_1`. Inserting `renamed=5` before `return x` likewise falsely proved 5. Include contributed binders in checks and projection. Regress both orders.

### [P2-9] Discarded defaults retain identifier ports

`declarations.py:53–62`, `resolution.py:409–427`. Inside `def fn()`, replace `with astichi_hole(a) as astichi_fallback: p__astichi_arg__=5` with `pass`. Astichi removes `p`. Lean still requires it. Drop inactive binder facts and assert closure.

### [P2-10] Opaque-key inspection renders positional spreads

`lean.py:286–288`. `def test(*args): return f__astichi_arg__(*args, **astichi_hole(a))` raises `no interpretation for Spread` independently, even after empty insertion. Binding `f="g"` succeeds. Inspect only keywords and regress open application against materialization.

## 2. Invariant analysis

Nested rows and reverse renames passed. No persistence changes.

## 3. Risks and next action

Correct these local failures before acceptance.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-21 | Resolve binders | Both orders rejected | Closed |
| P0-22 | Replay constraints | Both projections rejected | Closed |
| P0-23 | Expand lanes | Independent and both orders returned `[]` | Closed |
| P0-24 | Compare receivers | `"v"` returned `[]` | Closed |
| P0-25 | Resolve attributes | `"rank"` returned `[]` | Closed |

## Changed-range analysis

Shared IR, projection, dispatch, emission, fixtures and documentation changed within scope. Resolution remains centralized. No new architectural cause identified.
