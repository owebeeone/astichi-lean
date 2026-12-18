# FallbackIdentity — STATE-AXIS REVIEW

**Review object:** Astichi `f0bed2a4f02f6c67374658c15e9947f530f49753` including `2065d33`, Astichi Lean `8f2a465db4fbc1f8c3de6401a949f7feaaf4ac96` including DRAFT `dev-docs/FallbackIdentity.md`, 18 December 2026.  
**Baseline:** Astichi `4015098e9c7f00f9e355d4a39636a7cb606340e8`, Astichi Lean `535e57d85abc2b2c1d90146c3d16c5a4452c5588`. Committed diffs and matching clean sources.  
**Date:** 18 December 2026  
**Axis:** Physical ownership, revocation, recovery, reuse, cache and proof correspondence. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — three P0 and five P2 findings block. The specific change fails under nested reuse and discarded imports. General binding correctness also remains NO-GO.

---

## 0. Evidence base

Verified both HEADs and clean statuses before and after. Read the checkpoint, Astichi summary and coding rules, observer requirements 1–7, observer brief, Decision 2, original State review, composition laws ``1–6, probes and controlling DRAFT. Inspected both diffs, especially Astichi `src/astichi/materialize/{api,branches,plan,observation}.py`, `observation.py`, `path_resolution.py`, `cache.py`, native occurrence and template changes, and Astichi Lean `src/astichi_lean/{observer,selection,evidence}.py`.

Used Python 3.14.3 with `-B`, the two source directories on `PYTHONPATH`, and separate `ASTICHI_LOWER_ENGINE=python` and `native` processes. Both `examples/fallbacks.py` runs passed `lean --stdin -DwarningAsError=true` with ten programs, one refusal and trace `4b62e018…`. Separate Lean modules checked the wrong answers in P0-1 and P0-3 and the prior symbolic counterexample. Cache probes used in-memory payloads only. No builds or disk cache writes.

## Problem, requirement provenance, and scope

The operator requested persistent insertion identities, explicit fallback decisions, correction of discarded forwarding and Python/native/Lean parity. The original failure lets an inactive declaration change a surviving read. DRAFT questions 1–3 and observer requirements 2–7 establish the corresponding obligations. Astichi owns actual branch and supplier choices. Astichi Lean must reject contradictory or duplicate evidence it receives. A second allocator or independent extraction proof is unnecessary.

The authorized implementation touches Astichi and Astichi Lean only. Existing builder, observation and Lean routes reproduced the failures. No infrastructure prerequisite, external defect or unauthorized expansion identified. YIDL, Lifecycle, dependencies and GWZ remain reference-only. Source-format redesign and the unrelated earlier binding corrections require separate direction.

## 1. Findings

### [P0-1] Nested reuse assigns both guarded operations to the innermost owner

Astichi `materialize/branches.py` lines 51–58, 83–84, 115–149 and `observation.py` lines 400–433 index owners by immutable request. The inner occurrence overwrites the outer occurrence. Run with globals `x=11,y=22`.

```python
import astichi
b = astichi.build()
b.add.H(astichi.compile("def fn():\n astichi_hole(a)"))
p = astichi.compile(
    "with astichi_hole(load) as astichi_fallback:\n"
    " v=astichi_pass(x)\nastichi_hole(a)"
).bind_identifier(x="y")
b.add.A(p)
b.add.B(p)
b.H.a.add.A()
b.A.a.add.B()
b.add.R(astichi.compile("return astichi_pass(x,outer_bind=True)"))
b.B.a.add.R()
b.add.E(astichi.compile("pass"))
b.B.load.add.E()
```

Both modes return 11. Lean verifies 11. A still supplies `x → y`, so 22 is required. Independently constructing B gives 22. Saving before replacing `Saved.H.A.B.load` reproduces the failure. Direct evidence attributes both declined attempts to B.

`cache.py` lines 188–244 produces equal keys for the shared and independent graphs. Loading the shared executable through the independent key returned 11 against a cold 22. Resolve each forward against its physical owner, preserving genuine wrapper aliases. Require 22 and distinct B-declined/A-applied steps across both staging choices and cache orders. Equal keys are fine once semantics agree.

### [P0-2] An uncollected fallback declaration becomes an unconditional supplier

Astichi `materialize/api.py` lines 5261–5278, 5358–5391 and `materialize/plan.py` lines 35–59. In `fn()` use this body, bind `x="y"`, replace `load` with `pass` and insert `return astichi_pass(x,outer_bind=True)` at `read`.

```python
with astichi_hole(load) as astichi_fallback:
    if True:
        astichi_import(x)
astichi_hole(read)
```

