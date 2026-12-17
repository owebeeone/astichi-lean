# Binding identity in composed functions

## Review brief

**NO-GO** after independent Code including Surface and State review.
See [the checkpoint](CurrentProgramCheckpoint.md) for the reviewed commits
and [open findings](BindingIdentityReviewFindings.md) for the two blockers.

The user authorized this correction following the [previous gate](NamePhaseReviewFindings.md).

> Okay, go ahead and resolve binding identity rather than just spelling, fix the two remaining defects, commit it and put it through another review loop.

The original requirement remains “I want the Lean representation
generated from each Astichi composable, including its open holes, and
composed as those holes are filled.”

Baseline `21d7e2012831620cab7661462dfdaf371b9c1e72`. Changes are confined to
the translator, tests, examples and documentation in `astichi-lean`.
Read-only references are Astichi `2cd743bb4e8d344c982cc249fb122d3374342b45`,
YIDL `f1ef88fb1ec6217f13391caf08d8a23bf153c11d` and Lifecycle
`e247dc9561c9480d6ef1d28079fd394f1659f515`. No production clients,
dependencies, workspace settings or graph theorems need changing.
The earlier Code P3-3 performance observation stays separate.

## What changes

The [binder collector](../src/astichi_lean/binders.py) records the
originating contribution of each lexical access in a definition. Its
identity is relative to the definition and follows the path of inserted
holes and ordinals. An explicit import links the access to a supplier.
[Resolution](../src/astichi_lean/resolution.py) uses that link before
checking whether distinct bindings would occupy the same storage key.
A projection retains excluded accesses and the owner of the selected
region so that late binding and further insertion can repeat this check.

Astichi owns assignment of private names. If different bindings would
collide, reliable storage keys must come from the client. The
[identity fixture](../examples/identity.py) demonstrates preserving an
identifier hole until that key is known. Independent Lean applications
still require the caller to supply the actual, compatible bindings.
This review concerns the supported source and projection interfaces.
General Python equivalence and verifying the Astichi allocator are
outside the gate.

## Acceptance tests

| Prior report | Required outcome |
|---|---|
| State P0-29 | Stop a private write from capturing the host's read of `renamed`. Reject unresolved collisions. With Astichi's private key supplied, independent terms, both fill orders and the materialized function agree on the return and `z` being 22. |
| Code P2-25, State P2-11 | The explicit writer updates the supplied destination. The following read plus one yields 2. Preserve a separate authored `x`, allow imported loop targets and keep rejecting unlinked shadows. |

Exercise named bodies, projections and late bindings. Run the
[validation suite](../VALIDATION.md) including the installed wheel on
Python 3.12 through 3.15, Scope with the real client, deliberate negative
controls and the existing graph regressions. The previous reproduction
script asserts the old failures. Use the new fixture to check success.
