# Resolution remediation 2

The replacement [Code](AstichiLeanNamePhase-ReviewCode-1.md) and
[State](AstichiLeanNamePhase-ReviewState-1.md) reviewers closed all
first-round findings at `2b5a1ff8a66f8886e67677e90aab5d0eb142cf8d`. Both found the same
remaining blockers. These affect the existing live-hole, projection
and forwarding rules. They are local to the translator and its tests.

| Finding IDs | Disposition | Closure test |
|---|---|---|
| Code P0-24, State P0-26 and P2-9 | Use live statement and parameter bindings, including inserted parts, and carry the constraints for projection. Remove stale fallback facts. | Exercise inserted parameters and assignments in both orders and after projection. Distinct names remain valid. Replacing the default with `pass` must drop its identifier port. |
| Code P2-24 and State P2-10 | Inspect only the keyword lane when checking for an opaque key. Leave positional forwarding to ordinary spread handling. | Emit both literal and symbolic callees with variadic forwarding. Apply the open term to an empty keyword list and compare it to both binding orders and the executable tree. |

Code P3-3 is a separate nonblocking performance observation. The reported
six nested symbolic calls produce 1,337,973 characters. That increases
emission and checking cost without invalidating these checks. Sharing
the argument computation and measuring growth are possible follow-up
work. No dependency or production changes are required.

Run the focused regressions, the offline wheel matrix and the same survey
and fault controls. Re-review the changed representation with a fresh
replacement pair.