The collector misses the declaration. Empty sources yield `guarded=False`. Both engines return 22 instead of 11, including after completed reload. Observation refuses at binding. Resolve declarations through ordinary suites and never infer unconditional authority from an empty selection. Require 11 after replacement and test the live declaration separately.

### [P0-3] A nested definition exports a discarded rewrite into surviving syntax

Astichi `materialize/api.py` lines 5261–5278 and 5373–5391. Replace `if True` above with `class C` and the `read` hole with ordinary `return x`. The collector traverses the default from the enclosing scope, discovers the class import and rewrites the return eagerly. Both engines and Lean give 22 after replacement. A nested ordinary function reproduces it. A directly declared fallback import gives 11.

The sole declaration is inactive under `docs/reference/marker-overview.md` lines 121–128. Keep branch provenance on affected uses or defer dependent rewriting until selection. Require 11 for both nested shapes after replacement, including reload, with live import controls.

### [P2-1] Duplicate targets share a single physical insertion path

Astichi `materialize/api.py` lines 1290–1296 and 2820–2842. Use `def fn(flag)` with `astichi_hole(a)` in both arms of an `if/else`. Insert A from P0-1 once and put R directly in A.a. Both gate owners are `(2,1)` and both reader paths `(2,1,0)` with identical origins. Lean accepts. Duplicate block targets are supported by `tests/test_build_merge.py` line 208. Allocate an identity per realized expansion and rebase its descendants. Require disjoint physical routes while retaining shared template origins.

### [P2-2] Stripping a saved root loses the parent prefix for later fills

Astichi `materialize/api.py` lines 1569–1581 and 1975–2017. Build a single Host containing the P0-1 default and reader inside `fn`. Save it as sole root Mid, build again, register as Final and replace `Final.Mid.load`. Both executables give 11. The gate path is `(4,2,1)` and replacement `(4,2,3)`. Astichi Lean correctly refuses an unrelated insertion. Preserve the previous root’s physical path when collapsing its shell. Require successful verification after zero, one and two redundant wrappers.

### [P2-3] The native plan selects a default inside a discarded ancestor

Astichi `native_engine/src/occurrence_store.rs` lines 2002–2049 checks only direct targets and record liveness. In `AssemblyScope`, nest default `b` directly inside default `a`, then replace `a` with `pass`. The native snapshot still reports `fallback_selected=True` for `b`. Execution emits only `pass`. The builder observer correctly reports both inactive. Account for enclosing replacements when determining eligibility. Require zero selected defaults after replacing `a` and both selected when untouched.

### [P2-4] Production native projection drops default status

Astichi `lower_engine/facade.py` lines 808–831, 1094–1109, 1256 and `lower_engine/engine.py` lines 569–589. Run the new sibling-default test from `tests/test_native_engine_occurrence_store.py` lines 1037–1059 outside pytest. Without the matrix flag the native snapshot reports two defaults and its Python lower plan zero. With `a` filled the counts are one and zero. The matrix disables placeholder compilation through `native_hot_path_compile.py` lines 31–51. Carry default status through package projection without requiring an AST. Assert stream equality in production mode too.

### [P2-5] Replaying a declined forwarding step is silently accepted

Astichi Lean `selection.py` lines 131–160 checks predecessor continuity without detecting repeated declined operations. For a single discarded supplier, replace each input and corresponding rename’s `forwarding` with `entry.forwarding * 2` before passing them to `CompositionObserver`. Both consumers and Lean accepted two identical declines for one use. Requirement 5 explicitly rejects duplicate operations. Check uniqueness per physical use and origin. Require refusal while allowing distinct copies of a shared origin.

## 2. Invariant analysis

Fresh State reviewer. Decision 2 actually lists four State P0s **and** State P2-1. Reran all five.

| Prior ID | Result on both modes |
|---|---|
| P0-1 | Two shared swaps give 11 directly and 22 staged. Open. |
| P0-2 | Private writer gives 5 or `UnboundLocalError` by order. Open. |
| P0-3 | Direct redirect rejects. Both reload settings give `(33,33)`. Open. |
| P0-4 | Observed 22. Lean verified 11 for both symbolic orders. Open. |
| P2-1 | Edge redirect retains neither predecessor nor supplier. Open. |

Independent guarded owners passed 72 Python chain/replacement combinations. Callback failure closed the session and fresh observation succeeded in both modes. Native operation snapshots exercise Rust. Builder forwarding and observer selection share Python logic. Lean checks supplied equations and cannot repair a producer’s wrong owner.

## 3. Risks and next action

The existing architectural failure persists. Physical identity is attached to observation while semantic forwarding still uses request identity. P0-1 and the placement defects expose that split. The import and native findings expose incomplete branch accounting. I found no independent third architectural root. Return the package for a unified correction of ownership and selection, retaining the prior findings separately.
