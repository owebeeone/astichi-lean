# Binding review remediation 1

Initial tuple in [Code](AstichiLeanFunctionBindings-ReviewCode.md) and
[State](AstichiLeanFunctionBindings-ReviewState.md) received two NO-GOs.
Both reviewers independently identified sibling leakage, repeated
substitutions and the syntax lost by reopening. State classified the last
as architectural. Use replacement reviewers for the next revision.

| Finding | Correction | Required check |
|---|---|---|
| Code P0-1, State P0-2 | Refuse affected sibling source guesses. | Same piece with a sibling reading x. Check selection, full module and projection against the executable reading 22. |
| Code P0-2, State P0-3 | Apply overlapping identifier maps simultaneously and protect already resolved sites. | Swap x and y in functions and classes. Both engines before and after serialization and Lean must agree on 22 then 11. |
| Code P0-3 | Reserve actual class import reads. | Private and shared sibling writes followed by a pass see 22 and 5 respectively. |
| Code P2-1 | Validate final parameter names. | Snapshot and AST both reject duplicate renamed parameters. |
| Code P2-2, State P2-3 | Preserve expression and target syntax during opening. | Both equalities for `x._`, comprehension rows and `except BaseException`. |
| State P0-1 | Detect a pass alias colliding with a private assignment. | Both binding orders refuse private source guesses. Shared control and snapshot agree with execution. |
| State P2-1 | Give used explicit imports precedence over incidental preserved reads. | Earlier untaken reader leaves 22. |
| State P2-2 | Inherit placement for newly generated statements. | Comment-only suite reopens like an explicit pass. |
| Owner A | Preserve free reads in nested functions. | Private writer cannot supply an inner closure reading the import. |
| Owner B | Keep ordinary function parameter uses tied to the parameter. | A sibling `other(x): return x + 1` works after the piece binds x. |

One paired patch within the [original scope](AstichiLeanFunctionBindings.md).
YIDL and Lifecycle stay read-only. Keep the wrong-equation controls and
cycle regression. Prior verdicts remain historical until independently retested.
