# Composition observer remediation plan 2

The [Code and Surface](CompositionObserver-ReviewCode-1.md) and
[State](CompositionObserver-ReviewState-1.md) reviews both report NO-GO
on Astichi `5ad4927fc3508a4e0d5b8b3f3e893ee6ef7290d5` and Astichi Lean
`af818c24fcdc7783606fddbdcb306f85b967c7a7`. All their previous witnesses
passed. Both classify the new failures under existing causes or as local
defects. The agreement on repeated insertions and private capture is
independent. Each row below is one disposition.

## Scope for this round

The user asked for the placement fix followed by review. Astichi's
review rule requires direction before implementing other findings.
The approved placement includes reloading the saved host before filling
its addressed child. Fix that failure in this round. Keep binding and
source-only changes as proposals pending separate direction. The broader
gate remains NO-GO even if the placement regression passes. YIDL and
Lifecycle remain reference-only.

| Report IDs | Disposition | Closure test |
|---|---|---|
| Code P2-2 | Correct native lookup of a reloaded descendant. A placeholder has no addressable children. Resolve the underlying tree when validating a descendant and use actual syntax for cache identity. | Recompile the intermediate stage with and without provenance. Use both fluent and explicit addresses. Expect exactly one return of 42 in both engines. Ensure a different staged branch reaches 17 with the same cache. |
| Code P0-1 and State P0-1 | Open. Distinguish two real insertions from the two wrappers of a single request. The owner reproduced one return in every build, with the wrong operand only for staged reuse. | Two swaps produce 11 whether the same piece is reused or separately compiled, before and after staging. Keep the single retained swap at 22. |
| Code P0-2 and State P0-2 | Open. Protect the external supplier in the function containing the inserted reader across sibling writers. | Both pass and import readers must return 22 regardless of private writer order and reload. A shared write must produce 5. |
| Code P0-3 | Open. Follow the supplying parent for an outer import declared in a nested function. | Compare equivalent pass and import variants with 11 locally and 22 at the parent. Require 22 in both. |
| State P0-3 | Open. Preserve the explicit completion marker on recompiled inputs. | After binding x to y and reloading, a subsequent y to z must refuse or return the pair 22 and 33. |
| State P0-4 | Open. Represent pass suppliers in symbolic forwarding or refuse the unsupported composition. | Both symbolic orders must either refuse or agree with the observed read of 22. |
| Code P2-1 and State P2-1 | Open. Reindex the surviving origins after a nested splice before applying edge overlays. Retain explicit forwarding links or refuse. | With a keep overlay, only the original return keeps its origin. With a name overlay, require both predecessor and supplier as for the direct and staged builds. |

Code P3-1 is nonblocking. A whole-module example would clarify the
projection default.

## Additional placement control

In an isolated trial, resolving the placeholder for address lookup alone
let both engines insert the return. With caching enabled, two reloaded
native hosts differing only in whether their branch executes got the
same key. The second returned 42 instead of 17. The opt-in cache must
describe the same concrete trees the build consumes. The change needs
no new dependencies, parser or alteration to normal lazy compilation.
