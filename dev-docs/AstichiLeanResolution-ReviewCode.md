# Astichi Lean name resolution — CODE-AXIS REVIEW

**Review object:** `astichi-lean` at `ef1613a73f881a38a69a5ce3a2cba12e6df41c84`, DRAFT `dev-docs/AstichiLeanResolution.md`.
**Baseline:** `2be969e2f9b673e70fa7a507c5ae9ea3f2068ab2`. Read checkout and Git diff. Verified clean, unchanged HEAD before and after.
**Date:** 2026-12-18
**Axis:** Code and Surface. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Two P0s and one P2 block.

---

## 0. Evidence base

Read checkpoint, survey help, README, VALIDATION, draft, historical reproductions and prior Code review. Traced `src/astichi_lean/fragment.py:50–255`, `lean.py:333–418`, `lower.py:64–224` and `examples/resolution.py:17–198`. Ran adapted historical witnesses, Scope and independent probes through `lean -DwarningAsError=true --stdin`.

## Problem, requirement provenance, and scope

The user requires separately emitted terms to compose through fills. The four original witnesses pass. Adjacent supported assemblies still disagree. Local resolver and emitter corrections suffice within `astichi-lean`. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-13] Parameter contributions inherit the enclosing shell rename

Use `examples/resolution.py:30`’s root with `x="renamed"` and these contributions.

```python
middle = "astichi_import(x)\ndef fn(b__astichi_param_hole__): return k"
leaf = "def astichi_params(k=[astichi_pass(x,outer_bind=True)+1 for x in [9]]): pass"
```

`fragment.py:121–150` rewrites the default’s target. Astichi keeps `x`. With `renamed=22` and `Machine.closure` returning the first default, Lean proved all five orders and scoped application store `[10]` in `fn`. Materialization stores `[23]`. Stop inherited rewriting at inserted parameters while preserving explicit reads. Regress these equations and parameter spelling.

### [P0-14] Transparent wrappers lose the scoped application

Insert `astichi_hole(b)` between that root and `astichi_import(x)\nreturn astichi_hole(c)`. Fill `c` with the preceding comprehension. Emit the prefilled wrapper independently. `lean.py:398–409` examines only direct imports and `fragment.py:133` restricts ambient substitution to the root. No `stage.inScope` exists. Lean proved `stage basic "renamed"` returns `[23]` while full fill and Astichi return `[10]`. Propagate nested import demands and regress both applications, including an argument payload.

### [P2-17] Handler recognition discards a renameable filter

In historical P0-12 replace `x` throughout with `BaseException` and bind it to `TypeError`. `lower.py:142–152` emits an unconditional handler. Both orders close and Lean proves return 22. Astichi emits `except TypeError as BaseException`, rejected as `unsupported Try`. Preserve or guard the filter and regress rejection under README’s unsupported-syntax contract.

## 2. Invariant analysis

Scope passed. Lean rejected the historical exception result. Both checkout quick starts passed. Survey defaults and cleanup are documented.

## 3. Risks and next action

Correct and replay these witnesses. Keyed sorts retain the documented standard-function assumption.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-12 | Literal alias | 22, deleted `x`, preserved `renamed` | Closed |
| P2-16 | Symbolic unpack | Standalone and both orders, 1 and 2 in resolved slots | Closed |

## Changed-range analysis

The range changes lowering, IR, shell propagation, emission, fixtures and documentation within scope. All three findings are local. **No new architectural root cause.**
