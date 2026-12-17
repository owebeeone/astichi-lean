# Astichi Lean nested names — STATE-AXIS REVIEW

**Review object:** `astichi-lean` at `e28f79abd253e4964a67a0493931359028322bd7`, DRAFT `dev-docs/AstichiLeanNestedNames.md`, 2026-12-18.
**Baseline:** `3d9363773b4bf892d06abe8093a955d3c34498ff`. Read checkout and Git diffs. Verified clean `main` and exact HEAD before and after.
**Date:** 2026-12-18
**Axis:** Composition, state and failure direction. Independent, adversarial, read-only replacement reviewer. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — one P0 blocks.

---

## 0. Evidence base

Read checkpoint, DRAFT, historical reproduction, State reviews 2–3, both focused State reports and remediation plans, README, VALIDATION, `src/astichi_lean/{fragment.py:50–183,296–309,lower.py:32–111,276–333,declarations.py:46–188,lean.py:234–250,309–388}`, `examples/{scope.py:8–387,Guard.lean:9–71}` and `tests/test_review.py:22–250`.

Survey help passed. Lean with warnings fatal accepted 121 definitions, Scope's 123 examples plus three concrete checks, Guard, Factory and the counterexample via stdin.

## Problem, requirement provenance, and scope

The user requires independently generated composables to compose as holes are filled. DRAFT lines 25–30 require matching bindings to preserve results. The original witnesses close, but an explicitly wired marker still loses an enclosing rename. Local binding resolution in `astichi-lean` suffices. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-11] Explicitly wired pass markers freeze intermediate spellings

`src/astichi_lean/lower.py:40–45,435–436` lowers `bound=True` to a string. `fragment.py:116–126` cannot subsequently resolve it.

Reuse P0-6's mixed middle, parent and environment. Make the leaf `astichi.compile("astichi_pass(y)+1").bind_identifier(y="x")`. Its public expression is `astichi_pass(x,bound=True)+1`. Bind the parent's `x="renamed"` identically in both systems. Astichi emits `return renamed+(renamed+1)`. Lean proved 45 there, versus 34 for open application, independent intermediate emission and all five completed orders. The directly serialized marker reproduced this too. No siblings, conflicting assignments or mismatched free arguments participate.

Preserve boundary references through enclosing substitution. Regress both serialized and API-bound leaves against materialization, requiring 45 throughout and rejecting 34.

## 2. Invariant analysis

Guard preserved pending state on rejection and completed active writes. Missing locals and equal integer identity stopped unsupported. Hardcoding one comparison read broke `plugIdentity`.

## 3. Risks and next action

No persistence boundary changed. Correct both capture paths and rerun the scope witnesses.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-5 | Carry ancestor | Open, intermediate, five orders and Astichi gave 24 | Closed |
| P0-6 | Preserve free names | Historical 11 and 34 rejected, 22 and 45 proved | Closed |
| P0-7 | Defer row capture | Five orders gave `[45,45]` | Closed |
| P0-8 | Retain payload imports | Both orders gave `[23,23]` | Closed |
| P0-9 | Rename row binders | Five orders gave `[[2,2],[3,3]]` | Closed |
| P0-10 | Preserve outer reads across exports | Five orders gave 45, standalone import read 9 | Closed |

## Changed-range analysis

Since `554a41f8d353446f8b6c2b43f32f4cbe277a25c2`, row identity, declaration and projection scopes, conflict diagnostics, exports, fixtures and documentation changed. P0-11 extends the existing premature name-resolution defect to serialized bindings. No new architectural root cause identified.
