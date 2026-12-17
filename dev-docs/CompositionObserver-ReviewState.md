# CompositionObserver — STATE-AXIS REVIEW

**Review object:** Astichi `f7f0661ee5bc675a4b41734c3326ba7c4c7109db` and Astichi Lean `7c73073a9ca32f66953e16926f7d88276748e5ab`, including `dev-docs/CompositionObserver.md` (DRAFT, 18 December 2026).  
**Baseline:** Astichi `0619491c517075483eef96ad47fd677c7af177a7`, Astichi Lean `ba3fc9d970a6c086b3d4da8e9631b0ae0eb008e1`. Read committed diffs and matching sources.  
**Date:** 18 December 2026  
**Axis:** Binding identity, lifecycle, recovery and proof correspondence. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — five P0 and three P2 findings block. The architectural correction is **partial**.

---

## 0. Evidence base

Verified both HEADs, parents and `main` before and after. Excluded uncommitted documentation. Compared the isolated producer sources with the checkout, excluding binaries, caches and artifacts. Read the controlling requirements, trial, function contract, State report, remediation plan, checkpoint and validation notes.

Inspected both observation modules, both binding modules and Lean’s observer in full, Astichi `model/basic.py:145–464,607–658,953–995`, `materialize/api.py:1099–1568,3343–3682,5118–5419`, hygiene changes, native `materialize_ir.rs:436–484,5198–5237,5500–5527`, Lean `binders.py:41–146`, `resolution.py:190–560`, lowering and fixtures.

Python 3.14.3 selected `python` and `native-rust`. Ran the 27-program fixture with seven refusals on each. Identical event digests. Lean 4.37.0 accepted both modules and independent probes via `lean -DwarningAsError=true --stdin`, including the wrong results below.

## Problem, requirement provenance, and scope

The user requested binding-time observation, correction of repeated substitutions, function-local safety and Python/native/Lean parity. A late model previously agreed with an incorrect executable. Requirements 4–7 demand preserved identity, single application, refusal of missing evidence and engine agreement. The earlier function contract also requires refusing unsupported source-only guesses.

All corrections belong in Astichi’s producer/runtime or Astichi Lean’s consumer and resolver. The existing shared resolver is a demonstrated alternative to unsafe native overlays. No dependency or infrastructure prerequisite emerged. YIDL and Lifecycle remain reference-only. General verification of Astichi and recovery of every erased hole are outside this gate.

## 1. Findings

### [P0-1] Pending child imports lose their parent

**New architectural root.** Astichi `materialize/api.py:1269–1289,1520–1563,3370,3525,5235–5247`. Build two root functions, each containing `astichi_import(x)` and a block hole. Bind their inputs separately to `left` and `right`. Insert the same `astichi_import(x,outer_bind=True)` followed by `return x` into both. With globals 11 and 22, both functions return 22 on both engines. Lean checked 22 for the first function. The observer reports one late batch mapping all four child occurrences to `right`.

The edge predicate skips this import. Converting the merged pairs to a dictionary collapses distinct suppliers. Even a single bound parent loses its redirection through emitted-source recompilation. Resolve pending imports against their actual parent before merging, retaining that link through emission. Require 11 and 22 independently before and after serialization. The equivalent pass already works.

### [P0-2] Native value-form passes rename unrelated locals

Astichi `model/basic.py:427–434,607–650,766–773`, native `materialize_ir.rs:476–484,5507–5517`. In `fn`, assign `x=5`, then `return x,astichi_pass(x)`. Bind `x="y"` with global `y=22`. Python returns `(5,22)` and reports one substitution. Native returns `(5,5)` and reports three. Native specialization counters confirmed execution. Lean checked both incompatible results.

The native overlay rewrites every matching name, violating the value-form boundary and requirement 7. Select the appropriate occurrences or route unsafe pass overlays through the shared resolver. Require identical decisions and `(5,22)` in ordinary and observed builds.

### [P0-3] Empty external binding erases completed identifier state

Astichi `model/basic.py:247–253,407–423`, `observation.py:122–139`. On the pass pair, `.bind_identifier(x="y").bind_identifier(y="x")` correctly rejects ambiguity. Insert `.bind()` between those calls. Both engines now return `(11,11)` and Lean accepts it. The second batch replaces both occurrences without a predecessor.

