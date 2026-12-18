# Design decision on composition laws

18 December 2026

**GO for the [design](CompositionLaws.md) at Astichi Lean
`c909bea1baf0c9e3cfef2bf4944dd6be32c45e66` against Astichi
`eef76bd8e8633b330486623e7da2617a0a8acf66`** after the independent
[Consistency and Surface](CompositionLaws-ReviewConsistency-1.md) and
[Safety](CompositionLaws-ReviewSafety-1.md) reviews both reported GO.
The reviewed text retains its draft heading for traceability.
**The runtime remains NO-GO.** This decision authorises no code or
format change. It accepts the rules as a basis for planning.

## What changed

At `38d71fa799791c7e0b61155e0036fde1f173e830` both initial reviewers
independently identified the same two gaps, through different programs.
The [revision plan](CompositionLaws-RemPlan-1.md) merges four P2 reports
into two decisions and retains the P3 collision control. One combined
design revision was sufficient. The replacement reviewers replayed
the witnesses on both engines and closed every design finding.
No second revision was needed.

* First determine which contributions are active. Among the surviving
  choices an explicit owner mapping takes priority over an implicit
  same-key local. A private writer must not capture that mapping.
* A new compilation can use the visible ports in a saved body. A claim
  that the original wiring survived needs earlier facts to compare.
  Even ordinary parameter lists can hide a previous substitution.
  Refuse a historical claim from legacy text alone.

The original [five P0 and two P2 cases](CompositionObserver-Decision-2.md)
stay open. The tests proposed in the design take their expected bindings
and order from the author's inputs. The producer can then be challenged
even if the two engines and the Lean model all agree.

## Additional independent expectation

The owner ran a read-only check after settling the draft. With Lean
4.37.0, Python 3.14 and the producer used in [probe A](CompositionLawsProbes.md),
the same observed program gave these results in both modes.

| Shared swap owner | Binding law | Generated model and Python |
|---|---:|---:|
| Two insertions, one build | 11 | 11 |
| Two insertions, cut before leaf | 11 | 22 |
| Three insertions, cut before leaf | 22 | 22 |

For reproduction use probe A with all bits set and reuse enabled.
Wrap each build from before binding in
`astichi.observe(CompositionObserver(function="fn"))` and pass
`b.build()` to `run.finish`. Append the resulting assembly definitions
to the Lean prelude with `initial` mapping x to 11 and y to 22, as in
[the parity example](../examples/composition.py). Label the second
assembly `swaps2True`. The following two additional claims both
checked with `lean --stdin -DwarningAsError=true` in both modes.

```lean
open AstichiLean in
example : (swaps2True basic initial).1 = .error (.returned (.int 22)) := rfl

open AstichiLean in
example : (swaps2True basic initial).1 ≠ .error (.returned (.int 11)) := by
  intro h
  cases h
```

Changing the first equality to 11 failed at that equality. The checked
inequality gives stronger evidence than a failed proof attempt. The
whole-module default with `v = 1` also compiled. The conclusion concerns
this supplied model and input. Lean accurately describes the bad
composition. The independent owner sequence is what exposes it.

The owner also repeated the [equal-priority example](CompositionLaws-RemPlan-1.md)
under observation with `order=0` on both additions. In both modes Lean
checked the observed return of 1 directly, 2 across the in-memory cut
and 2 after reloading the intermediate source without provenance. The
first registration must win under L1. Even a perfect name resolver
would leave this failure, since the two payloads use no names.

## Additional runtime observations outside this change

Both re-reviewers independently found a discarded fallback still
supplying a binding. The owner reproduced both variants in Python and
native modes. Given global `y = 22`, bind `x → y` on this host.

```python
def fn(x):
    with astichi_hole(a) as astichi_fallback:
        v = astichi_pass(x)
    astichi_hole(b)
```

Fill `b` with `return astichi_pass(x, outer_bind=True)`. With the
fallback active, `fn(7)` returns 22. Replace `a` with `v = 0`. Under
L2 and L4 the only live supplier is now the parameter, so the expected
result is 7. Both modes still return 22 and the observer still links to
the discarded supplier. The same discrepancy occurs with no `b` and
the reader replacing `a` directly. This blocks a general claim about
active suppliers. Test selection before forwarding, including a control
where a second live pass legitimately keeps the redirect.

For the one-hole host before binding, `describe().identifier_demands`
was empty in Python mode and included `x` in native mode. This is a
confirmed inventory difference. Whether dormant sites belong in this
particular public inventory needs clarification. It could affect
introspection clients. Compare the public inventory and internal
bindable sites separately. Neither the difference nor the runtime
failures block the present design review.

## Next decision

Start with an executable reference for selection, tie order and ordered
owner applications in the existing parity harness. Require the current
defects to fail against it **before** changing lowering. Use the existing
witnesses as regression inputs. Defer expanding the serialization format
until there is a decision to support historical continuation from saved
source alone. The independent checks and broader generated search are
still proposed work.
