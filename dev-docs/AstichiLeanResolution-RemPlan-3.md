# Name resolution remediation 3

At `1dcb9d62d8bb5e778506dcb2f47f9432f02b7819`, [Code](AstichiLeanResolution-ReviewCode-2.md)
and [State](AstichiLeanResolution-ReviewState-2.md) confirmed all earlier
witnesses. Both classified the remaining causes as local. They converged
on two causes independently. Use the final local correction round to
address these four causes within Astichi Lean. Keep the same client and
dependency boundaries.

| Finding | Disposition | Closure test |
|---|---|---|
| Code P0-18 | Retain the enclosing name declarations for selected subtrees and slices. | Project the assignment and the branch slice. Both must agree with the executable assignment and store `[10]`. |
| Code P0-19, State P0-18 | Apply the existing ordinary-name map to authored carrier syntax as well as inserted syntax. Keep explicit reads independently supplied. | Check both prefilled argument and clause carriers for an authored row giving `[23]` and an authored second read giving 34. |
| Code P0-20, State P0-19 | Use the existing resolved-callee dispatch in both directions for keyed calls. | Check both names, independent application, five orders, lookup failure and stateful lookup. For the builtin an empty input must give an empty result without any lookup. |
| Code P2-18 | Apply the existing signature validator to resolved parameter names on each edit. | All five orders and materialization must reject a duplicate lambda parameter. A noncolliding name stays valid. |

Recheck the wheel matrix and all earlier proof and fault controls. Use
a fresh review pair for the changed projection and late validation paths.
The review-loop cap ends this object after the re-verdict.
