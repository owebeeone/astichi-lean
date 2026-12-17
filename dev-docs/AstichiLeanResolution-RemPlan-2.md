# Name resolution remediation 2

[Code](AstichiLeanResolution-ReviewCode-1.md) and
[State](AstichiLeanResolution-ReviewState-1.md) confirmed the earlier
closures at `54be5371f2d2c792af979f49b5851f8ffa6b2bad`. Three distinct local
causes remained. All concern the existing requirement to compose
independently generated Lean representations. Keep the changes within
the Astichi Lean translator, its fixtures and documentation.

| Finding | Disposition | Closure test |
|---|---|---|
| Code P0-15 | Preserve late binding on the import declaration so extracting a clause body retains it. | Both `project` and named function projection must agree with the materialized branch before and after filling and binding, storing `[10]`. |
| State P0-16 | Preserve the separate shell spelling for independent application. Reject ambiguous completed carrier chains that overlap a different enclosing import. | An open prefilled payload must permit the read `renamed` and row `x`. Both carrier types must agree with the real `[23]` tree. Check both possible collapsed spellings fail closed in all six orders. |
| State P0-17 | Retain the resolved callee and lambda binding of keyed sorts and use an ordinary call for a renamed callee. | Independent and filled terms agree with the materialized call for arbitrary machines. Check lookup failure and an observable successful lookup. Keep the original graph module unchanged. |

Check the original four and the earlier closures again. These fixes
change how terms are emitted and when overlapping carrier applications
are rejected, so use a replacement reviewer pair. All clients and
dependencies stay read-only.
