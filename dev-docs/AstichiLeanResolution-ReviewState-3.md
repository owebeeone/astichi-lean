# Astichi Lean name resolution — STATE-AXIS REVIEW

**Review object:** `astichi-lean` at `7c89696b1414e6162e1fe84b27003059d5a8bdc5`, DRAFT `dev-docs/AstichiLeanResolution.md`.
**Baseline:** `2be969e2f9b673e70fa7a507c5ae9ea3f2068ab2`. Read checkout and Git diffs. Verified clean status and HEAD twice.
**Date:** 2026-12-18
**Axis:** Composition and failure direction. Independent, adversarial, read-only replacement reviewer. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — one P0 and one P2 block.

---

## 0. Evidence base

Read checkpoint, DRAFT, README, VALIDATION, historical findings, State reports, remediation plan, `examples/{scope.py:1–491,resolution.py:1–576}` and implementation below. Survey help passed. Adapted historical witnesses in memory. Lean accepted Scope’s 363 examples and both reproductions via stdin with warnings fatal.

## Problem, requirement provenance, and scope

The user requires open terms to compose through filling. README promises resolved sorting and retained projection declarations. Both failures admit local corrections in `astichi-lean`. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-20] Explicit callee references bypass resolved sorting

`lower.py:467–497` recognizes only bare names. In `resolution.py:461–501` replace reverseSort’s leaf with `astichi_pass(ordering,outer_bind=True)([],key=lambda v:v.rank)`. Astichi emits `sorted`. Lean proved `[]` there versus `unbound sorted` independently, prefilled and across five orders. With `trackingSort.invokeNamed` returning `[]`, only composition recorded `seen="sorted"`. Dispatch on lowered local references. Regress both states.

### [P2-8] Projection drops suppliers for future fills

`projection.py:16–19` clears inherited imports. Bind resolutionHost’s `x="renamed"`, insert `if True:return astichi_hole(b)`, project its `yes` block, then fill `b` with `astichi_pass(x)+1`. `ImportedName("x")` remains open. Filling before projection closes and agrees with Astichi’s 23. Retain suppliers separately from ordinary-name substitution. Regress both orders.

## 2. Invariant analysis

Lean rejected historical marker/simple equality. Duplicate lambda parameters failed across five orders.

## 3. Risks and next action

No persistence changes. Keep this revision unaccepted.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-12 | Separate rows | Five orders `[10]` versus `[23]` | Closed |
| P2-7 | Class suppliers | Both headers closed across five orders | Closed |
| P0-13 | Scoped wrappers | Both stages and five groupings `[10]` | Closed |
| P0-14 | Direct carriers | Both carriers, six orders `[10]` | Closed |
| P0-15 | Reject replaceable filters | Both aliases rejected | Closed |
| P0-16 | Split spellings | Both `[23]`, 24 ambiguous assemblies rejected | Closed |
| P0-17 | Preserve callee | Lookup failure and recorded success matched | Closed |
| P0-18 | Authored rows | Both `[23]`, paired reads 34 | Closed |
| P0-19 | Reverse sorting | Five orders `[]`, no lookup | Closed witness |

## Changed-range analysis

Since `1dcb9d6..7c89696`, carrier mapping, sort dispatch, projection, validation, fixtures and documentation changed within scope. Both findings recur within existing local causes. No new architectural cause identified.
