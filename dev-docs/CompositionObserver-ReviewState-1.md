# CompositionObserver — STATE-AXIS REVIEW 1

**Review object:** Astichi `5ad4927fc3508a4e0d5b8b3f3e893ee6ef7290d5` and Astichi Lean `af818c24fcdc7783606fddbdcb306f85b967c7a7`, including `dev-docs/CompositionObserver.md` (DRAFT).  
**Baseline:** Astichi `0619491c517075483eef96ad47fd677c7af177a7`, Astichi Lean `ba3fc9d970a6c086b3d4da8e9631b0ae0eb008e1`. Committed diffs and matching sources.  
**Date:** 18 December 2026  
**Axis:** Binding identity, staged ownership, lifecycle, recovery and proof correspondence. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — four P0 and one P2 findings block.

## Prior-finding closure table

Fresh State reviewer. Each original witness was rerun.

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-1 | Resolve at parent | Both parent orders, import/pass, staging and reload preserve 11 and 22. | Witness closed |
| P0-2 | Check native overlay | Local pass returns `(5,22)` through reload and Lean. | Closed |
| P0-3 | Preserve empty bind | Both empty forms reject sequential overlap. Simultaneous swap succeeds. | Witness closed |
| P0-4 | Refuse private collision | Both pass spellings and binding orders refuse. Shared import permits 5. | Witness closed |
| P0-5 | Refuse forwarding guesses | Imported host refuses both orders. Observed value 22. | Witness closed, variant below |
| P2-1 | Select occurrences | Identity and rename link suffix only. Repeated insertion preserves both copies. | Witness closed |
| P2-2 | Refuse erased history | Prebound and inserted inputs refuse after materialization in both sessions. | Closed |
| P2-3 | Exclude recursion | Recursive finish rejects, one result publishes, fresh session succeeds. | Closed |

## Changed-range analysis

Since `f7f0661` / `7c73073`, shared selection, supplier chains, cache manifests, lifecycle guards, lexical reservations and Lean evidence address the dispositions. Indexed live bodies implement the separately authorized placement correction. The findings below are local manifestations of previously identified ownership, identity retention and source-resolution issues. **No new architectural root identified.**

## 0. Evidence base

Verified HEADs before and after. `cmp` matched changed Astichi sources against the isolated producer. Read authoritative Astichi documents, requirements, DRAFT, checkpoint, decision, remediation plan, prior State reports and changed implementation.

Python 3.14.3 selected `python` and `native-rust`. Both `examples/composition.py` runs passed `lean --stdin -DwarningAsError=true` with 141 programs, seven refusals and identical event digests. Independent probes below ran on both engines. Lean checked the reported wrong values.

## Problem, requirement provenance, and scope

The user requested actual binding decisions, preserved identity, single substitution, parity and exactly-once staged placement. Requirements 4–7 and the function contract require retaining completed wiring and refusing unsupported guesses. Local producer corrections and source-only refusals suffice. Existing shared lowering works. No dependency or infrastructure prerequisite emerged. YIDL and Lifecycle remain reference-only. No unauthorized expansion identified.

## 1. Findings

### [P0-1] Staged forwarding collapses distinct insertions

Astichi `path_resolution.py:392–399` deduplicates supplies by request identity. Insert one piece containing imports `x,y` and hole `a`, bound with the simultaneous swap, as A inside `fn` and again as B inside A. Fill B.a with `return astichi_pass(x,outer_bind=True)`. One build returns 11. Saving before filling `Saved.H.A.B.a` returns 22. Independently binding B restores 11. Deduplicate synthetic aliases only. Require 11 across staging, reuse and reload, retaining the synthetic-wrapper control.

### [P0-2] Sibling writers capture explicit reads

Astichi `hygiene/api.py:1071–1105` restricts reservations to the function-owning scope. Into `def fn(): astichi_hole(a)` insert `renamed=5`, then separately `return astichi_pass(x)` bound to `renamed`. Global 22 becomes 5. Reverse order raises `UnboundLocalError`. An imported reader can instead raise `NameError`. Reserve actual suppliers across sibling insertions. Require 22 in both orders and 5 only with sharing.

### [P0-3] Recompilation permits repeated substitution

Astichi `model/basic.py:442–457`, `materialize/api.py:5427–5449`. Bind `x="y"` in `return astichi_pass(x),astichi_pass(y)`. Direct `y="z"` rejects. Emit and recompile as `astichi-emitted`, then repeat. Both operands become `z` despite the first marker’s `bound=True`. Lean checks `(33,33)`. Respect serialized completion during selection. Require refusal or `(22,33)`.

### [P0-4] Source-only forwarding misses pass suppliers

Astichi Lean `resolution.py:437–452` checks `scope.incoming`. In `fn`, place `v=astichi_pass(x)` before hole `a`, bind `x="renamed"` and fill with `return astichi_pass(slot)` independently bound `slot="x"`. Observed execution and Lean return 22. Both source-only binding orders prove 11. Include pass suppliers or refuse both derivations.

### [P2-1] Edge overlays erase predecessors

Astichi `materialize/api.py:1172,1277–1288,1518–1537`, `observation.py:167–175`. Insert that independently bound child into H declaring `astichi_import(x)` and hole `a`. Apply `Top.v.add.H(arg_names={"x":"renamed"})`. The surviving redirect reports neither predecessor nor supplier. Binding H first or staging the child preserves both. Refresh links after placement and derive forwarding explicitly, or refuse. Require the child origin in all three forms.

## 2. Invariant analysis

Repeated branch builds placed exactly two returns yielding 42 and 17. Cache keys distinguished exchanged owners and repeated consistently. Replaced operands, cancellation and failed callbacks refused. Lean checks selected equations and machine-parametric assembly equality. Producer selection and hygiene remain trusted.

## 3. Risks and next action

Remediate these five witnesses together and repeat independent parity checks. No general Python proof is required.