The empty external operation rebuilds without `arg_bindings`. Preserve identity on a no-op or carry the metadata and origins. Require identical rejection with empty external mappings and preserve the simultaneous swap control.

### [P0-4] Source-only collision detection misses imported ports

Lean `binders.py:41–49,109–121`. Use the earlier pass-only host with `x="renamed"`. Insert `renamed=5` followed by `return astichi_pass(x)` without `outer_bind=True`. Both engines and observation return 22. Both binding orders of source-only composition produce closed models proving 5.

The new reservation handles only `OuterName`. Include actual imported ports supplied by the function or refuse the ambiguity. Test both pass spellings, both orders and explicit sharing.

### [P0-5] Source-only forwarding stops at a previously bound child

Lean `fragment.py:141–154`, `resolution.py:204–213,496–500`. Use the same host without a writer. Bind the child `return astichi_pass(slot)` separately with `slot="x"`. Astichi redirects the child to `renamed`. Observation records the predecessor and both engines return 22. Both source-only binding orders prove 11.

The resolver leaves the child’s `BoundName` untouched. Preserve explicit forwarding semantics or refuse affected source compositions. Require agreement with the observed `forward` fixture in both orders.

### [P2-1] Identity batches invent occurrence provenance

**New architectural root.** Astichi `observation.py:173–190`. Bind `x="x"` in `return x__astichi_arg__,x`. Both engines assign origins to both operands. Binding `x="y"` identifies only the suffix slot. The plain read was never a suffix demand. The post-operation diff guesses participation from spelling, violating requirement 4. Obtain affected paths from the resolver or reject ambiguous identity operations. Assert only the actual slot acquires an origin.

### [P2-2] Prior materialization bypasses missing-history rejection

Astichi `materialize/api.py:3673–3682`, `observation.py:122–127,231–238`. A prebound piece fails direct observation, yet `finish(piece.materialize())` succeeds with no batch or origin. A previously inserted block also disappears from the assembly. Ordinary materialization drops binding history without setting the lowering flag. Mark the result unavailable for observation or retain sufficient evidence. Test same-session and later-session reuse, keeping explicit source recompilation supported.

### [P2-3] Completion is reentrant

Astichi `observation.py:226–240`. In a recording consumer’s first `compose`, call `run.finish(other)` once. Finishing `return 1` publishes `return 2` and then `return 1` on both engines. The session closes only after materialization invokes callbacks. Enter an exclusive finishing state before dispatch, permitting internal capture only. Require recursive completion rejection, at most one result and successful fresh recovery.

## 2. Invariant analysis

Detached callback-tree mutation, cancellation, direct prebound reuse, duplicate parameters, failed binding callbacks and ordinary second completion behaved safely. Fresh sessions recovered. The original swap now survives materialization and emission. Both engines share the simultaneous resolver and Python materializer.

Lean’s two general equations quantify over model machines for a selected assembly. They compare open application, bound model and freshly lowered executable. Only the fixture’s direct pass swap independently equates an early term with the final term. Missing parent selection can therefore survive every ordinary assembly equality.

## 3. Risks and next action

Remediate the eight witnesses together and repeat independent review. Preserve explicit rejection where source-only resolution lacks sufficient evidence.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-1 | Reserve forwarded pass | Original `outer_bind=True` rejected in both source orders. Observed and snapshot results 22, shared 5. | Exact witness closed. See new P0-4. |
| P0-2 | Reject sibling guesses | Selection, module and projected second body refuse. Both engines and Lean read 22. | Closed |
| P0-3 | Simultaneous swap | Import pair, recompilation, source, snapshot and observation yield `(22,11)`. | Closed |
| P2-1 | Prioritize used import | Untaken earlier reader leaves 22 on both engines and Lean. | Closed |
| P2-2 | Inherit ancestry | Generated and authored `pass` reopen and Lean proves equality. | Closed |
| P2-3 | Preserve executable syntax | Both equations check for `x._`, original inserted local row `[2,3]` and exception handler. | Closed |

## Changed-range analysis

The paired range adds binding callbacks, identity propagation, edge forwarding, pending-only resolution, hygiene reservations and syntax-preserving opening. It closes the original architectural reopening defect. **New architectural roots** are missing parent-specific resolution for pending demands and inferring identity participation from spelling. The remaining findings have localized remedies, including safe source-only refusals. No unauthorized component expansion was identified.
