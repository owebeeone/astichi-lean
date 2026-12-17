# Astichi Lean — STATE-AXIS REVIEW

**Review object:** Local corrections at `804deb8e76e2f9f9186a695d108445329b83aaf9`, DRAFT `README.md` and `VALIDATION.md`.
**Baseline:** `1a1fe15bbe254a17cb573fd5aaa29dab6199b6b2`. Read checkout and Git diff. Verified corrected HEAD and clean status before and after.
**Date:** 2026-12-18
**Axis:** State, composition and proof semantics. Continuing independent, adversarial, read-only review. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — one P0 blocks.

---

## 0. Evidence base

Read remediation plan 3, prior State report and changed range, especially `src/astichi_lean/lean.py:268–281,321–389`, `fragment.py:51–167`, `examples/graph/Proof.lean:17–160,286–296` and controls.

Both targeted review tests passed. Regeneration matched `dist/Cycle.lean`. Lean with warnings fatal accepted all 121 definitions, scope, graph and renamed graph. All 1,062 comparisons agreed. Six added mutations and a sliced-path generator mutation failed inside the proof.

## Problem, requirement provenance, and scope

The operator requires independently generated composables to compose as holes are filled. `README.md:153–167` promises explicit outer-name agreement through intermediate insertions. The remaining failure is local to emission in `astichi-lean`. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-5 | Carry ancestor bindings | Both complete fill orders, original open application and Astichi yielded 24 | Closed witness |
| P2-5 | Reserve `key` | Direct and late collisions rejected | Closed |
| P2-6 | Expand forwarded arguments | One list sorted correctly, zero and two rejected | Closed |
| P3-4 | Scope key reads | Both stray reads failed proof | Closed |
| P3-5 | Restrict rendering | Original mutating generator failed proof | Closed |

Earlier closures stand.

## Changed-range analysis

The range changes name propagation, sorting and graph-machine checks. `Graph.lean` is unchanged. P0-6 extends the existing name-resolution defect to intermediate emission. No new architectural cause identified.

## 1. Findings

### [P0-6] Intermediate emission prematurely fixes nested outer names

`src/astichi_lean/lean.py:328–335` replaces every nested `OuterName` with its source spelling. Use P0-5’s parent and leaf, changing the middle to `return astichi_pass(x,outer_bind=True)+astichi_hole(b)`. Emit `assembled = middle.fill("b",leaf)` separately. With `x=11`, `renamed=22`, Lean proved `outer basic "renamed" (assembled basic "renamed")` returns 34. Fully open application, both complete fill orders and Astichi return 45. Preserve free enclosing parameters across intermediate emission. Regress all four assembly routes with matching names.

## 2. Invariant analysis

Generated traversal still refines DFS on arbitrary closed finite inputs, excludes exhaustion, identifies cyclic vertices and gives exact dependency-first order on success. Diagnostic rendering, resolution and Python correspondence remain trusted.

## 3. Risks and next action

Correct intermediate emission and rerun P0-6 alongside the existing scope and graph gates.
