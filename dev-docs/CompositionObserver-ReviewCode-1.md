# CompositionObserver — CODE-AXIS REVIEW

**Review object:** Astichi `5ad4927fc3508a4e0d5b8b3f3e893ee6ef7290d5`, Astichi Lean `af818c24fcdc7783606fddbdcb306f85b967c7a7`, `dev-docs/CompositionObserver.md` DRAFT, 18 December 2026  
**Baseline:** Astichi `0619491c517075483eef96ad47fd677c7af177a7`, Astichi Lean `ba3fc9d970a6c086b3d4da8e9631b0ae0eb008e1`. Read committed diffs and matching sources.  
**Date:** 18 December 2026  
**Axis:** Code and Surface. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — three P0 and two P2 findings block. One P3.

## Prior-finding closure table

Fresh same-axis reviewer. Status covers the original counterexample only.

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-1 | Complete suffixes once | Both readers return 22 including reload | Closed |
| P0-2 | Immediate supplier | Both leaf forms follow inner key, 55 or 22, including reload | Closed |
| P0-3 | Preserve empty binds | Both forms preserve 22 and reject sequential swap | Closed |
| P0-4 | Protect pass | Host reads 22 with one/two writers, 5 shared | Closed |
| P0-5 | Guard catch-all | ValueError propagates, three projections refuse, genuine handler accepted | Closed |
| P2-1 | Select occurrences | Only pass gets origin beside unrelated parameter | Closed |
| P2-2 | Reject erased history | Direct assembly has one child, materialized input refused | Closed |
| P2-3 | Reserve sibling reads | Sibling and module variants return 22 | Closed |
| P3-1 | Carry links | Keep and external removal retain original path | Closed |

## Changed-range analysis

Since `f7f0661` / `7c73073`, selection plans, supplier chains, cache ownership, evidence replay and indexed placement replace earlier paths. New P0-1 and P2-1 recur under the prior supplier and provenance roots. Other findings concern local selection, hygiene, native lookup and documentation. **No new architectural root cause identified.**

## 0. Evidence base

Verified both HEADs before and after. Read the checkpoint, DRAFT, requirements, active Astichi rules, previous Code review, decision and RemPlan-1. Compared isolated producer sources with checkout. `examples/composition.py` gave byte-identical modules and matching digests for 141 programs and seven refusals. Lean accepted the module and additional witnesses below via `--stdin -DwarningAsError=true`. Ran in-memory ordinary and observed probes on Python and native Rust.

## Problem, requirement provenance, and scope

The user requires actual decisions, surviving identity, simultaneous substitutions, parity and exactly-once staged placement. Astichi owns selection, placement and hygiene. Astichi Lean owns replay. Local corrections suffice. Shared resolution and the existing native tree resolver work without dependency changes. YIDL and Lifecycle remain reference-only. No unauthorized expansion found.

## Surface

Read public references and README cold. Both documented swap examples worked in temporary processes, including Lean checking. Context exit ends observation. No persistent installation or CLI required.

## 1. Findings

### [P0-1] Saved owners collapse distinct insertions

Astichi `path_resolution.py:392–400` deduplicates by request object. Register the same `astichi_import(x)` / `astichi_import(y)` / `astichi_hole(a)` piece bound `x="y", y="x"` as A and B. Insert A into `def fn(): astichi_hole(top)`, B into A.a and `return astichi_pass(x,outer_bind=True)` into B.a. With x=11, y=22 both engines and Lean give 11 together, 22 when adding the reader later at `Saved.Root.A.B.a`. Independently compiling B restores 11. Deduplicate synthetic wrappers per insertion. Require 11 across all three and preserve `retainedSwap`.

### [P0-2] Inserted readers lose private isolation

Astichi `hygiene/api.py:1071–1095` restricts reservation to the function owner. In `nestedPlacementBound`, insert `y=5` before the forwarded reader at the same saved hole. Both engines and Lean return 5 instead of external 22. An outer-binding import reader gets `NameError`. Reserve resolved reads in the consuming domain across inserted scopes. Test both forms, reload and intentional sharing.

### [P0-3] Function imports skip forwarding

Astichi `materialize/api.py:5327` excludes function-body outer imports. Insert `def fn():` containing `astichi_import(x,outer_bind=True)` then `return x` into a host importing x as y. Both engines and Lean return 11. Equivalent pass returns 22. The immediate Astichi owner supplies y under `marker-overview.md:142`. Forward both forms and require 22.

### [P2-1] Edge copies reattach stale paths

Astichi `materialize/api.py:1172,1287,1527` and `observation.py:253`. Bind `astichi_hole(b)` / `v=astichi_pass(y,outer_bind=True)` / `return astichi_pass(x)` with x→y. Insert `z=4` at b, then insert this piece into fn with `keep_names={"q"}`. Both y reads acquire the return’s origin. Lean accepts. Refresh paths after splice. Require only the return linked with and without keep.

### [P2-2] Native replay loses descendant addresses

Astichi `builder/handles.py:511`, `builder/graph.py:211`. Recompile the placement example’s first emission with `source_kind="astichi-emitted"` before registering Saved. Python returns 42. Native rejects `Saved.Host` because `piece.tree` contains `pass`. Resolve before indexing using `model/basic.py:175`. Test both addressing APIs and provenance settings.

### [P3-1] Projection default omitted

Lean `README.md:62–76` shows only named projection. Document and exercise `CompositionObserver()` for whole-module use.

## 2. Invariant analysis

Repeated sibling branches gave 42/17 with exactly two returns. Lean checks reported links and machine-parametric assembly equations. Producer selection remains trusted.

## 3. Risks and next action

Keep this tuple unaccepted. Use the five blocking witnesses as independent regression controls before reconsidering it.
