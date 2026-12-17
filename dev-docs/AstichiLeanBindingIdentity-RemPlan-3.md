# Binding identity remediation 3

[Code](AstichiLeanBindingIdentity-ReviewCode-2.md) and
[State](AstichiLeanBindingIdentity-ReviewState-2.md) closed the preceding
findings but reported **NO-GO** at `5f2d542ab1b06e5f068569e129bfad5f2b2230dc`.
Both found class-local declarations missing from the enclosing check.
Both classified all remaining causes as local. This final round uses
the existing lexical environment, owner path and parent frames. The
same two reviewers must verify closure. No public or shared interface,
platform, dependency or client changes are needed.

| ID | Disposition | Closure test |
|---|---|---|
| Code P0-35 | Apply class declarations during enclosing collection. | Check the unreachable class with an inline read of x, both control destinations and all five fill orders including return slices. |
| State P0-37 | Use the same class environment for direct imported reads. | Regress the six permutations of binding and filling two holes. With external value 22 reject the private capture that would yield 5. |
| State P0-36 | Follow the uninterrupted import chain rather than assuming a root owner. | Reject the missing intermediate import in five orders and projections. When the wrapper imports x, verify the client and filled terms both return 5. |

Repeat the same validation gates and conclude the review at this revision.
