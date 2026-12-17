# Astichi Lean — CODE-AXIS REVIEW

**Review object:** Corrected package and controlling drafts `README.md`, `VALIDATION.md` at `1a1fe15bbe254a17cb573fd5aaa29dab6199b6b2`.
**Baseline:** `astichi-lean` at `ec5ff9aa84f6f2ef96bfe5a9b35f4256441bf68b`. Read corrected sources directly and inspected the Git diff. HEAD and clean status verified before and after.
**Date:** 2026-12-18
**Axis:** Code and Surface. Replacement reviewer following shared interface changes. Independent, adversarial, read-only. Nothing here relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — One P0 and four P2 findings block.

---

## 0. Evidence base

Read `examples/survey.py --help` first, both drafts, both prior Code reviews, remediation plan 2, all generator sources and tests, `examples/graph/Proof.lean:1–485`, `Graph.lean:1–273`, projection and integration clients. Ran 23 tests excluding four disk-writing tests. All passed.

Lean accepted `dist/Cycle.lean`, its byte-identical regeneration, 121 definitions, scope, guard, factory and renamed graph modules. All 1,062 Python comparisons agreed. Additional probes used Lean stdin with warnings fatal.

## Problem, requirement provenance, and scope

The user requires generic open composition, complete resource translation and an arbitrary-graph proof. The counterexamples concern composition, documented call contracts and the trusted graph interpretation. Local corrections suffice. Only `astichi-lean` is editable by the owner. Astichi, YIDL, Lifecycle and earlier experiments remain reference-only. No dependency change or full Python formalization is necessary.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-1 | Row machine | Both offsets and outer values passed | Closed |
| P0-2 | Declaration scope | Both orders matched Astichi | Closed |
| P0-3 | Free imports | Both reads returned 22 | Closed |
| P2-1 | Separate cursors | Root-as-child failed `childBinding` | Closed |
| P2-2 | Separate symbols | `'here'` failed `entry` | Closed |
| P2-3 | Preserve unpacking | Singleton, scalar and arity passed | Closed |
| P2-4 | Last binding | Repeated target returned 2 | Closed |
| P2-5 | Scalar path | Diagnostic included `body / insert:1:1` | Closed |
| P2-6 | Exclusive output | Traced exclusive creation after checks | Closed |
| P3-1 | Defaults and cleanup | Help and README cover defaults, install and removal | Closed |
| P0-4 | Predicate operand | Open, filled and materialized agree after one test | Closed |
| P0-5 | Outer parameter | Matching names returned 22 | Closed |
| P0-6 | Row precedence | Both insertion orders matched materialization | Closed |
| P2-7 | Unavailable roots | Loop and comprehension failed `one` | Closed |
| P2-8 | Argument port | Single argument matched materialization | Closed |
| P3-2 | Shared continuations | Fourteen guards stayed below 5,000 characters | Closed |

## Changed-range analysis

Operand, outer-name, row, sort and graph changes follow the dispositions. P0-7 and P2-11–12 expose localized edge cases in those changes. P2-9–10 expose remaining machine interpretation gaps. **No new architectural root cause** identified.

## 1. Findings

### [P0-7] Child-owned comprehensions capture explicit outer references

`src/astichi_lean/fragment.py:72–87`. Fill the block following `astichi_import(x)` with `return [astichi_pass(x,outer_bind=True) for x in [1,2]]`. Bind `x="other"`. Astichi emits `[other for x in [1,2]]`. Lean proved the matching open application returns `[7,7]` with `other=7`, while both filling orders return `[1,2]`. Preserve explicit references across the child's own binders. Regress this case alongside P0-6.

### [P2-9] Graph lookup fabricates unbound locals

`examples/graph/Proof.lean:69–77,129–136`. Replace the `names` assignment with `pass`. Every theorem passes while Python self-loop case 4 raises `NameError` before reporting. Inserting `field_order[item]` before stack insertion likewise passes despite case 2 raising `NameError`. Limit symbolic bindings to initialized locals and their actual scopes. Require both mutations to fail.

### [P2-10] Slice and ordinary null indices alias

`examples/graph/Proof.lean:128,143`. Insert `path[None]` after stack insertion. All theorems pass while Python case 2 raises `TypeError`. A zero-step slice similarly passes despite `ValueError`. Distinguish valid slices from null indices and reject invalid steps. Regress both mutations.

### [P2-11] Sort specialization drops the authored keyword

`src/astichi_lean/lower.py:454–461`. Filling the documented keyed sort with `astichi_funcargs(xs,key=k)` reports closed. Astichi rejects the duplicate. Preserve `key` for collision checks required by `README.md:98–102`. Test direct and late-bound collisions.

### [P2-12] Forwarded variadic sorts cannot emit

`src/astichi_lean/lower.py:455–461`, `lean.py:265–272`. `def f(*xs): return sorted(*xs,key=lambda v:v.rank)` reports closed but emission raises `Unsupported: no interpretation for Spread`, violating `README.md:233–237`. Handle forwarding through the existing expansion route and check emission and single-input behavior.

## 2. Invariant analysis

`refinement` and `driverRefinement` connect the actual generated callback and driver to traversal. `correct`, `accepts`, `rejects` and `ordered` establish acyclicity equivalence, a cycle vertex on rejection, and complete duplicate-free prerequisite-first ordering for every finite closed input. Only standard axioms appeared.

This establishes the model theorem. `fromRecords` assumes a closed resolver result. Neither proof executes the complete `operation`. Translation, helper interpretation and Python correspondence remain trusted. P2-9–10 demonstrate gaps in that trust boundary.

## 3. Risks and next action

Correct the five localized defects and rerun the original and new witnesses. The surviving mutations demonstrate false positives in the proof client without establishing a defect in the original Lifecycle traversal.
