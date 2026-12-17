# Astichi Lean name resolution — CODE-AXIS REVIEW

**Review object:** `astichi-lean` at `1dcb9d62d8bb5e778506dcb2f47f9432f02b7819`, DRAFT `dev-docs/AstichiLeanResolution.md`.
**Baseline:** `2be969e2f9b673e70fa7a507c5ae9ea3f2068ab2`. Read checkout and Git diffs. Verified unchanged clean main twice.
**Date:** 2026-12-18
**Axis:** Code and Surface. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Three P0s and one P2 block.

---

## 0. Evidence base

Read checkpoint, survey help, README, VALIDATION, draft, prior Code reports and both plans. Traced `examples/resolution.py:29–477` and implementation below. Ran adapted historical witnesses, Scope and independent probes through `lean -DwarningAsError=true --stdin`.

## Problem, requirement provenance, and scope

The user requires independent terms to compose through fills. Four local discrepancies remain in `astichi-lean`. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-18] Projection discards resolved context

`fragment.py:326–331` defers substitution beyond `projection.py:26`. Close `directClause` with the fixture row and `x="renamed"`. Project `stage.root.body.branch.statements[-1].yes`, or slice the branch from 1. Both closed projections store `[23]`. The whole branch and materialized assignment store `[10]`. Preserve enclosing substitutions when selecting nodes. Regress both projections.

### [P0-19] Authored carrier reads collapse into explicit reads

`lower.py:64–65`, `fragment.py:148–167` bypass the spelling map for authored imports. In `check_overlap`, use clause `value=astichi_hole(b)+y` and leaf `astichi_pass(y,outer_bind=True)+1`. README’s `inScope` application stores 45. Astichi emits `renamed+1+x`, storing 34. Argument keywords `v=astichi_hole(b),w=y` likewise sum to 45 versus 34. Distinguish authored names from explicit reads and regress both carriers.

### [P0-20] Reverse sort rename misses specialization

`lower.py:459–481` recognizes only literal `sorted`. In `check_sorted`, replace authored `sorted` with `f` and bind `f="sorted"`. Independent application and five orders report `unbound sorted` on empty locals. Materialization returns `[]`. Dispatch on resolved spelling and regress both rename directions and observable lookup.

### [P2-18] Signature validation precedes substitution

`fragment.py:280–288,326–331` accepts `lambda x,renamed:x` in `ordinaryOuter`’s expression hole. All five orders close and Lean accepts duplicate `renamed` parameters. Materialized lowering raises `ValueError`. Validate resolved signatures after each edit and regress rejection per README:283–284.

## 2. Invariant analysis

All 342 Scope examples passed. Both checkout quick starts compiled in memory. Survey defaults and cleanup are documented.

## 3. Risks and next action

Correct and replay the four witnesses.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-12 | Literal alias | 22, deleted `x`, preserved `renamed` | Closed |
| P2-16 | Symbolic unpack | Standalone and both orders, correct slots | Closed |
| P0-13 | Parameter boundary | Literal spelling, default `[23]`, five orders | Closed |
| P0-14 | Wrapper scope | Both stages and five groupings `[10]` | Closed |
| P2-17 | Filter rejection | Both aliases and orders rejected | Closed |
| P0-15 | Whole branch | Both routes and orders `[10]` | Closed witness |

## Changed-range analysis

`54be537..1dcb9d6` changes carrier metadata, deferred emission, overlap checks, sort dispatch, fixtures and documentation within scope. Projection and signature regressions follow deferred substitution. Carrier and sort failures recur locally. **No new architectural root cause.**
