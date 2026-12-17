# AstichiLeanFunctionBindings — STATE-AXIS REVIEW

**Review object:** Astichi `0619491c517075483eef96ad47fd677c7af177a7` and Astichi Lean `ba3fc9d970a6c086b3d4da8e9631b0ae0eb008e1`, including `dev-docs/AstichiLeanFunctionBindings.md` (DRAFT, 18 December 2026).  
**Baseline:** Astichi `2cd743bb4e8d344c982cc249fb122d3374342b45`, Astichi Lean `22bcaa59615c256a0f3c14a1ec8233d4ef02a8b8`. Read committed diffs and matching sources.  
**Date:** 18 December 2026  
**Axis:** Binding identity through insertion, materialization, replay and projection. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — three P0 and three P2 findings block.

---

## 0. Evidence base

Verified both HEADs before and after. Excluded unrelated uncommitted documentation. Read the checkpoint, Astichi instructions, scoping and materialization references, README integration and VALIDATION snapshot sections. Inspected both `bindings.py` files in full, hygiene lines 411–478 and 968–1354, materialization lines 784–834, 3487–3620 and 5128–5333, and Lean resolution lines 203–560.

`cmp` verified all five changed Astichi source files against the isolated copy. Confirmed native extension loading. Ran both engines on Python 3.14.3, four focused source-only review tests and the snapshot fixture through `lean -DwarningAsError=true --stdin`. All supplied checks passed.

## Problem, requirement provenance, and scope

The user requested direct binding evidence, localized class and function corrections and three-way parity. The original competing writer could displace an imported read. The DRAFT requires preserving actual uses and refusing unsupported source-only guesses. Existing builder and snapshot routes suffice. No dependency or infrastructure prerequisite emerged. Corrections belong in Astichi’s Python binding path and Astichi Lean’s consumer and resolver. YIDL and Lifecycle remain reference-only.

## 1. Findings

### [P0-1] Explicit passes escape collision checks

`src/astichi_lean/binders.py:110–112`, `resolution.py:358–369`. Use the DRAFT host without its return and insert `renamed=5` followed by `return astichi_pass(x,outer_bind=True)`. Bind host `x="renamed"`. Both engines return 22. Source-only `compile_fragment(...,function="fn").bind_identifier(x="renamed").fill("a",writer)` accepts the private write and returns 5. Lean checked the discrepancy with an intermediate `z`. Account for actual imported passes or reject this collision. Test both binding orders and the shared writer.

### [P0-2] Function substitution escapes the modeled scope

`src/astichi/materialize/api.py:5152–5161`, `src/astichi_lean/resolution.py:276–279`. Compile `def bind():` with `astichi_import(x)` and `return x`, followed by `def fn(): return x`. Bind the whole piece `x="renamed"`. Both engines rewrite `fn` and return 22. Projecting the second function body after binding the source fragment proves 11. Model the piece-wide substitution or refuse affected sibling projections. Check both named selection and projection.

### [P0-3] Resolved imports undergo repeated substitution

`src/astichi/materialize/api.py:3495,5152–5161`. In `fn` import `x` and `y`, then `return x,y`. Bind simultaneously `x="y",y="x"` with globals 11 and 22. Python returns `(11,22)`, native `(22,22)`, source-only Lean `(22,11)`. Lean checked all three. Recompiling marker-bearing emission also changes both execution results. Apply each mapping once per authored occurrence, preserving previously resolved sites. Require simultaneous swap and round-trip parity.

### [P2-1] Earlier free reads outrank the import

`src/astichi/hygiene/api.py:446–469,998–1002`. Insert `if False: z=renamed` before the DRAFT host’s `return x`. Both engines rename the return to an undefined name. Prioritize actual explicit function imports over incidental preserved reads. Require 22 despite the unreachable insertion.

### [P2-2] Generated statements lose ancestry

`src/astichi/materialize/bindings.py:101–103`. Insert `if True: astichi_comment("hi")` followed by `renamed=5`. The surviving conditional’s generated `pass` gets empty ancestry. Both snapshots fail with `inconsistent block ancestry`. Propagate enclosing ownership and compare against an authored `pass`.

### [P2-3] Reopening changes executable syntax

**Architectural root.** `src/astichi_lean/bindings.py:228–242` re-encodes names as authoring markers. With `return x._`, `lower.py:322` erases the real attribute and Lean rejects the second equality. The `examples/scope.py` local row also fails snapshot compilation at `lower.py:339`. Preserve executable syntax when opening identifiers. Require both equalities for the attribute and the `[2,3]` row.

## 2. Invariant analysis

Missing, duplicated and stale decisions failed closed. Supplied class, sibling, early-exit and late-slice checks held. Snapshot agreement alone cannot establish correct producer allocation.

## 3. Risks and next action

Remediate the six witnesses together and repeat focused parity checks. No general Python correspondence claim follows.
