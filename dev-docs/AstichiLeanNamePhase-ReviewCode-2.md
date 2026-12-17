# Astichi Lean single name resolution phase — CODE-AXIS REVIEW

**Review object:** `astichi-lean` at `1fc4fdc046bbd35adc33d3fa7d046aacf28c1971`, DRAFT `dev-docs/AstichiLeanNamePhase.md`.
**Baseline:** `2b5a1ff8a66f8886e67677e90aab5d0eb142cf8d`. Read checkout and Git diff. Verified clean unchanged HEAD twice.
**Date:** 2026-12-18
**Axis:** Code and Surface. Independent, adversarial, read-only replacement reviewer. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Two P0 findings block.

---

## 0. Evidence base

Read checkpoint, survey help, README, VALIDATION, draft, historical findings, Code-3, prior Code and RemPlan-2. Ran adapted witnesses, `tests/test_review.py:19–229`, all 465 Scope examples and independent Astichi comparisons through `lean -DwarningAsError=true --stdin`.

## Problem, requirement provenance, and scope

The user requires composition through fills. README:114–116,156–160,185–196 covers projections, shadowing and serialized bindings. Local translator corrections suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-25] Function-body slices lose live constraints

`resolution.py:401–428` records the block site before checking its scope. Compile `astichi_import(x)` followed by `def fn():` containing `astichi_hole(a)` then `return x`, with `function="fn"`. Fill `a` with `renamed=1`. Bind `x="renamed"` before or after `project(f,f.root.body,start=-1)`. Lean proved both slices return 22 where materialization reports `unbound renamed__astichi_scoped_1`. Record the checked suite and regress rejection in both orders.

### [P0-26] Serialized suppliers evade contributed-binder checks

`resolution.py:332–340` compares `OuterName` objects with strings. Bind the same host through Astichi before compiling its public tree. Fill the assignment and project the function body. The closed model applied to `"renamed"` returns 1 versus the same unbound materialized read. `bind_identifier` reports no such hole. Check standalone outer spellings and regress assignments and parameters alongside a distinct enclosing rename.

## 2. Invariant analysis

One resolver runs per assembly. Both checkout examples passed. Survey defaults and cleanup are documented.

## 3. Risks and next action

Withhold acceptance pending local correction.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-24 | Live binders | Original collisions rejected, discarded `z` absent | Closed witness |
| P2-24 | Keyword isolation | Open and filled forwarding equal materialization | Closed |
| P3-3 | Separate follow-up | Six nestings emit 1,337,973 characters | Open, nonblocking |

## Changed-range analysis

`2b5a1ff..1fc4fdc` changes suite collection, IR, projection, forwarding, fixtures and documentation within scope. Both findings are local binder-check variants. **No new architectural root cause.**
