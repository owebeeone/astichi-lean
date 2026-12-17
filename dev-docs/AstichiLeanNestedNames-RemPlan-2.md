# Nested names remediation 2

[Code](AstichiLeanNestedNames-ReviewCode-1.md) and
[State](AstichiLeanNestedNames-ReviewState-1.md) verified the prior
witnesses at `554a41f8d353446f8b6c2b43f32f4cbe277a25c2`. They both
identified loss of a renamed row under a second row. Code classified
this as a new architectural cause, the first in this focused review.
The five findings identify four causes. Merge the corrections into one
patch within the [authorized scope](AstichiLeanNestedNames.md).

| Finding | Disposition | Closure test |
|---|---|---|
| Code P0-10 | Scope function-local import declarations separately from module substitutions. | Whole function and projected body must agree with Astichi and return `[23,23]` when observed with the sample closure. |
| Code P0-11 | Use the effective name for a comprehension binder and its reads in the Lean row machine. | A host row renamed to `renamed` and a child row named `x` over `[9]` produce `[[2],[3]]` in open and filled terms. |
| State P0-9 | Use the same effective row binding through inserted fragments. | Compare all five assembly orders and independent terms with the two-element child row. Expect `[[2,2],[3,3]]`. |
| State P0-10 | Keep outer references symbolic across intervening exports. | With local `x=9` and outer `renamed=22`, expect 45 from the mixed middle and leaf. Check ordinary import supply separately. |
| Code P2-13 | Replay the same declaration scope on descent into a prefilled clause as on direct insertion. | For a clause with an import and a hole inside a comprehension, both insertion orders must close, agree with independent application and match Astichi's emitted branch. |

An additional test during the same investigation found two independently
renamed imports on one ancestor chain. Astichi resolved the middle read
and the leaf read differently, as recorded in [validation](../VALIDATION.md#composition-checks).
Treat conflicting bindings as unsupported and preserve the insertion path.
Check matching names and separate siblings as controls.

Repeat the historical controls and package and survey gates. Use a fresh
review pair for the changed binding representation. Reference inputs and
external hygiene remain outside the editable scope.
