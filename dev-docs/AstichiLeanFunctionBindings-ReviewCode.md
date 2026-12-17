# AstichiLeanFunctionBindings — CODE-AXIS REVIEW

**Review object:** Astichi `0619491c517075483eef96ad47fd677c7af177a7`, Astichi Lean `ba3fc9d970a6c086b3d4da8e9631b0ae0eb008e1`, `dev-docs/AstichiLeanFunctionBindings.md` DRAFT, 18 December 2026  
**Baseline:** Astichi `2cd743bb4e8d344c982cc249fb122d3374342b45`, Astichi Lean `22bcaa59615c256a0f3c14a1ec8233d4ef02a8b8`. Read committed documents with `git show HEAD:` and both diffs.  
**Date:** 18 December 2026  
**Axis:** Code, compatibility and Surface. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — three P0 and two P2 findings block. I pre-commit to GO on a revision resolving P0-1 through P0-3 and P2-1 through P2-2 as specified.

---

## 0. Evidence base

Verified both HEADs before and after. Read the checkpoint, Astichi instructions, three specified reference pages, README integration/API/limits, VALIDATION binding sections, DRAFT, changed sources and tests. Compared all five changed Astichi source files against the isolated installation with `cmp`. Ran both engines in memory and piped `examples/binding_snapshot.py` through `lean -DwarningAsError=true --stdin` successfully on each.

## Problem, requirement provenance, and scope

The user authorized direct evidence, corrections for incorrect class and function ownership, and parity. The original private writer could capture the imported read. The common materializer and structural consumer address that witness within the authorized repositories. YIDL and Lifecycle remain reference-only. No infrastructure prerequisite or scope expansion established. Localized corrections are available for each finding.

## Surface

Read public docs before implementation. Process-local `PYTHONPATH`, `help`, snapshot inspection and the README integration example worked through Lean. Process exit removed the environment. The optional method preserves existing subclasses. No new CLI or persistent installation required.

## 1. Findings

### [P0-1] Function import reaches a sibling omitted from source resolution

Astichi `materialize/api.py:5152–5161,5221–5252` rewrites the whole piece. Lean `declarations.py:43–67` retains only module directives. Use `def side():\n astichi_import(x)\n return x\ndef fn():\n return x`. Bind `x="renamed"` with globals x=11 and renamed=22. Both engines return 22. `compile_fragment(source,function="fn")` is closed. Lean checked 11 for it and 22 for the snapshot. Align ownership or reject affected source projections. Recheck both equations and whole-module translation.

### [P0-2] Eager bindings are applied again

Astichi `model/basic.py:406–434`, `materialize/api.py:3487–3496,5152–5161`. Bind `x="y",y="x"` on `def fn():\n astichi_import(x)\n astichi_import(y)\n return x`. With x=11 and y=22 Python returns 11, native 22. Recompiling `emit(provenance=False)` reverses both results. Lean source proves 22. Apply simultaneous substitutions once per owning declaration. Require 22 across engines, serialization and Lean, including the analogous class.

### [P0-3] Private class writer captures a forwarded pass

Astichi `hygiene/api.py:998–1002,1052–1071,1129–1163` reserves function imports only. Bind `class C:\n astichi_import(x)\n astichi_hole(a)` to renamed=22. Insert `renamed=5` then `z=astichi_pass(x,outer_bind=True)` as siblings. Both engines produce `C.z == 5`, violating explicit sharing. Protect used class imports against private writers. Test 22 and explicitly shared 5.

### [P2-1] Rewritten signatures bypass uniqueness validation

Astichi `materialize/api.py:2621,3495–3497,5308–5312`. Binding x to renamed in `def fn(x,renamed):\n astichi_import(x)\n return x` returns duplicate parameters through materialization and snapshot. CPython raises `SyntaxError`. Validate final signatures even without parameter insertion. Test both routes reject before returning.

### [P2-2] Synthetic markers change executable syntax

Lean `bindings.py:228–266`, `lower.py:150–157,322–339`. In a function importing x, `return [x for x in [1,2]]` translates flat but snapshot compilation rejects its synthetic target. `return x._` loses the attribute and Lean rejects the second equality. Preserve syntax-sensitive occurrences when introducing slots. Require both equalities for these and `except BaseException`.

## 2. Invariant analysis

Private and shared function witnesses, parameter reuse, sibling ordering, stale evidence rejection and late-slice controls passed. No architectural redesign established.

## 3. Risks and next action

The shared translator remains trusted. Remediate the five local failures together and rerun the focused comparisons.
