# Nested placement and binding review

18 December 2026

**GO for staged block placement. NO-GO for general binding correctness.**
The user requested a fix for the saved child under an ordinary function,
followed by review. The [Code](CompositionObserver-ReviewCode-2.md) and
[State](CompositionObserver-ReviewState-2.md) reviewers independently
accepted the placement correction at the second pair below.

| Review | Astichi | Astichi Lean |
|---|---|---|
| [Code and Surface](CompositionObserver-ReviewCode-1.md) and [State](CompositionObserver-ReviewState-1.md) | `5ad4927fc3508a4e0d5b8b3f3e893ee6ef7290d5` | `af818c24fcdc7783606fddbdcb306f85b967c7a7` |
| Focused placement recheck | `eef76bd8e8633b330486623e7da2617a0a8acf66` | `eeae6890c0c0e69889c63b6dc308fbb5b3de81e6` |

## What passed

The first pair corrected the missing insertion by using the bodies
already indexed during address resolution. The reviews closed the
counterexamples from the [previous decision](CompositionObserver-Decision.md).
Code P2-2 exposed a second way to miss the same hole. Recompiling the
partially built host left native lookup with a placeholder. The owner
also reproduced a cached branch returning 42 instead of 17 when only
address lookup was corrected.

The second pair resolves deferred syntax for descendant lookup and
cache keys. The independent rechecks verified both addressing forms
and both provenance settings, exactly one return, distinct cache keys
and correct results across repeated builds. The placement verdict
covers these operations. Recompiling source starts a new observation.

The [fixture and evidence](../VALIDATION.md#composition-observer)
cover 142 programs, seven refusals and 995 Lean checks, with identical
traces and modules across both engines on Python 3.12 through 3.15.
Leanchecker replayed the module. The full Astichi run passed 2,755 tests
with 15 skips and one expected failure. The focused 102 tests passed on
each interpreter. The final Lifecycle survey replayed five modules and
the generated cycle proof was byte-identical to the saved reference.

## What remains open

Both reviewers independently reproduced the first two failures below.
Counting those overlaps once leaves five P0 cases. Two P2 reports
describe different losses of origin information during edge overlays.
The [dispositions and regression tests](CompositionObserver-RemPlan-2.md)
map every ID, including the nonblocking P3 documentation issue.
Neither reviewer identified a new architectural cause.

| Originating IDs | Failure | Expected |
|---|---|---|
| Both P0-1 | Reusing one swapping piece twice gives 22 when staged and 11 when assembled at once | Two actual insertions apply two swaps and return 11 |
| Both P0-2 | A private sibling captures a bound read or leaves it unbound | The read sees external 22 unless the writer explicitly shares |
| Code P0-3 | An outer import in a function sees 11 where an equivalent pass sees 22 | Both see 22 |
| State P0-3 | Rebinding after reload changes both operands to 33 | Refuse or retain 22 in the completed operand |
| State P0-4 | A symbolic composition with a pass supplier proves 11 where the observed build returns 22 | Agree or withhold verification |
| Code P2-1 | A keep-name overlay assigns an origin to an unrelated read after insertion | Only the original read carries its link |
| State P2-1 | A name overlay loses the previous occurrence and supplier | Keep both links or refuse |

The owner reproduced the reused swap with exactly one return in each
tree. The operand changed, so counting statements alone cannot detect
the failure. The owner also reproduced sibling capture, the function
import discrepancy and the recompiled pair on both engines. Lean can
faithfully check a wrong producer decision. Continue to require independent
expected outcomes for the binding cases.

The user authorised placement and review. The Astichi review rule
requires separate direction for the remaining binding corrections.
YIDL and Lifecycle were read-only throughout.
