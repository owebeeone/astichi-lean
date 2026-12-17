# Binding identity remediation 2

Both [Code](AstichiLeanBindingIdentity-ReviewCode-1.md) and
[State](AstichiLeanBindingIdentity-ReviewState-1.md) reported **NO-GO**
at `c8027c13c089739fafc304afa42478ed527ad8c6`. All prior blockers were verified closed.
Both found two ways the collector lost substitutions. Code classified
this as an architectural defect. The program owner independently
reproduced the child import failure with a host that also imports x.
These defects concern the requested binding correction and require no
client changes. Use a fresh pair after changing internal call paths.

| ID | Disposition | Closure test |
|---|---|---|
| Code P0-33 | Use the resolver's own environment at each lexical occurrence. | Reject both the inline competing row after writing 1 and the nested ordinary read after binding y. Check the client's [2] and 23. |
| State P0-34 | Retain the inline owner while applying the enclosing late substitution. | Reject the row and ordinary x+1 after writing 5. Compare with the generated [6] and name error. |
| State P0-35 | Evaluate a contributed import where it is declared. | Bind y to renamed before and after filling the writer. Reject the nested conflict while preserving a distinct destination. |
| Code P0-34 | Refresh all enclosing suites that share class hygiene. | Project the class body before and after adding the writer. Reject both collisions, retain a separate-name control, check the client stores 22. |

Repeat focused projection and identity checks, Scope, wheel and full
client validation. The [original brief](AstichiLeanBindingIdentity.md)
and its boundaries still apply.
