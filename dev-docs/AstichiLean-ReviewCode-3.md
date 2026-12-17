# Astichi Lean — CODE-AXIS REVIEW

**Review object:** Local corrections and controlling drafts `README.md`, `VALIDATION.md` at `804deb8e76e2f9f9186a695d108445329b83aaf9`.
**Baseline:** `astichi-lean` at `1a1fe15bbe254a17cb573fd5aaa29dab6199b6b2`. Read corrected sources and Git diff. HEAD and clean status verified before and after.
**Date:** 2026-12-18
**Axis:** Code and Surface. Continuing reviewer, independent, adversarial and read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — One P0 blocks. I pre-commit to GO on a revision resolving P0-8 as specified.

---

## 0. Evidence base

Read survey help first, both draft changes, remediation plan 3, prior Code review, changed generator, graph and test sources. All 24 non-writing tests passed. Lean accepted 121 definitions, scope and the byte-identical regenerated cycle module. All 1,062 Python comparisons agreed. Replayed six added graph faults through stdin.

## Problem, requirement provenance, and scope

The user requires independently generated terms to compose as holes are filled. The remaining violation is local to the emitter. Only `astichi-lean` needs correction. Astichi, YIDL and Lifecycle remain reference-only. No additional prerequisite emerged.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-7 | Preserve child outer reads | Both orders and open application matched Astichi | Closed |
| P2-9 | Scope locals | Missing names and both stray key reads failed proof | Closed |
| P2-10 | Separate slices | Null index and zero step failed proof | Closed |
| P2-11 | Reserve keyword | Direct and late collisions rejected | Closed |
| P2-12 | Expand forwarding | Valid and invalid arities passed | Closed |

Earlier closures stand.

## Changed-range analysis

Changes follow the local dispositions. P0-8 is a localized recurrence of outer-name freezing in the new emission pass. **No new architectural root cause** identified.

## 1. Findings

### [P0-8] Nested emission discards an explicitly supplied outer name

`src/astichi_lean/lean.py:328–335`. Fill `astichi_import(x,outer_bind=True)` followed by `astichi_hole(body)` with `return astichi_pass(x,outer_bind=True)`. The assembled definition still accepts `_outer_x` but reads literal `"x"`. With `x=11` and `renamed=22`, Lean proved by `rfl` that matching open application returns 22 and filled application returns 11. Astichi materializes `return renamed`.

Preserve explicit outer parameters through nested parts. Regress this equality and independently emit the intermediate `middle.fill("b",inner)` from `examples/scope.py:113–137`, which likewise freezes `"x"` and returns 13 instead of 24.

## 2. Invariant analysis

The generated driver and callback still refine the reference traversal under standard axioms. Closed finite graphs receive exact acyclicity classification, a cycle witness or duplicate-free prerequisite-first order. Resolver correctness, diagnostic rendering and Python correspondence remain trusted.

## 3. Risks and next action

Correct nested parameter emission and rerun both composition witnesses alongside the existing controls.
