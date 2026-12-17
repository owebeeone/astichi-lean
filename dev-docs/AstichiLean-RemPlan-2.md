# Astichi Lean remediation 2

The independent re-review at `ec5ff9aa84f6f2ef96bfe5a9b35f4256441bf68b` closed the original witnesses. Both axes returned NO-GO. The two distinct new architectural causes identified by the reviewers are missing test semantics and missing name resolution in open terms. Both affect the original open-composition requirement. Correct these within Astichi Lean. Only the existing package, its examples, tests and developer documents are editable. Keep the clients and dependencies read-only. No new prerequisite is required.

| IDs | Disposition | Closure test |
|---|---|---|
| Code P0-4, State P0-3 | Represent expression contributions in test and value contexts. | Apply the open predicate with a stateful truth test and compare return and call count to filled and materialized code. |
| Code P0-5 | Supply an enclosing name environment for outer reads. | Read 22 instead of 11 through the named import in all three forms. |
| Code P0-6, State P0-4 | Give comprehension locals precedence over enclosing bindings in filters and results. | Repeat both orders with outer 7 and 99, comparing to Astichi. |
| Code P2-7, State P3-2 | Reject unavailable root reads in callbacks. | Inject the loop and comprehension separately. Both must fail the graph proof. |
| Code P2-8 | Preserve the port and argument lane before deciding whether a keyed sort is direct. | Insert a single argument and compare with the materialized call. |
| State P2-4 | Negate a computed operand in value context. | Distinguish one truth call in a guard from two when returning the negation. |
| State P3-3 | Read the flag from current state. | Insert the post-write failing conditional and require proof failure. |
| Code P3-2 | Avoid copying the continuation into both branches. | Bound growth on 14 nested disjunctions. |

Blind convergence covers the predicate, row shadowing and unavailable callback roots. Re-run the full evidence suite. Fresh same-axis reviewers must inherit the closure checks because the Lean interfaces change. This is the second remediation.
