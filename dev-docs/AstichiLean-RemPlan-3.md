# Astichi Lean local remediation 3

Both reviewers at `1a1fe15bbe254a17cb573fd5aaa29dab6199b6b2` closed prior findings, classified new failures as local and identified no new architectural cause. This final round is limited to local corrections to the existing name linkage, specialized sorting path and graph machine. No new public contract, dependency or sibling change. The user requested valid open composition and confidence in the graph proof. The same reviewers will check the new witnesses and the changed range. Any architectural finding stops this round.

| IDs | Correction | Closure check |
|---|---|---|
| Code P0-7 | Mask names at the target row, preserve explicit outer references inside child-owned comprehensions. | Both orders read the enclosing 7 twice, preserving the earlier row witness too. |
| State P0-5 | Carry inherited supplies through intermediate inserts, delaying default name selection. | Nested binding yields 24 in each order and matches Astichi. |
| Code P2-9, State P3-4 | Limit key reads to the key closure and require initialized diagnostic locals. | Missing names and stray lambda reads before and after push fail proof. |
| Code P2-10 | Distinguish the witness slice from invalid subscriptions. | Null index and zero step fail proof. |
| State P3-5 | Restrict rendering to the diagnostic witness. | The mutating generator within traversal fails proof. |
| Code P2-11, State P2-5 | Reserve the sort keyword. | Reject direct and late duplicate keys. |
| Code P2-12, State P2-6 | Use existing argument expansion for forwarded positional input. | Emit a variadic sort and check valid and invalid arities. |

Blind convergence covers lambda scope, duplicate sort keywords and variadic forwarding.
