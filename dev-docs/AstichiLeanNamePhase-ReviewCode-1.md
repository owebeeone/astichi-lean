# Astichi Lean single name resolution phase — CODE-AXIS REVIEW

**Review object:** `astichi-lean` at `2b5a1ff8a66f8886e67677e90aab5d0eb142cf8d`, DRAFT `dev-docs/AstichiLeanNamePhase.md`.
**Baseline:** `0cf4b21e1f98f10aa3afd1c3606c94a2331060c4`. Read checkout and Git diff. Verified unchanged clean HEAD twice.
**Date:** 2026-12-18
**Axis:** Code and Surface. Independent, adversarial, read-only. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — One P0 and one P2 block. One P3 remains.

---

## 0. Evidence base

Read checkpoint, survey help, README, VALIDATION, draft, historical findings, Code-3, prior Code and RemPlan-1. Ran adapted witnesses, `tests/test_review.py:110–179`, all 456 Scope examples and independent Astichi comparisons through `lean -DwarningAsError=true --stdin`.

## Problem, requirement provenance, and scope

The user requires composition through fills. README:117–120,156–160,369–373 governs live holes, shadowing and forwarding. Local translator fixes suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-24] Binder facts describe the original shell

`declarations.py:46–61`, `resolution.py:373–379` miss inserted binders. Bind `x="renamed"` in `astichi_import(x)` followed by `def fn(a__astichi_param_hole__): return x`. Fill `a` with `def astichi_params(renamed): pass`. Lean proved both projected orders return 22 where materialization reports `unbound renamed__astichi_scoped_1`. Inserting `renamed=1` inside `fn` similarly returns 1. Conversely, replacing a fallback assigning `z__astichi_arg__` with `pass` leaves phantom `z`. Derive active binders from assembled declarations. Regress both collisions and discarded defaults.

### [P2-24] Opaque dispatch renders positional spreads directly

`lean.py:286–288` raises `no interpretation for Spread` for `def fn(*xs): return sorted(*xs,**astichi_hole(a))`, even closed with `astichi_funcargs()`. Materialization emits successfully. Inspect only keywords and regress open and filled forwarding.

### [P3-3] Symbolic dispatch quadruples nested output

`resolution.py:153–155`, `lean.py:284–285` duplicate `astichi_pass(f)(E,kw__astichi_arg__=lambda v:astichi_pass(x).rank)` recursively. Six nestings around `[]` emit 1,337,973 characters. Share argument computations and test growth.

## 2. Invariant analysis

`Fragment.__post_init__` invokes one resolver. Both checkout examples passed. Survey defaults and cleanup are documented.

## 3. Risks and next action

Withhold acceptance pending focused remediation.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-22 | Symbolic comparisons | Receiver and keyword equal materialization | Closed |
| P0-23 | Argument lanes | Opaque rejected, three empty shapes agree | Closed |
| P2-21 | Symbolic shadow | Both orders rejected | Closed |
| P2-22 | Projected checks | Body and branch rejected | Closed |
| P2-23 | Erased identifiers | Open binder application passed | Closed |

## Changed-range analysis

`0cf4b21..2b5a1ff` changes binder metadata, projection, dispatch, emission, fixtures and documentation within scope. All findings are local. **No new architectural root cause.**
