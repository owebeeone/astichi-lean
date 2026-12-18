# FallbackIdentity — CODE-AXIS REVIEW

**Review object:** Astichi `f0bed2a4f02f6c67374658c15e9947f530f49753`, Astichi Lean `8f2a465db4fbc1f8c3de6401a949f7feaaf4ac96`, `dev-docs/FallbackIdentity.md` DRAFT, 18 December 2026  
**Baseline:** Astichi `4015098e9c7f00f9e355d4a39636a7cb606340e8` including intervening `2065d33`, Astichi Lean `535e57d85abc2b2c1d90146c3d16c5a4452c5588`. Read committed diffs and matching checkout sources.  
**Date:** 18 December 2026  
**Axis:** Code and Surface. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — two P0 and seven P2 findings block. One P3. The worked fallback example passes. Physical ownership still fails in supported compositions.

---

## 0. Evidence base

Both HEADs matched and both member trees were clean at start and finish. Read the public references cold, then the active Astichi summary and rules, checkpoint, observer requirements 1–7, observer DRAFT, laws L1–L6, probes, Decision 2 and previous Code findings.

Inspected Astichi `observation.py:160–467`, `materialize/api.py:1136–1626,2771–2843,3326–3440,5137–5460`, `materialize/branches.py`, `materialize/plan.py`, `path_resolution.py:382–495`, native record extraction and operation generation, plus all changed Lean consumer modules and regression tests.

Ran in-memory Python with both `ASTICHI_LOWER_ENGINE` settings and checkout packages, bytecode disabled. `examples/fallbacks.py` produced ten programs, one refusal and matching trace `4b62e018…`. Lean accepted both modules via `lean --stdin`. Independently executed the prior witnesses and additional probes below. Lean accepted explicit basic-machine results for the incorrect values in both P0s on both engines. No rebuild or full suite.

## Problem, requirement provenance, and scope

The operator requires persistent insertion identities, explicit fallback choices, removal of discarded suppliers and Python/native/Lean parity. Astichi owns physical expansion, selection and transport. Astichi Lean owns consistency checks on the supplied operations. The original defect let an inactive declaration redirect an outer read. The new conditional history corrects the simple case.

The authorized implementation covers these two repositories. YIDL, Lifecycle, dependencies and GWZ remain reference-only. No unsupported prerequisite or unauthorized expansion found. Existing public APIs suffice to reproduce every runtime failure. No new wire format, independent allocator or dependency is required. The design’s stronger universal verification proposals remain separate.

## Surface

The documented legacy consumer returned `return (y, x)`. The README swap checked in Lean. Context exit discarded the session. No installation or durable cleanup was needed. Whole-module projection required inspecting the constructor.

## Prior-finding closure table

Fresh same-axis reviewer. Reran all four open Code witnesses on both engines.

| Prior ID | Result | Status |
|---|---|---|
| P0-1 | Shared swap twice gives 11 immediately, 22 staged. Fresh second owner restores 11. Even immediate replay attributes both steps to the inner owner. | Open, also affects P0-1 below |
| P0-2 | Saved child plus private `y=5` gives 5 for pass and `NameError` for import instead of external 22. | Open, broader hygiene |
| P0-3 | Child function outer import returns 11, equivalent pass 22. | Open, broader forwarding |
| P2-1 | Keep overlay gives both reads the return’s origin. Without it only the return carries the link. | Open, also affects P2-2 below |

## 1. Findings

### [P0-1] A reused supplier loses its enclosing physical owner

Astichi `materialize/branches.py:57–58,83–84,115–131,142–149`, `path_resolution.py:393–400`. Owner lookup and deduplication key on the shared request. A live enclosing insertion must resume forwarding when the inner declaration disappears.

```python
import astichi as a

def witness():
    b = a.build()
    b.add.Root(a.compile("def fn(): astichi_hole(top)"))
    p = a.compile(
        "with astichi_hole(f) as astichi_fallback:\n"
        " w=astichi_pass(x)\nastichi_hole(a)"
    ).bind_identifier(x="y")
    b.add.A(p)
    b.add.B(p)
    b.Root.top.add.A()
    b.A.a.add.B()
    b.add.Leaf(a.compile("return astichi_pass(x,outer_bind=True)"))
    b.B.a.add.Leaf()
    b.add.R(a.compile("pass"))
    b.B.f.add.R()
    return b.build()
```

With `x=11,y=22`, both engines return 11. Lean checks 11. Both attempted steps name B and decline. Independently compiling B gives 22. Saving before adding the reader or replacement also fails with reuse.

Carry an occurrence-specific owner on each application, preserving aliases only for synthetic wrappers. Require B declined, A applied and 22 across all cuts. Retain the single-wrapper swap control. This recurs under the historical supplier-identity root.

### [P0-2] A definition inside a discarded default rewrites its enclosing function

Astichi `materialize/api.py:5261–5278,5358–5391`. `_DefinitionImports` traverses dormant suites while collecting declarations for the surrounding scope.

