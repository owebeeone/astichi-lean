# Astichi Lean name resolution — CODE-AXIS REVIEW

**Review object:** `astichi-lean` at `7c89696b1414e6162e1fe84b27003059d5a8bdc5`, DRAFT `dev-docs/AstichiLeanResolution.md`.
**Baseline:** `2be969e2f9b673e70fa7a507c5ae9ea3f2068ab2`. Read checkout and Git diffs. Verified unchanged clean HEAD twice.
**Date:** 2026-12-18
**Axis:** Code and Surface. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — One P0 and two P2s block.

---

## 0. Evidence base

Read checkpoint, README, survey help, VALIDATION, draft, historical findings, Code reviews and three plans. Ran adapted historical witnesses, `examples/resolution.py:36–576` through Scope and separate probes with `lean -DwarningAsError=true --stdin`.

## Problem, requirement provenance, and scope

The user requires independently emitted terms to compose through fills. Local lowering and projection corrections suffice within `astichi-lean`. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-21] Explicit callees bypass resolved sort dispatch

`lower.py:467–489` requires `ast.Name`. In `check_sorted` bind `f="sorted"` and use `astichi_pass(f,outer_bind=True)([],key=lambda v:v.rank)`. Lean proved independent application and all five orders report `unbound sorted` on empty locals. Materialization returns `[]`. Recognize lowered local references and regress both `outer_bind=True` and `bound=True` under README:336–342.

### [P2-19] Projection loses suppliers for future fills

`projection.py:16–19` clears enclosing declarations. Fill `resolutionHost` bound to `"renamed"` with `return astichi_hole(b)`. Project `stage.root.body.statements[1].inserted[0].body`, then fill `b` with `astichi_pass(x)+1`. An `ImportedName("x")` remains. Filling first closes and matches Astichi’s `renamed+1`. Preserve outer suppliers separately from ordinary substitutions and regress both orders per README:137–138,258–260.

### [P2-20] Keyed calls bypass shadowing rejection

`lower.py:480–489` skips `declarations.child_scope`. Bind `x="renamed"` in `astichi_import(x)` followed by `return f([],key=lambda x:x.rank)`. Emission succeeds despite README:156–160. Astichi reads `renamed__astichi_scoped_1` where Lean reads `renamed`. Apply the ordinary lambda conflict check and regress rejection alongside a distinct binder.

## 2. Invariant analysis

All 363 Scope examples and both checkout quick starts passed. Survey defaults and cleanup are documented.

## 3. Risks and next action

Withhold acceptance and return these findings for operator disposition.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-12 | Literal alias | 22, deleted `x`, preserved `renamed` | Closed |
| P2-16 | Symbolic unpack | Standalone and both orders, correct slots | Closed |
| P0-13 | Parameter boundary | Literal spelling, default `[23]`, five orders | Closed |
| P0-14 | Wrapper scope | Both carriers and groupings `[10]` | Closed |
| P2-17 | Filter rejection | Both aliases and orders rejected | Closed |
| P0-15 | Branch projection | Both routes `[10]` | Closed |
| P0-18 | Subtree context | Assignment and slice `[10]` | Closed witness |
| P0-19 | Authored names | Both carriers `[23]` and 34 | Closed |
| P0-20 | Reverse dispatch | Bare `f`, five orders `[]` | Closed witness |
| P2-18 | Signature validation | Five duplicate rejections, distinct accepted | Closed |

## Changed-range analysis

`1dcb9d6..7c89696` changes projection, carrier lowering, keyed dispatch, validation, fixtures and documentation within scope. All findings are local. **No new architectural root cause.**
