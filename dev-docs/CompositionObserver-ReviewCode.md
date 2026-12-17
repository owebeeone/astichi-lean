# CompositionObserver — CODE-AXIS REVIEW

**Review object:** Astichi `f7f0661ee5bc675a4b41734c3326ba7c4c7109db`, Astichi Lean `7c73073a9ca32f66953e16926f7d88276748e5ab`, `dev-docs/CompositionObserver.md` DRAFT, 18 December 2026  
**Baseline:** Astichi `0619491c517075483eef96ad47fd677c7af177a7`, Astichi Lean `ba3fc9d970a6c086b3d4da8e9631b0ae0eb008e1`. Read committed diffs and matching source files.  
**Date:** 18 December 2026  
**Axis:** Code, architectural correspondence, compatibility and Surface. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — five P0 and three P2 findings block. **Architectural verdict: partial.** The observer can catch a replay while origin links survive. The producer still loses ownership and can manufacture evidence from spelling.

---

## 0. Evidence base

Verified both `main` HEADs and parents before and after. Compared isolated Python and Rust sources with the checkout. Read the active instructions, public references, README, requirements, DRAFT, checkpoint, previous Code findings and remediation. Traced Astichi `frontend/api.py:237–252`, `model/basic.py:239–465`, `observation.py:108–253`, `materialize/observation.py:21–105`, materialization and hygiene changes, and Lean `observer.py:96–207`, `bindings.py:124–318`, lowering and resolution changes.

Ran in-memory probes with both engine selections and the fresh extension. `examples/composition.py` produced matching traces for 27 programs and seven refusals. Lean 4.37.0 accepted both modules and the prior-witness equations with `-DwarningAsError=true --stdin`.

## Problem, requirement provenance, and scope

The user requested actual binding decisions, corrected stitching and parity through Lean. The requirements specify simultaneous substitutions, explicit derivations, failure on missing evidence, private writer isolation and sibling reads. Astichi owns those runtime decisions and their provenance. Lean owns replay and safe refusal of unsupported source guesses. No independent verification of the allocator, proof of all builds or dependency change is necessary. Both repositories are authorized. YIDL and Lifecycle remain reference-only. The following remedies fit that boundary.

## Surface

Read both reference pages and the Lean README before implementation. The documented `observe` context, `CompositionObserver(function="fn")`, `finish`, snapshot and ordinary execution worked in a temporary process. Exiting removed the setup. No CLI or persistent installation is needed. One misleading recovery instruction remains under P3-1.

## 1. Findings

### [P0-1] A sibling can reapply a completed suffix substitution

Astichi `materialize/api.py:3515–3528,5121–5133` stamps a resolved boundary only when its destination is also a key in the current batch. Insert `if False: q=astichi_pass(y)` bound `y="z"` and `return astichi_pass(x__astichi_arg__)` bound `x="y"` into one function hole. With y=22 and z=33, ordinary Python returns 33, native 22. Python observation catches the replay. Native observation succeeds. The analogous suffixed import fails identically. Mark completed operands independently of future keys. Require both engines, observation, emission and Lean to preserve 22.

### [P0-2] Merged maps erase the immediate supplier

Astichi `materialize/api.py:1282–1289,1563,3370,5235–5246` leaves an `outer_bind=True` import pending while forwarding a pass immediately. Nest a function importing x as `renamed`, a wrapper importing x as `key`, then `astichi_import(x,outer_bind=True)` followed by `return x`. Both engines and Lean return 22 from `renamed`. Replacing the leaf with `return astichi_pass(x,outer_bind=True)` returns 55 from `key`. The sorted merged pairs collapse into one dictionary. Resolve both forms against the owning edge before flattening. Test both nesting orders and reverse the lexical order of the destinations.

### [P0-3] Empty external binding discards established wiring

Astichi `model/basic.py:247–253`, `observation.py:122–127`. Bind a function's import x to `renamed`, then insert `return astichi_pass(x,outer_bind=True)`. Adding `.bind({})` to the bound host changes 22 to 11 on both engines. Lean checked both results. In P0-1 the same operation on the reader also defeats the replay rejection, allowing Python's 33 through observation. Preserve the unchanged composable or carry its metadata and origins. Require identical execution and evidence with both `.bind()` and `.bind({})`.

