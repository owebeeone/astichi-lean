# Binding identity remediation 1

The [Code](AstichiLeanBindingIdentity-ReviewCode.md) and
[State](AstichiLeanBindingIdentity-ReviewState.md) verdicts on
`6815ce63c59be3427cef9d4c22ac5fe5c5212da2` are **NO-GO**.
Both axes closed their inherited blockers. Three findings converged
independently. All fall under the [authorized binding correction](AstichiLeanBindingIdentity.md).
The fourth concerns row binders. These are local gaps in the live suite
check. Preserve the public API and the existing environment model.
The added provenance of an already bound pass affects the internal
representation, so use fresh independent reviewers.

| ID | Disposition | Closure test |
|---|---|---|
| Code P0-30 | Include ordinary supplied writes in owner comparison. | Import and write 1, then return a nested ordinary read plus one. Reject ambiguous wiring and check the client's 23. |
| State P0-30 | Apply the same rule to the other initial value. | Write 5, repeat the nested control with explicit pass and require 6 only on that path. |
| Code P0-31 | Retain the contributor of the operand. | Reject the ordinary inline read plus explicit pass. Python raises a name error. |
| State P0-31 | Distinguish the inserted expression owner from the enclosing writer. | Reject an inserted ordinary read plus one in either order and under projection. |
| Code P0-32 | Collect class header reads even under an untaken branch. | Reject a private write competing with the earlier base. Check the client's 22. |
| State P0-33 | Include a later class base in the same analysis. | Reject the same collision with the return before the class. |
| State P0-32 | Include comprehension targets in the hygiene check. | Reject competing private and row bindings. Check the executable tree returns [6] and the noncompeting control returns [18]. |
| Owner A | Include class suite reads in the enclosing collision domain. | In a slice preceding a class that reads the destination, Lean previously gave 5 for z against 22 on the materialized tree. Require rejection. |
| Owner B | Compare independent ordinary reads and parameters too. | Astichi freshens the free read in an inserted clause referring to parameter flag. Require an explicit pass for sharing. |

Repeat the installed tests, the live Scope fixture and graph regressions.
The previously recorded P3-3 output-growth observation remains separate.
