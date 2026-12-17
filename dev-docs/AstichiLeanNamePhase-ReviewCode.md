# Astichi Lean single name resolution phase — CODE-AXIS REVIEW

**Review object:** `astichi-lean` at `0cf4b21e1f98f10aa3afd1c3606c94a2331060c4`, DRAFT `dev-docs/AstichiLeanNamePhase.md`.
**Baseline:** `0e28a4c0c4f31c4d3d2009980a4e7da755d9f811`. Read checkout and Git diff. Verified unchanged clean HEAD twice.
**Date:** 2026-12-18
**Axis:** Code and Surface. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Two P0s and three P2s block.

---

## 0. Evidence base

Read checkpoint, README, survey help, VALIDATION, draft, historical findings and Code-3. Ran adapted witnesses, `examples/resolution.py:36–636` through Scope, `tests/test_review.py:87–139` and independent Astichi comparisons using `lean -DwarningAsError=true --stdin`.

## Problem, requirement provenance, and scope

The user requires independent terms to compose through fills. README:122,156–160,343–354 governs bindings, conflicts and sorts. Local translator corrections suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-22] Dispatch freezes symbolic key comparisons

`resolution.py:73–100` compares unresolved strings structurally. Apply `return sorted([],key=lambda v:astichi_pass(x).rank)` independently with `"v"`. Lean proved `unbound sorted` on empty locals. Binding first and materialization return `[]`. Likewise `kw__astichi_arg__=lambda v:v.rank` with `"key"` incorrectly triggers syntax rejection when bound. Branch on string equality and regress both applications.

### [P0-23] Dispatch counts argument ports before expansion

`resolution.py:65–75` misses `return sorted([],**astichi_hole(a))` filled with `astichi_funcargs(key=lambda v:v.rank)`. Independent and filled terms report `unbound sorted`. Materialization returns `[]`. Inspect effective arguments and reject opaque specialization or represent it explicitly. Regress plain and keyword payloads, including empty contributions beside authored keys.

### [P2-21] Shadow checks use authored binders

`resolution.py:300–318` accepts `astichi_import(x)` followed by `return sorted([],key=lambda k__astichi_arg__:x.rank)` with both identifiers bound to `renamed`. Astichi reads `renamed__astichi_scoped_1`. Lean specializes incorrectly. Validate resolved binders and regress both binding orders.

### [P2-22] Projection drops enclosing binder facts

`projection.py:20–37` retains directives alone. Project `fn`’s body in `astichi_import(x); def fn(renamed): return x` on separate lines, then bind `x="renamed"`. Whole-function validation rejects. Projection returns 22 where materialization reports an unbound scoped name. Replay binder checks for bodies and branches.

### [P2-23] Specialization leaves unused identifier parameters

`lean.py:386–391` protects only imports. Lean rejects unused `port_k` for `return sorted([],key=lambda k__astichi_arg__:k__astichi_arg__.rank)`. Preserve and explicitly consume erased inputs. Regress open emission with warnings fatal.

## 2. Invariant analysis

`Fragment.__post_init__` invokes one resolver per assembly. All 425 Scope examples and both checkout quick starts passed. Survey defaults and cleanup are documented.

## 3. Risks and next action

Withhold acceptance pending focused remediation and replay.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-12 | Alias | 22 and cleanup | Closed |
| P2-16 | Unpack | Both orders | Closed |
| P0-13 | Parameters | Default `[23]` | Closed |
| P0-14 | Wrappers | Both `[10]` | Closed |
| P2-17 | Filter | Both aliases rejected | Closed |
| P0-15 | Branch | Both routes `[10]` | Closed |
| P0-18 | Subtree | Assignment and slice `[10]` | Closed |
| P0-19 | Carrier | `[23]` and 34 | Closed |
| P0-20 | Reverse dispatch | Five orders `[]` | Closed |
| P2-18 | Signature | Five duplicate rejections | Closed |
| P0-21 | Explicit callee | Both markers, five orders `[]` | Closed |
| P2-19 | Future suppliers | Body and branch 23 | Closed |
| P2-20 | Lambda shadow | Literal binder rejected | Closed witness |

## Changed-range analysis

`0e28a4c..0cf4b21` consolidates resolution, projection, validation and dispatch with corresponding fixtures and documentation. All changes authorized. Findings are local. **No new architectural root cause.**
