# Final local resolution remediation

[Code](AstichiLeanNamePhase-ReviewCode-2.md) and
[State](AstichiLeanNamePhase-ReviewState-2.md) independently closed the
prior blockers at `1fc4fdc046bbd35adc33d3fa7d046aacf28c1971`. Both identified the named
slice mismatch. Both classified their new findings as local, allowing
one last bounded correction under the review-loop rules. This is a
single patch within the existing resolver, projection and regression tests.

| Finding IDs | Disposition | Closure test |
|---|---|---|
| Code P0-25 and State P0-28 | Record the checked suite for the block selected by name. Let the saved suite own its constraints through repeated projections. | An assignment outside a return slice still blocks emission in either binding order. Compare selection by name and by node. |
| Code P0-26 | For collision checks use a free outer reference's standalone spelling unless the parent supplies a different name. | Serialized supplier with an inserted assignment or parameter rejects the standalone collision. A distinct enclosing rename works. |
| State P0-27 | Include local directives when comparing contributed binders with the ordinary local spelling. | Reject both inserted assignments and parameters matching a local import source in both orders. Accept distinct spellings. |

These corrections address false composition within the declared scope.
No change to clients, the Lean interface or dependencies is needed.
Rerun the original gates and ask the same reviewers to check their
witnesses on the committed patch.
