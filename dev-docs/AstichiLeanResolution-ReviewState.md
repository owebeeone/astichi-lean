# Astichi Lean name resolution — STATE-AXIS REVIEW

**Review object:** `astichi-lean` at `ef1613a73f881a38a69a5ce3a2cba12e6df41c84`, DRAFT `dev-docs/AstichiLeanResolution.md`, 2026-12-18.
**Baseline:** `2be969e2f9b673e70fa7a507c5ae9ea3f2068ab2`. Read checkout and Git diff. HEAD and clean status verified twice.
**Date:** 2026-12-18
**Axis:** Composition and failure direction. Independent, adversarial, read-only replacement reviewer. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — three P0 findings block.

---

## 0. Evidence base

Read checkpoint, DRAFT, README, VALIDATION, historical findings, State review 3, `examples/{scope.py:99–491,resolution.py:1–198}` and implementation below. Survey help passed. Replayed historical State witnesses in memory. Lean accepted Scope and the counterexamples via stdin with warnings fatal.

## Problem, requirement provenance, and scope

The user requires independent representations to compose through filling. DRAFT lines 23–33 require agreement across intermediates and executable trees. Local resolver and lowering corrections suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-13] Transparent wrappers lose nested shell parameters

`lean.py:398–409`, `fragment.py:125–134` expose only direct open imports. Insert `astichi_hole(b)` between resolution’s root and ordinary importing middle, shifting its hole to `c`. Prefill wrapper, middle and original row leaf. Neither grouping emits `stage.inScope`. Lean proved `top basic "renamed" (stage basic "renamed")` returns `[23]` under `scopeEnv`. Independent leaf application, five completed groupings and Astichi give `[10]`. Expose nested pending renames and regress both stages.

### [P0-14] Direct payload bindings bypass late substitution

`fragment.py:128–134,368–381` misses directly bound argument imports. Fill `return f(**astichi_hole(a))` with `astichi_funcargs(v=astichi_hole(b),__astichi_ph_0__=astichi_import(x))` and the same leaf. Bind payload `x="renamed"` on both sides. With Scope’s keyword projection, Lean proved `[23]` for six closed orders. Astichi and explicit `inScope` give `[10]`. Apply payload substitutions through inline descendants and regress all orders.

### [P0-15] Handler lowering discards the filter name

`lower.py:142–152` assumes catch-all before resolution. Add `astichi_import(BaseException)` to aliasCase’s root and its `outer_bind=True` counterpart to the middle. Bind `BaseException="ValueError"`. Materialized Python propagates `TypeError`. Its translation rejects the typed filter. All five compositions prove return 22 and deletion of `x`. Reject renamable filters before specialization and regress this case.

## 2. Invariant analysis

Lean rejected the historical marker/simple equality. Class headers closed consistently.

## 3. Risks and next action

No persistence changes. Remediate together before acceptance.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-12 | Separate row keys | Five orders `[10]` versus `[23]` | Closed witness |
| P2-7 | Share class declarations | Both headers matched Astichi across five orders | Closed |

## Changed-range analysis

IR, lowering, linking, companions, fixtures and documentation changed within scope. P0-13 and P0-14 recur within row resolution. P0-15 is local. No new architectural cause identified.