### [P0-4] An explicitly bound pass permits private capture

Astichi `hygiene/api.py:1062–1081`. Bind `def fn():` with a body hole then `return astichi_pass(x)` to `x="renamed"`. Insert `renamed=5`. Both engines and Lean return 5 instead of external 22. The pass has no lexical identity in the layout. The separate question in `VALIDATION.md` conflicts with the explicit pass-only acceptance example in the requirements, line 107. Protect this resolved read against a private writer. Check 22 with one and two writers and retain the explicitly shared control.

### [P0-5] Source-only catch-all bypasses sibling protection

Lean `lower.py:93–134,196–212`. Let `side()` import `BaseException`, bind it to `KeyError`, and let `fn()` execute `try: raise err` with `except BaseException: return 7`. Both engines propagate `ValueError` supplied as `err`. The closed source projection still models a catch-all. Lean checked return 7. Observation safely refuses the typed filter. Apply the sibling check before specializing the handler. Require selection, projection and whole-source lowering to refuse this substitution while retaining a genuine catch-all.

### [P2-1] Identity substitutions invent input links

Astichi `observation.py:173–190` treats every unchanged matching spelling as substituted. With `def other(x): return x` and `def fn(): return astichi_pass(x)`, binding `x="x"` reports three substitutions, including the unrelated parameter and its read. Both engines reproduce this. Obtain affected occurrences from the resolver. Require only the pass operand to receive an origin, including under repeated insertion.

### [P2-2] Ordinary materialization silently removes history

Astichi `materialize/api.py:3673–3682`, `observation.py:122–127,226–238`. Finish the bound private-writer assembly directly and its function has one child. Finish `piece.materialize()` instead and both engines publish a plan with zero children and no binding origins. Mark erased evidence unavailable or preserve it. Test rejection or equivalent links for both direct and staged use.

### [P2-3] Piece-wide import protection stops at the declaring function

Astichi `hygiene/api.py:1062–1073,1135–1149,1163–1183`. Add a hole before `fn`'s return in the prior sibling witness and insert `renamed=5`. Both engines rename the imported read to an undefined generated name. Both assembly equations pass. Reserve actual imported reads in their consuming domain. Require 22 with this writer and with a module-level import.

### [P3-1] Supported ordering is unclear after immutable transformations

Astichi `model/basic.py:286–337`, `observation.py:122–127`. After an observed binding, `with_keep_names({"y"})` or a nonempty external bind can lose registration and advise starting observation earlier. Observation already began before compilation. Carry the links or identify the unsupported transformation and document the working order. Test the diagnostic on both engines.

## 2. Invariant analysis

The simple swap, explicit parent forwarding, reuse, cancellation, stale updates and fresh-run controls held. Lean stores early `BoundName` values by operation and path. It builds the open fragment from the normalized layout, checks supplied identities, then applies actual emitted spellings. Its two equations quantify over machines for that assembly. Neither establishes that a missing origin was unnecessary or that the producer selected the right declaration. Native swaps use the common resolver and both engines share materialization.

## 3. Risks and next action

Repair producer ownership and evidence continuity first, then rerun these adversarial cases alongside the existing fixture. Definition-time events for every hole kind and a general preservation theorem remain separate work.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-1 | Refuse sibling guesses | Original source selection, projection and module refuse. Observed and snapshot read 22. | Original closed, variants P0-5 and P2-3 |
| P0-2 | Simultaneous substitution | Function and class give 22 before and after serialization. Lean equations pass. | Original closed, variant P0-1 |
| P0-3 | Reserve class reads | Private and shared siblings give 22 and 5. Lean equations pass. | Closed |
| P2-1 | Validate signatures | Materialize, snapshot, executable and observation reject duplicates. | Closed |
| P2-2 | Preserve syntax | Comprehension, genuine `x._` and catch-all pass both equations. | Closed |

## Changed-range analysis

The paired changes add binding callbacks, edge forwarding, reconstructed placements, lexical reservation, signature checks and syntax-aware slots. **New architectural root causes** are the flattened supplier map (P0-2) and occurrence provenance inferred from tree differences and transient object registration (P2-1, P2-2). P0-1 and P0-3 expose local producer errors that interact with those weaknesses. The remaining findings concern local hygiene, source guards and diagnostics. No unauthorized component changes found.
