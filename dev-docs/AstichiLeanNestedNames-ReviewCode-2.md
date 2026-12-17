# Nested name composition — CODE-AXIS REVIEW

**Review object:** `astichi-lean` at `e28f79abd253e4964a67a0493931359028322bd7`, DRAFT `dev-docs/AstichiLeanNestedNames.md`.
**Baseline:** `3d9363773b4bf892d06abe8093a955d3c34498ff`. Read checkout and Git diffs. Verified unchanged HEAD and clean `main` before and after.
**Date:** 2026-12-18
**Axis:** Code and Surface. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Two P2 findings block. I pre-commit to GO on a revision resolving P2-14 and P2-15 as specified.

---

## 0. Evidence base

Read checkpoint, README, survey help, VALIDATION, controlling draft, historical witnesses, both remediation plans and prior Code reports. Traced `src/astichi_lean/fragment.py:50–183`, `declarations.py:46–188`, `lower.py:67–111,277–332`, `lean.py:309–388`. Lean with warnings as errors accepted 121 definitions, Guard, Factory, Scope and `tests/test_review.py:109–250` through stdin.

## Problem, requirement provenance, and scope

The user requires independent definitions to compose as holes are filled. The original frozen reads are corrected. Two supported assemblies still change signatures with insertion order. Both remedies belong in `astichi-lean`. Astichi, YIDL and Lifecycle supplied reference inputs only. No infrastructure prerequisite emerged.

## 1. Findings

### [P2-14] Relinking loses an inherited outer reference across a transparent part

`fragment.py:116–134` converts an outer read into an imported port, then revisits it using only direct supplies. With `F = compile_fragment`:

```python
A = F("astichi_import(x)\nastichi_hole(a)").bind_identifier(x="renamed")
B = F("astichi_import(x)\nastichi_hole(b)")
C = F("astichi_hole(c)")
D = F("return astichi_pass(x,outer_bind=True)")
stage = B.fill("b", C.fill("c", D))
result = A.fill("a", stage)
```

Astichi materializes `return renamed`. Independent application and outside-in filling return 22. `result` retains `port_x`. Replacing D with `astichi_import(x,outer_bind=True)\nreturn x` additionally reports a spurious conflict. Preserve inherited links during replay. Regress both leaves against materialization in every order.

### [P2-15] Function imports miss signature insertions

`fragment.py:139–171` discovers declarations only when descending into the body. Compile `def fn(p__astichi_param_hole__):\n    astichi_import(x)\n    return k` and fill `p` with `def astichi_params(k=astichi_pass(x)): pass`. Binding `x="renamed"` first leaves `ImportedName("x")`. Binding last closes the fragment and matches Astichi’s `fn(k=renamed)` and independent application. Include declaration suppliers when linking signature contributions. Regress both orders.

## 2. Invariant analysis

Lean rejected both new equalities with `String → Block S` versus `Block S`. Matching redundant arguments restored equality. Historical assertions of 11, 13 and 34 failed as required.

### Surface

Survey defaults and README migration, installation and cleanup are documented. Both checkout-only examples passed in memory.

## 3. Risks and next action

Correct all three cases and rerun independent comparisons.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-8 | Preserve names | Explicit 22, leaf 24, shared 45 | Closed |
| P0-9 | Retain payload imports | Both orders `[[23],[23]]`, no extra parameter | Closed |
| P0-10 | Separate local imports | Whole and projected `[23,23]` | Closed |
| P0-11 | Rename row keys | Both orders `[[2],[3]]` | Closed |
| P2-13 | Replay clause scope | Both orders closed and equal | Closed |
| State P0-7 | Defer capture | Five orders `[45,45]` | Closed |
| State P0-8 | Preserve positional import | Both orders `[23,23]` | Closed |

## Changed-range analysis

`554a41f8d353446f8b6c2b43f32f4cbe277a25c2..e28f79abd253e4964a67a0493931359028322bd7` changes row identity, declaration scope, conflict detection, fixtures and documentation within scope. Both new findings are local supplier propagation errors. **No new architectural root cause.**
