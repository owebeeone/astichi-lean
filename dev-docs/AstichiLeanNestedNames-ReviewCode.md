# Nested name composition — CODE-AXIS REVIEW

**Review object:** `astichi-lean` at `924ed141398d51b33dbe6765f19fafd8804457a4`, DRAFT `dev-docs/AstichiLeanNestedNames.md`.
**Baseline:** `3d9363773b4bf892d06abe8093a955d3c34498ff`. Read Git diff and checkout. Verified clean `main` and unchanged HEAD before and after.
**Date:** 2026-12-18
**Axis:** Code and Surface. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — One P0 blocks. I pre-commit to GO on a revision resolving P0-9 as specified.

---

## 0. Evidence base

Read `dev-docs/CurrentProgramCheckpoint.md`, README, survey help, VALIDATION, controlling draft, historical reproduction and prior Code review. Traced `src/astichi_lean/fragment.py:54–152`, `lower.py:310–425`, `lean.py:321–386`, Guard and Scope. Lean with warnings as errors accepted 121 definitions, Guard, Factory, Scope and `tests/test_review.py:85–226` through stdin.

## Problem, requirement provenance, and scope

The user requires independently generated terms to compose as holes are filled. Removing literal substitution fixes the reported frozen reads. P0-9 defeats the same requirement during insertion. A local `astichi-lean` scope correction suffices. Astichi, YIDL and Lifecycle supplied reference inputs only. No dependency or infrastructure prerequisite emerged.

## 1. Findings

### [P0-9] Entering a payload comprehension discards its imported names

`src/astichi_lean/fragment.py:132–139` inherits only `Block` statements, dropping `Arguments.imports`. This violates README lines 130–137 and 161–177. Reproduce with `F = compile_fragment`:

```python
H = F("return [f(**astichi_hole(args)) for x in [1,2]]")
M = F("astichi_funcargs(v=[astichi_hole(b) for y in [1]], "
      "__astichi_ph_0__=astichi_import(x))").bind_identifier(x="renamed")
L = "astichi_pass(x,outer_bind=True)+1"
A = H.fill("args", M.fill("b", L))
B = H.fill("args", M).fill("b", L)
```

Both are closed. Astichi materializes `renamed + 1`. With `renamed=22` and `f` returning keyword `v`, Lean proved A returns `[[23],[23]]` and B returns `[[2],[3]]`. B captured host `x`. Independent application with `"renamed"` equalled the materialized model for every machine.

Preserve payload imports before overlaying row locals. Regress both orders against Astichi and independent application. Check that the bound intermediate needs no extra `_outer_x`.

## 2. Invariant analysis

Lean rejected historical 11, 13 and 34. Distinct-name and row-shadowing controls passed.

### Surface

Survey help states defaults. README documents signature migration, installation, removal and output cleanup. Both checkout-only quick starts passed in memory. Exiting left no artifacts.

## 3. Risks and next action

Correct P0-9 and rerun the composition comparisons.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-8 | Preserve free parameters | Explicit import 22, leaf-only middle 24, shared reads 45 | Closed |

## Changed-range analysis

Nine files change emission, consumers, tests and documentation. P0-9 is a local omission in existing scope propagation exposed by combining supported fixtures. **No new architectural root cause.**
