# Final local correction for nested names

The [Code](AstichiLeanNestedNames-ReviewCode-2.md) and
[State](AstichiLeanNestedNames-ReviewState-2.md) reviewers agreed that
the earlier examples now pass at
`e28f79abd253e4964a67a0493931359028322bd7`. They classified the remaining
findings as local. Use the review loop's final local correction under
the [same brief](AstichiLeanNestedNames.md). No further round is available.

| Finding | Disposition | Closure test |
|---|---|---|
| Code P2-14 | Preserve an enclosing import when relinking a previously filled transparent block. Keep exports direct. | Compare every parenthesization of the four fragments for the pass and import leaves. Both must close and return 22. |
| Code P2-15 | Include the function's declarations when linking its parameter contributions. | Both binding orders and independent application match Astichi's parameter default `k=renamed`. |
| State P0-11 | Read Astichi's `bound=True` marker as a name still subject to enclosing substitution. | Compare the API-bound Astichi leaf and its serialized form against independent application and materialization. Expect 45 and reject 34. |

Keep the existing name-argument contract, replay all controls and review
the combined patch. The changed treatment of a serialized name can expose
a previously omitted argument, so fresh reviewers inherit the prior
witnesses.
