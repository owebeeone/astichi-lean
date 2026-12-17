# Astichi Lean single name resolution phase — CODE-AXIS REVIEW

**Review object:** `astichi-lean` at `30e664fcdf3a75de4aa84d299860dc77c1ed9837`, DRAFT `dev-docs/AstichiLeanNamePhase.md`.
**Baseline:** `1fc4fdc046bbd35adc33d3fa7d046aacf28c1971`. Read checkout and Git diff. Verified clean unchanged HEAD twice.
**Date:** 2026-12-18
**Axis:** Code and Surface. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — One P2 blocks.

---

## 0. Evidence base

Read checkpoint, survey help, public documentation, draft, Code-2 and RemPlan-3. Ran 16 focused tests, all 475 Scope examples and independent Astichi comparisons through `lean -DwarningAsError=true --stdin`.

## Problem, requirement provenance, and scope

The user requires independently generated composables to compose through fills. README:130–138 specifies imported writes and function-local suppliers. Local translator corrections suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P2-25] Local collision checks disregard an inserted writer’s import

`binders.py:23–39` collects authored targets. `resolution.py:339–350` compares them against local import sources before resolving the inserted writer.

Compile `def fn():` containing `astichi_import(x)`, `astichi_hole(a)` and `return astichi_hole(b)`. Bind `x="renamed"`. Supply `astichi_import(x,outer_bind=True)` followed by `x=1` at `a`, and `astichi_pass(x,outer_bind=True)+1` at `b`.

Both binding orders reject the whole function and named body as shadowed. Astichi emits `renamed=1` then `return renamed+1`. Lean proved independent application equals materialization for every machine and returns 2 on `basic`.

Compare the contributed target’s effective spelling. Regress both orders alongside rejection of an unimported `x=1`.

## 2. Invariant analysis

One resolver remains. Both prior counterexamples now reject. Distinct enclosing renames agree with materialization. Survey defaults remain documented.

## 3. Risks and next action

Withhold acceptance and record the remaining regression for operator disposition.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-25 | Preserve excluded binders | Both orders and repeated slices reject | Closed |
| P0-26 | Check standalone spellings | Assignment and parameter reject, distinct rename passes | Closed |
| P3-3 | Separate follow-up | Six nestings emit 1,337,973 characters | Open, nonblocking |

## Changed-range analysis

`1fc4fdc..30e664f` changes resolver checks, projection, fixtures and documentation within scope. P2-25 is a local regression in contributed-binder checking. **No new architectural root cause.**