```python
b = a.build()
b.add.Host(a.compile(
    "def fn():\n"
    " with astichi_hole(f) as astichi_fallback:\n"
    "  def g():\n   astichi_import(x)\n   return x\n"
    " return x"
).bind_identifier(x="y"))
b.add.R(a.compile("pass"))
b.Host.f.add.R()
```

Both engines emit `return y` and Lean checks 22 instead of 11. Using `fn(x)` changes its public parameter to `y`, breaking `fn(x=11)`. Moving the import directly into the default preserves `x`. This violates branch inactivity in `marker-holes.md`. Stop enclosing declaration discovery at default boundaries and handle nested definitions in their guarded suite. Test both placements and signatures with the branch discarded. This is an existing collector limitation exposed by the requested guarantee.

### [P2-1] One edge expanding twice receives one insertion identity

Astichi `materialize/api.py:1290–1296,2820–2842`. Put `astichi_hole(a)` in both arms of `if True` inside `fn`. Wire one Leaf containing a defaulted `f` returning `astichi_pass(x)` bound to `y`. Both branches materialize. Both gates and both reads report `(1,0)` with identical origin, and just one Leaf event exists. Requirement 2 demands separate physical uses. Allocate identities per actual expansion and prefix descendant evidence with each. Require two distinct Leaf paths surviving a saved reuse. This is a new architectural root separating edge registration from physical expansion.

### [P2-2] A keep overlay moves fallback identity onto the host

Astichi `materialize/api.py:1173–1174,1287–1289,1538–1554`, `observation.py:312–328`. Save root M containing `astichi_hole(a)` then `if True: return 1`. Insert Leaf containing default `f` returning 2 at `Saved.M.a`, and Saved into `fn` using `keep_names={"q"}`. The gate reports `(3,2,0)` while its own return reports `(3,2,0,1)`. Without keep both include Leaf. Refresh placement and origin paths after each splice before overlay copying. Require matching paths and rerun prior P2-1.

### [P2-3] Ordinary references become supplier declarations

Astichi `materialize/plan.py:35–59`, `observation.py:416–423`. In `fn` declare `astichi_import(x)`, assign `temp=x`, then insert an outer pass at `a`. Bind host `x="y"`. `layout.supplies` includes the assignment read. Removing the real declaration from the layout still yields a Lean-checked forwarding permission. Record actual declaration membership for unguarded supplies too. Require exactly one offer and rejection when it is removed. The producer owns this classification.

### [P2-4] Duplicate declined forwarding passes replay

Lean `selection.py:131–160`. In the discarded example replace each input’s `forwarding` with `forwarding * 2` and do the same in `rename`. The unchanged predecessor lets both copies pass. Lean checks both. Requirement 5 explicitly rejects duplicate operations. Reject repeated attempt origins within one physical use and test this mutation while retaining distinct copies across uses.

### [P2-5] Rewrapping emitted replacements causes a false refusal

Astichi `observation.py:355–366,397–403`, Lean `selection.py:111–114`. Replace default `a` returning 0 with `return 42`. Recompile the emission as `astichi-emitted`, register it as Other and finish its build. Both engines execute 42. Observation rejects “replacement targets a different hole” because the visible replacement inherited Other’s root serial. Give reparsed visible shells fresh placement evidence. Require direct and rewrapped completion with both provenance settings.

### [P2-6] Deferred native projection loses the default bit

Astichi `lower_engine/facade.py:808,1256`, `native_engine/src/template_package_v2.rs:961–975`. Running the new occurrence-store test body outside pytest gives two native default operations versus zero in the paired lower snapshot. Filling `a` gives one versus zero. `describe()` also reports `has_default=False`. The matrix fixture disables production deferred parsing. Preserve the bit through native projection and run the same assertions in a clean native process.

### [P2-7] Native plans select inactive nested defaults

Astichi `native_engine/src/occurrence_store.rs:2011–2036`. Nest default `b` inside default `a` and replace `a` with `pass` via `AssemblyScope`. Native marks `b` live and selected. Python reports only the replacement. Both executables contain `pass`. Account for enclosing replacements when producing the operation stream. Require no selected descendant in this case and compare both plans with the observer.

### [P3-1] Projection default remains undocumented

Lean `README.md:52–102`. Document and exercise `CompositionObserver()` for the whole module alongside named projection. `run.finish(a.compile("v = 1"))` succeeded on both engines.

## 2. Invariant analysis

Distinct sibling copies, direct and late replacement, live alternative declarations and the deliberately stale applied flag passed the fixture. Guarded specialization uses the common plan. Lean checks reported eligibility, lookups and final correspondence. Wrong ownership can satisfy all those equations. The broader architecture remains NO-GO independently of the specific deliverable.

## 3. Risks and next action

Keep this tuple unaccepted. Use the physical-owner and expansion witnesses as the first design checks before another implementation decision. The earlier private-capture and function-import defects remain separate follow-up work.
