# Astichi Lean name resolution — CODE-AXIS REVIEW

**Review object:** `astichi-lean` at `54be5371f2d2c792af979f49b5851f8ffa6b2bad`, DRAFT `dev-docs/AstichiLeanResolution.md`.
**Baseline:** `2be969e2f9b673e70fa7a507c5ae9ea3f2068ab2`. Read checkout and Git diffs. Verified clean, unchanged HEAD before and after.
**Date:** 2026-12-18
**Axis:** Code and Surface. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — One P0 blocks. I pre-commit to GO on a revision resolving P0-15 as specified.

---

## 0. Evidence base

Read checkpoint, survey help, README, VALIDATION, draft, prior Code reports, historical reproductions and remediation plan. Traced `src/astichi_lean/fragment.py:50–258,312–316`, `lean.py:333–417`, `lower.py:67–224` and `examples/resolution.py:28–354`. Ran adapted historical witnesses, Scope and separate projection probes through `lean -DwarningAsError=true --stdin`.

## Problem, requirement provenance, and scope

The user requires independent definitions to compose through fills. The original failures close. A documented projection route still changes the resulting computation. Preserving clause import semantics locally in `astichi-lean` suffices. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-15] Projecting an open clause drops its late rename

`fragment.py:121–137` recognizes carriers by the enclosing node type. Both `declarations.py:74–75` and `projection.py:26` expose the branch as a plain block. The former is the client route in `examples/factory.py:14–16`.

Use `examples/resolution.py:166,313–316`’s `directClause` and row. For compiled clause `c`, project `c.root.body.branch` before filling `b`, or compile with `function="astichi_elif"`. Bind `x="renamed"` before or after filling. With `scopeEnv`, Lean proved both closed projections store `[23]` in `value`. Projecting after filling stores `[10]`, matching Astichi’s inserted branch and independent application with `leaf.inScope`. Preserve the carrier’s import behavior through projection. Regress both routes and orders against the materialized branch.

## 2. Invariant analysis

All 320 Scope examples passed. Lean rejected five wrong expectations. Both checkout quick starts compiled in memory. Survey defaults and cleanup are documented.

## 3. Risks and next action

Correct projected clauses and replay these equations.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-12 | Literal alias | 22, deleted `x`, preserved `renamed` | Closed |
| P2-16 | Symbolic unpack | Standalone and both orders, correct slots | Closed |
| P0-13 | Parameter boundary | Literal `x` and default `[23]`, five orders | Closed |
| P0-14 | Wrapper scope | Block and argument, both stages and five groupings `[10]` | Closed |
| P2-17 | Filter rejection | Both aliases and binding orders rejected | Closed |

## Changed-range analysis

`ef1613a..54be537` adjusts substitution, wrapper emission, filter recognition, fixtures and documentation within scope. P0-15 is a local recurrence of direct carrier handling. **No new architectural root cause.**
