# Resolution remediation 1

Both [Code](AstichiLeanNamePhase-ReviewCode.md) and
[State](AstichiLeanNamePhase-ReviewState.md) rejected `0cf4b21e1f98f10aa3afd1c3606c94a2331060c4`.
They independently reproduced four related problems. The original three
witnesses closed. The owner also reproduced the projection mismatch with
an inner conditional. These cases violate the existing independent
application and binding rules. One correction in the translator and its
tests is sufficient. No client changes are authorized or needed.

| Finding IDs | Disposition | Closure test |
|---|---|---|
| Code P0-22, State P0-24 | Preserve comparisons of unresolved keyword and receiver names in the resolved call. | Compare independent application, binding and materialization for equal and unequal names. |
| Code P0-23, State P0-23 | Pass residual argument lanes into sort selection. Prevent opaque argument contributions from silently adding a specialized key. | Compare empty positional, keyword and combined contributions in both orders. Reject opaque keys in combined and keyword payloads. |
| State P0-25 | Interpret text attribute inputs on the sorted path. | Supply the same attribute to the independent and bound versions and compare with the executable tree. |
| Code P2-21, State P0-21 | Check resolved parameter spellings against visible shell imports. | Both orders of binding the parameter and the import to the same spelling must block emission for empty and singleton inputs. |
| Code P2-22, State P0-22 | Keep enclosing binder constraints with projected bodies. | Reject the collision before and after projection of the body or inner branch. Retain a distinct-name control. |
| Code P2-23 | Keep erased identifier arguments live in Lean. | Open a sort with the same symbolic binder and receiver under warnings-as-errors and apply it independently. |

Use replacement reviewers if shared interfaces or the reviewed call graph
change. Retain the [original checks](AstichiLeanNamePhase.md).
