# Nested name composition — CODE-AXIS REVIEW

**Review object:** `astichi-lean` at `df9e3235036cc0e3182efc7b54152652bddd2993`, DRAFT `dev-docs/AstichiLeanNestedNames.md`.
**Baseline:** `3d9363773b4bf892d06abe8093a955d3c34498ff`. Read checkout, Git diffs and prior source. Verified unchanged HEAD and clean `main` before and after.
**Date:** 2026-12-18
**Axis:** Code and Surface. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — One P0 and one P2 block.

---

## 0. Evidence base

Read checkpoint, README, survey help, VALIDATION, draft, historical witnesses, three plans and prior Code reports. Traced `src/astichi_lean/fragment.py:50–189`, `lower.py:32–111,133–224`, `lean.py:192–222,323–388`. Lean with warnings as errors accepted 121 definitions, Scope, Guard, Factory and `tests/test_review.py:109–250` through stdin.

## Problem, requirement provenance, and scope

The user requires independent definitions to compose as holes are filled. The original frozen reads are fixed. Two local lowering defects remain under the documented bound-marker contract. Only `astichi-lean` needs correction. Astichi, YIDL and Lifecycle supplied reference inputs. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-12] Import substitution renames the exception alias

`lower.py:149–151` applies `self.local` to `ExceptHandler.name`. Insert these three Astichi fragments down one chain, binding the root’s `x` to `renamed`.

```python
root = "astichi_import(x)\nastichi_hole(a)"
middle = "astichi_import(x,bound=True)\ntry: raise error\nexcept BaseException as x: astichi_hole(b)"
leaf = "return astichi_pass(x,outer_bind=True)"
```

Astichi retains `as x` and emits `return renamed`. With `error=.obj 7` and `renamed=22`, Lean proved matching independent application and both closed orders return `.obj 7` and delete `renamed`. Materialization returns 22 and preserves `renamed`. Preserve the authored alias and regress both outcome and state. No sibling wiring or mismatched arguments participate.

### [P2-16] Symbolic imports disable flat loop unpacking

`lower.py:43–44,209–216` requires literal target keys. Compile `astichi_import(y)\nfor y,z in [(1,2)]: return y` with Astichi, bind `y="x"` and pass its tree to the generator. The previous boundary logic accepted it. Now standalone and both root insertion orders report `unsupported For`. Astichi emits `for renamed,z` and Lean verifies return 1. Carry resolved target nodes through `ir.UnpackLoop` and regress independent and filled applications for both spellings.

## 2. Invariant analysis

Lean rejected historical 11, 13 and 34. Both checkout-only quick starts passed. Survey defaults and README migration and cleanup are documented.

## 3. Risks and next action

Keep acceptance withheld pending correction and independent replay.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-8 | Preserve names | 22, 24, 45 | Closed |
| P0-9 | Payload imports | `[[23],[23]]` | Closed |
| P0-10 | Local imports | Whole/projected `[23,23]` | Closed |
| P0-11 | Row keys | Both orders `[[2],[3]]` | Closed |
| P2-13 | Clause supplier | Both orders closed and equal | Closed |
| P2-14 | Transparent links | Five groupings per leaf, 22 | Closed |
| P2-15 | Signature supplier | Both defaults `renamed` | Closed |
| State P0-7 | Defer capture | `[45,45]` | Closed |
| State P0-8 | Positional imports | `[23,23]` | Closed |
| State P0-11 | Serialized markers | Both leaves 45 | Closed |

## Changed-range analysis

`e28f79abd253e4964a67a0493931359028322bd7..df9e3235036cc0e3182efc7b54152652bddd2993` changes marker lowering, import propagation, signature scope, fixtures and documentation within scope. Both regressions are local. **No new architectural root cause.**
