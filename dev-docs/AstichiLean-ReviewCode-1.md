# Astichi Lean — CODE-AXIS REVIEW

**Review object:** Corrected package and controlling drafts `README.md`, `VALIDATION.md` at `ec5ff9aa84f6f2ef96bfe5a9b35f4256441bf68b`.
**Baseline:** `astichi-lean` at `4eda8b5d00ff8a3f27d643384da1a453c0ab07d5`. Read corrected files directly and inspected the Git diff. HEAD and clean status verified before and after.
**Date:** 2026-12-18
**Axis:** Code and Surface. Replacement reviewer following shared interface changes. Independent, adversarial, read-only. Nothing here relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Three P0 and two P2 findings block. One P3 remains.

---

## 0. Evidence base

Read `examples/survey.py --help` first, both drafts, the prior Code review and remediation plan, all generator sources and tests, `examples/graph/Proof.lean:1–483`, `Graph.lean:1–273` and supporting examples. Ran 22 tests excluding four disk-writing tests. All passed. Lean accepted `dist/Cycle.lean`, its byte-identical regeneration, 121 definitions, scope, factory, guard and renamed graph modules. All 1,062 Python comparisons agreed. Additional probes used Lean stdin.

## Problem, requirement provenance, and scope

The user requires independently generated open terms to compose correctly, 121 translations and a meaningful closed-graph proof. The counterexamples below violate those obligations. Local generator and proof-client corrections suffice. No infrastructure, dependency or Python formalization prerequisite emerged. Only `astichi-lean` is editable by the owner. Astichi, YIDL, Lifecycle and earlier experiments remain reference-only.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-1 | Row machine | Both offsets and distinct outer values passed | Closed |
| P0-2 | Declaration scope | Both binding orders matched materialization | Closed |
| P0-3 | Free imports | Nested and outer reads returned 22 | Closed |
| P2-1 | Separate cursors | Root-as-child failed `childBinding` | Closed |
| P2-2 | Separate symbols | Literal `'here'` failed `entry` | Closed |
| P2-3 | Preserve unpacking | Singleton, scalar and wrong arity passed | Closed |
| P2-4 | Last binding | Repeated target produced 2 | Closed |
| P2-5 | Scalar path | Diagnostic included `body / insert:1:1` | Closed |
| P2-6 | Exclusive output | Traced `open("x")` after checks, including aliases | Closed |
| P3-1 | Defaults and cleanup | Help and README cover flags, install, uninstall and removal | Closed |

## Changed-range analysis

Changes address the planned scopes, control flow, provenance, proof interpretations, output safety and evidence. P0-4 and P0-5 are **new architectural root causes** concerning the information carried by independently generated terms. P0-6 and the remaining findings are localized.

## 1. Findings

### [P0-4] Open condition parameters lose short-circuit context

`src/astichi_lean/lean.py:147–161,269–274,339`. Fill `if astichi_hole(body): return 7` followed by `return 8` with `astichi_pass(x,outer_bind=True) or False`. A machine whose first truth test succeeds and subsequent tests fail yielded Lean `rfl` proofs of open application returning 8 after two tests and filled/materialized code returning 7 after one. Represent predicate evaluation explicitly and regress all three forms with stateful truth.

### [P0-5] Outer references become constants before composition

`src/astichi_lean/lean.py:235–240,351–356`, `fragment.py:70–80`. For `astichi_import(x)` followed by `astichi_hole(body)`, the child `return astichi_pass(x,outer_bind=True)` has no parameters for its name. Binding `x="other"` gave open application 11 and filled/materialized execution 22 by `rfl`. Carry the enclosing binding into the child term. Regress this exact equality with distinct locals.

### [P0-6] Insertion ignores comprehension shadowing

`src/astichi_lean/fragment.py:90–113`, `lower.py:318–327`. Import `x`, bind it to `other`, then fill `[astichi_hole(body) for x in [1,2]]` with `astichi_pass(x,outer_bind=True)+0`. With `other=7`, both assembly orders gave `[7,7]`. Open application and Astichi materialization gave `[1,2]`. Mask enclosing imports under row binders and regress both orders.

### [P2-7] Callback receives a fictitious empty root collection

`examples/graph/Proof.lean:64,154–158,239–247`. Before `visiting.add(field_id)` insert

```python
if not cycle_found:
    for field in factory_fields:
        visited.add(field_id)
```

All Lean theorems still passed. Python self-loop case 4 changed from `cycle 0` to `[0]`. The callback machine silently erases this loop. Supply actual roots or reject unavailable root reads. Require this mutation to fail refinement.

### [P2-8] Sort specialization changes the hole contract

`src/astichi_lean/lower.py:442–455`. `sorted(astichi_hole(body),key=lambda v:v.rank)` exposes an expression hole and rejects compiled `astichi_funcargs(xs)`. Astichi accepts it under the call contract in `README.md:94`. Preserve argument ports before specialization and regress this assembly.

### [P3-2] Branch emission duplicates continuations exponentially

`src/astichi_lean/lean.py:147–159`. Fourteen nested `if x or y:` guards around `return 1` expanded 267 characters into 2,244,607. Share continuations with Lean bindings and test growth across depths.

## 2. Invariant analysis

`refinement` and `driverRefinement` establish equality of the generated callback and driver under the supplied machine with the reference traversal. `correct`, `accepts`, `rejects` and `ordered` establish acyclicity equivalence, a cycle vertex on rejection, and complete duplicate-free prerequisite-first ordering on success for arbitrary finite closed inputs. Only standard axioms appeared. Resolver correctness, full `operation` execution and Python correspondence remain trusted. P2-7 exposes a client interpretation gap and leaves the mathematical theorem intact.

## 3. Risks and next action

Finite comparisons detected the new graph mutation despite successful Lean verification. Correct the five blockers locally and rerun the counterexamples alongside the existing evidence suite.
