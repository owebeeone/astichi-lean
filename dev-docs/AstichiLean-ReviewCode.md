# Astichi Lean — CODE-AXIS REVIEW

**Review object:** Initial package, examples and tests at `4eda8b5d00ff8a3f27d643384da1a453c0ab07d5`. Controlling drafts `README.md` and `VALIDATION.md`.  
**Baseline:** `astichi-lean` at that SHA, clean working tree verified before and after inspection. Sources read directly.  
**Date:** 2026-12-18  
**Axis:** Code, including Surface. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — Three P0 and six P2 findings block. One P3 remains. I pre-commit to GO on a revision that resolves P0-1 through P0-3 and P2-1 through P2-6 as specified.

---

## 0. Evidence base

Read `examples/survey.py --help` first, then `README.md:1–231`, `VALIDATION.md:1–165`, `pyproject.toml`, all nine files in `src/astichi_lean`, all examples including `examples/graph/Proof.lean:1–407` and `Graph.lean:1–273`, and all four test files.

The prescribed unittest command passed 22 tests. Lean accepted `dist/Cycle.lean` with warnings fatal. Regenerating from the actual fixture verified operation insertion and reproduced that file byte-for-byte. Lean accepted 121 definitions through stdin. The generated traversal agreed with Python on all 1,062 comparisons. Additional in-memory probes follow.

## Problem, requirement provenance, and scope

The user requires a standalone generator composing open terms as holes are filled, complete resource translation and a genuine arbitrary-graph proof. The current implementation passes resource coverage but admits false compositions and proof-client aliases. The remedies belong entirely in `astichi-lean`. Existing Astichi materialization, Python and Lean stdin suffice to demonstrate them. Astichi, YIDL, Lifecycle, earlier experiments and workspace infrastructure remain reference-only. No additional dependency, independent verifier or full Python formalization is required.

## 1. Findings

### [P0-1] Comprehension holes capture the wrong machine

`src/astichi_lean/lean.py:185–191,249–254,288–289`, `Semantics.lean:143–148`. For `return [astichi_hole(body) for x in [1,2]]`, supply expression `astichi_pass(x,outer_bind=True)+0`. With outer `x=7`, Lean proved by `rfl` that applying the open definition to the contribution returns `[7,7]`, while `.fill` returns `[1,2]`. Astichi materializes the latter. Parameterize contributions by the current row machine wherever scope changes. Regress open/filled equality with distinct outer and row values.

### [P0-2] Insertion ignores function-local boundary declarations

`src/astichi_lean/fragment.py:48–55,88–104`. Inside `def fn()`, declare `astichi_import(x)` followed by `astichi_hole(body)`. Bind `x="other"` and insert `return astichi_pass(x,outer_bind=True)`. Both operation orders yield a closed model reading `"x"`. Astichi emits `return other`. Track the actual enclosing declaration scope and compare both assembly orders against materialization.

### [P0-3] Lowering drops enclosing imports from nested functions

`src/astichi_lean/declarations.py:52,64–75`. Bind `x="other"` in `astichi_import(x)` followed by `def fn(): return x` and `return x`. The closed model reads `"x"` inside and `"other"` outside. Astichi reads `other` twice. Propagate applicable enclosing bindings through nested lowering, respecting shadowing. Regress both reads against executable AST output.

### [P2-1] Graph machine aliases root and neighbor

`examples/graph/Proof.lean:37–50,63`. Replace the recursive argument `provider_id` with `field.field_id`, preserving the path argument. Lean still proves every theorem because both roles read `s.row`. Python case 10, the acyclic edge 0→1, changes from `[1,0]` to `cycle 0`. Separate the roles or reject unavailable reads. Require this mutation to fail refinement.

### [P2-2] Ordinary literals impersonate graph machine symbols

`examples/graph/Proof.lean:39,93–94`. Replace `field_id in visited` with `'here' in visited`. Lean still proves uniqueness. Python case 10 produces `[1,0,1]`. Use distinguishable internal values or reject colliding literals in this client. Add the mutation to the negative controls. Both graph findings concern the trusted interpretation, leaving the mathematical theorem intact.

### [P2-3] Singleton tuple targets lose unpacking

`src/astichi_lean/lower.py:263–287`, `Semantics.lean:260–268`. `{x:x for (x,) in [(1,)]}` and the bare `x` target emit identical definitions. Lean confirmed tuple-valued keys instead of integer keys. Preserve target shape or reject this form. Test both targets and mismatched arity.

### [P2-4] Repeated comprehension targets retain the first binding

`src/astichi_lean/Semantics.lean:265–268`. For `{x:x for x,x in [(1,2)]}`, Lean’s test-style mapping machine returns `(1,1)`. Python produces `{2:2}`. Apply last-binding precedence or reject repeated targets. Regress this exact case.

### [P2-5] Expression insertion loses diagnostic provenance

`src/astichi_lean/fragment.py:27–34,100–101,143–148`. Fill `return astichi_hole(body)` with expression `2/3` from origin `insert`. `Unsupported` reports only `insert:1:1`, with empty issue path despite `README.md:121`. Preserve the insertion boundary and assert `body` in the diagnostic.

### [P2-6] Survey output can destroy its input

`examples/survey.py:128–135`. Inspection shows `--cycle-output` equal to `base` truncates the source after checking, before optional exercises. Protect fixture inputs and require deliberate replacement of existing output. Regress same-path and aliased-path rejection with unchanged contents.

### [P3-1] Surface omits defaults and cleanup

`examples/survey.py:84–98`, `README.md:206–228`. The sole CLI has no subcommands or installed command family. A simulated first-day walkthrough required guessing installation, removal, output cleanup and all three option defaults. Document source-path setup/removal or package installation/uninstallation, temporary output versus saved output, cleanup and flag defaults. Verify help and walkthrough together.

## 2. Invariant analysis

The actual callback and driver feed `runVisit` and `run`. Refinement reaches the closed-graph theorem with standard axioms only. Replacing the active-stack guard with visited membership failed Lean as expected. The two surviving mutations expose specific interpretation gaps. The proof does establish acyclicity and ordering for the stated model. Resolution, publication and Python correspondence remain explicitly trusted or outside it.

## 3. Risks and next action

Finite agreement remains valuable but cannot exclude the demonstrated false positives. Correct the local bindings, semantics, graph interpretation and output handling, then rerun the same evidence suite with these counterexamples.
