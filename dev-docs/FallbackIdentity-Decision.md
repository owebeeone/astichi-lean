# Review decision on physical insertion identity

18 December 2026

**NO-GO for general composition and for fallback forwarding under reuse.**
The original single-owner discarded-default regression passes. A surviving
outer owner can still disappear when the same template supplies two nested
insertions. Reducing this to a defect in how Lean emits names would miss
the corresponding wrong executable result on both engines.

## Reviewed revisions

| Repository | Before | Reviewed |
|---|---|---|
| Astichi | `4015098e9c7f00f9e355d4a39636a7cb606340e8` | `f0bed2a4f02f6c67374658c15e9947f530f49753` |
| Astichi Lean | `535e57d85abc2b2c1d90146c3d16c5a4452c5588` | `8f2a465db4fbc1f8c3de6401a949f7feaaf4ac96` |

The [review brief](FallbackIdentity.md) includes the changes in the
early partial Astichi commit `2065d33`. Read the [Code and Surface
report](FallbackIdentity-ReviewCode.md), [State report](FallbackIdentity-ReviewState.md)
and [dispositions](FallbackIdentity-RemPlan-1.md) together. Both reviews
used the same pair independently.

**Both reviewers returned NO-GO.** Counting overlaps once gives
three P0 and eight P2 findings against this change, plus one P3
documentation issue. Both independently reproduced the lost enclosing
supplier, a discarded definition rewriting an external read, two
expansions sharing a path, duplicate declined steps passing replay and
both native reporting defects. Code classified edge versus expansion
identity as a new architectural issue. State linked it to the split
between recorded and operational identity. Neither identified a third
new architectural cause. The historical ledger stays separate.

## Where the architecture breaks

[The paired experiment](FallbackIdentity-Probes.md) needs only a host,
two copies of one bound layer and a reader. Each layer supplies an explicit
cost-to-price binding through its default. Replace the inner default.
A fresh copy returns 41. Reusing the bound object returns 7. This happens
with or without a saved stage.

| Stage | What the trace shows | What is missing |
|---|---|---|
| Inventory | Distinct insertions. A is live, B is discarded. | Nothing further is needed to distinguish A from B in this example. |
| Forwarding | The direct reused case reports B twice. Staged reuse reports only B. | A distinct application for A. |
| Verification | Both reported denials are locally justified. | A check that the full ordered route from the reader through eligible owners was followed. |

The shared Astichi implementation still collapses occurrences in two places.
In `src/astichi/path_resolution.py`, `AddressableShell.forwarding_steps`
deduplicates by the request object. That suppresses a real application
alongside synthetic aliases. In `src/astichi/materialize/branches.py`,
`Selection._walk` indexes owners by that same object. A nested copy
overwrites its enclosing copy. The outer path is then unavailable to
`_resume`. The observer consults this index when it attributes attempts.
The direct two-swap case returns the expected 11 while incorrectly citing
the same owner twice. Saving the pair before adding the reader exposes
the lost swap and returns 22.

[The consumer](../src/astichi_lean/selection.py) checks membership and
eligibility for the steps that arrive. Its finite replay can accept a
proper subset of a required route. The review theorem
`survivingOfferMissed` uses the existing generated support predicate to
show the outer offer is eligible while both recorded steps are declined.
The other four theorems establish differing results in the generated
models. Direct execution confirms the discrepancy in Python and native
mode. No inference about arbitrary Python follows from these proofs.

## Gates and limits

On the committed pair under Python 3.14.3, Astichi passed 2,789 tests
with 15 skips, one expected failure and 30 deprecation warnings. Astichi
Lean passed 61 tests. The standard examples produced byte-identical
Lean and matching trace digests across both engines for 152 programs
and eight expected refusals. Lean checked both modules with warnings
fatal and Leanchecker replayed them. The additional review used 27
programs per mode and a separate checked Lean module. Python and native
share forwarding, so parity is evidence of agreement only.

The original single-owner reader now returns 7 with the declaration
discarded and 41 with it retained. Replacing the default directly
with an outer pass or import reader also gave 7 on both engines.
These successful controls and the recorded failure can coexist.

## Additional confirmation after the reviews

Using the same nested case with a temporary generated AST cache, warming
it with the shared owner first made the fresh control read cost instead
of price. Reversing the order made the shared version read price instead
of cost. Both modes reproduced this. The bug changes what runs, even
when observation is disabled.

I also reproduced the two distinct import failures. An import below
an ordinary conditional inside a replaced default incorrectly supplied
an outer read. An import in a discarded nested class or function rewrote
an ordinary enclosing read. Both engines emitted `return y` in all three
cases instead of `return x`.

In a native process outside the pytest fixture, a pair of sibling defaults
gave selection counts of two in the native snapshot and zero in the
paired lower projection. Replacing one gave one versus zero. Replacing
the enclosing default in a nested pair also left one native selection,
even though no default survived. Passing the original parity suite does
not establish production plan parity.

## Recommendation and authority

Keep the observer. Move the distinction between a template, a real
insertion and a wrapper into the decisions Astichi executes. At the
point where an insertion expands, give each real use its own identity.
Resolve against the ordered physical owners of the reader. Derive the
observer events from that same route. Require completeness against the
declared wiring in the regression checks. A test that asks only whether
each reported step is sensible can miss an omitted step.

The operator authorized commits and review. The Astichi repository
requires separate direction to implement newly discovered fixes during
review. The [proposed remediation](FallbackIdentity-RemPlan-1.md) records
the closure conditions. No remediation round, release, push or change
to YIDL or Lifecycle occurred.
