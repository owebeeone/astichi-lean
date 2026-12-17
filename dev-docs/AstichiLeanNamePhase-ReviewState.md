# Astichi Lean name phase — STATE-AXIS REVIEW

**Review object:** `astichi-lean@0cf4b21e1f98f10aa3afd1c3606c94a2331060c4`, DRAFT `dev-docs/AstichiLeanNamePhase.md`.
**Baseline:** `0e28a4c0c4f31c4d3d2009980a4e7da755d9f811`. Read checkout and Git diff. Verified clean HEAD twice.
**Date:** 2026-12-18
**Axis:** Composition and failure direction. Independent, adversarial, read-only replacement reviewer. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — five P0 findings block.

---

## 0. Evidence base

Read checkpoint, DRAFT, historical findings and State-3, README, VALIDATION, `examples/resolution.py:1–636` and changed sources. Survey help passed. Lean accepted all 425 Scope examples and in-memory counterexamples via stdin with warnings fatal.

## Problem, requirement provenance, and scope

The user requires independent terms to compose through filling. README:192–197,343–354 requires binder checks and resolved sorting. Local translator corrections suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisites.

## 1. Findings

### [P0-21] Shadow checking misses bound parameters

`declarations.py:46–64`, `resolution.py:300–318`. With `astichi_import(x)`, bind `x=p="renamed"` in `return sorted([value],key=lambda p__astichi_arg__:x.rank)`. Lean proved singleton success with rank 7. Materialized Python raised `NameError` reading `renamed__astichi_scoped_1`. Validate resolved binders and regress rejection in both orders.

### [P0-22] Projection drops binder constraints

`projection.py:20–37`. Project `def fn(renamed): return x` beneath `astichi_import(x)` before binding `x="renamed"`. Lean proved 22 with only `renamed=22`. Astichi’s scoped read was unbound. Replay enclosing binder facts and regress rejection before and after binding.

### [P0-23] Dispatch counts unexpanded arguments

`resolution.py:65–74`. Rename imported `f` to `sorted` in `f([],key=lambda v:v.rank,**astichi_hole(a))`. Fill `astichi_funcargs()`. Independent and both assembled orders proved `unbound sorted` versus materialized `[]`. Dispatch on effective arguments and regress empty positional and keyword contributions.

### [P0-24] Receiver equality freezes before binding

`resolution.py:87–90`. Applying `sorted([],key=lambda v:astichi_pass(x).rank)` independently with `"v"` proved `unbound sorted`. Binding and materialization returned `[]`. Compare supplied spellings dynamically and regress both outcomes.

### [P0-25] Attribute recognition requires literal IR

`resolution.py:84–86`. Replace that receiver expression with `v.astichi_ref(external=k)`. Supplying `"rank"` independently and through `.bind` proved `unbound sorted` versus materialized `[]`. Resolve attribute strings and regress both paths.

## 2. Invariant analysis

Nested rows, transparent wrappers and reverse renames passed. No persistence changes.

## 3. Risks and next action

Correct these local failures before acceptance.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-20 | Resolved callee | Both markers, independent, prefilled and five orders returned `[]` without lookup | Closed |
| P2-8 | Replay suppliers | Both projections and fill orders returned 23, ordinary reads 12 | Closed |

## Changed-range analysis

`0e28a4c..0cf4b21` consolidates resolution, projection, validation and dispatch with corresponding fixtures and documentation. All findings concern local validation or dispatch. No new architectural cause identified.
