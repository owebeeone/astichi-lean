# Fallback identity review dispositions

18 December 2026 · **Proposed correction, awaiting implementation direction**

The [Code](FallbackIdentity-ReviewCode.md) and [State](FallbackIdentity-ReviewState.md)
reports both reject the [reviewed pair](FallbackIdentity-Decision.md).
This is the first implementation review of the new interface. No
remediation revision has been submitted. The Astichi review rule keeps
the runtime unchanged until the user requests a correction. This file
records possible changes and the conditions for independent re-review.

## Scope and diagnosis

The operator requested persistent insertion identities, explicit selection,
correct handling of discarded sources and parity. Astichi owns expansion,
owner resolution, branch selection and faithful evidence. Astichi Lean owns
replay and rejection of inconsistent events. Both may use the existing
lowering and checker. No dependency, format migration, second complete
resolver or user-facing language change is a prerequisite. YIDL and
Lifecycle stay reference-only. Documented limitations of arbitrary
Python translation are separate from the reproducible failures below.

Six findings were independently reported by both axes. The 17 blocking
reports below reduce to 11 distinct issues in this gate. The P0s
describe incorrect programs. The P2s cover identity, replay and parity.
Code and State IDs refer to this round unless expressly marked prior.

| ID and reviewer references | Disposition and component | Required closure test |
|---|---|---|
| F1 · Code P0-1, State P0-1 | Open. Use an ordered sequence of physical owner applications for forwarding, retraction and resume. Collapse only aliases of the same occurrence. A shared request can appear more than once. Astichi must drive execution and observation from these same decisions. | Run [the reuse probes](FallbackIdentity-Probes.md) with both engines. For inner-only replacement require B declined then A applied, giving 41 across all cuts. Require two swaps to return 11 through distinct owners, one swap to return 22. Exercise the real cache in both warm-up orders and compare cold results. Equal keys are valid only for equal semantics. |
| F2 · State P0-2 | Open. Collect declaration sites through ordinary suites within their governing fallback. No declaration found cannot silently grant an unconditional supply. | Put the import inside an `if` within the default. With replacement require 11 through both engines and reload. Compare with the selected default and require accurate recorded ownership or explicit refusal. |
| F3 · Code P0-2, State P0-3 | Open. Prevent definition discovery inside the default from rewriting its enclosing function before selection. Preserve the guards of any dependent rewrite. | Compare imports directly inside the fallback and nested under a function and a class. With replacement require 11 for outer `return x`, retain `fn(x=11)`, and verify selected-branch controls, including reload. |
| F4 · Code P2-1, State P2-1 | Open. Allocate a distinct path per realized expansion. Keep the shared request and edge separate from the physical occurrences. | Put the same target in both arms of a conditional. Require two distinct insertion paths for the two gates and their readers, retained under a saved reuse. Allow shared template origins. |
| F5 · Code P2-2 | Open. Carry origins and placement paths on surviving nodes through splices before applying keep overlays. | Reproduce Saved.M.a with and without the keep overlay. Gate and return must share the Leaf path. Rerun the earlier relocated-return witness and ensure only the original use keeps the origin. |
| F6 · State P2-2 | Open. When removing administrative root shells, transport the collapsed prefix to later fills. | Require the same successful observed verification for zero, one and two redundant root wrappers with a late replacement. The target path must enclose the replacement. |
| F7 · Code P2-3 | Open. Publish declaration membership for unguarded and guarded suppliers. A rewritten reference alone supplies nothing. | Put `temp=x` next to a declaring import. Require exactly the declaration as an offer. Removing it must withhold the result. |
| F8 · Code P2-4, State P2-5 | Open. Reject duplicate operation applications within one physical use in the Lean consumer, including declined steps. | Duplicate forwarding on both input and rename records. Require refusal for replay and acceptance of distinct physical copies sharing a template operation. |
| F9 · Code P2-5 | Open. Distinguish visible replacement shells on fresh recompilation from the enclosing root event. No reconstruction of erased history is required. | Recompile a completed replacement of 0 with 42 with both provenance settings. Direct and rewrapped observations must agree on the visible branch and verify 42. |
| F10 · Code P2-6, State P2-4 | Open. Transport default status through deferred native template projection. | Run the sibling-default comparison in clean native processes using production settings as well as the test matrix. Expect two, then one, selected defaults on both plans and correct `describe()` values. |
| F11 · Code P2-7, State P2-3 | Open. Require all enclosing defaults to survive before the native plan marks a nested default selected. | With untouched nested defaults expect two selections. After replacing the outer default expect zero, including consistency with the builder observer and executable. |
| Code P3-1 | Nonblocking documentation follow-up. | Show whole-module and named-function projection in the README and check both in fresh sessions. |

F2 and F3 concern opposite mistakes. One loses the declaration and
grants authority anyway. The other exports a tentative rewrite before
the branch is known. F10 and F11 are distinct because a correct
projection cannot make a dead descendant live.

## Historical findings and review gate

The earlier [five P0 and two P2 cases](CompositionObserver-Decision-2.md)
remain open. The original [dispositions](CompositionObserver-RemPlan-2.md)
and closure tests still apply. F1 covers the swap mechanism. F5 overlaps
stale paths during a keep overlay. Keep private capture, function import
forwarding, ambiguous reload, symbolic-only replay and lost predecessors
on the historical ledger. They were rerun and remain material to the
general architecture. They are not reported as newly introduced defects.

If authorized, use one correction across the two repositories with a
single reviewed pair. Add the failing probes first. Require a complete,
ordered application record, including a reason to skip an owner. Test
unobserved execution as well as observation. Keep generated Lean outcomes
distinct from the independent expected results. Changes to owner or
expansion semantics require two fresh reviewers to retrace the original
witnesses and these controls. No finding is closed here.
