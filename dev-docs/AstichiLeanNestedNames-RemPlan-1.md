# Nested names remediation 1

Both reviewers closed the original emitter witnesses at
`924ed141398d51b33dbe6765f19fafd8804457a4`. Each found a false
composition during insertion into an argument payload, using different
argument forms. State also found premature row capture. These are two
local causes in the existing scope logic.

| Finding | Disposition in the single patch | Closure test |
|---|---|---|
| [Code P0-9](AstichiLeanNestedNames-ReviewCode.md) | Keep the payload's imports when entering a comprehension. | The keyword payload bound to `renamed` must have no free x and return `[[23],[23]]` in both fill orders. |
| [State P0-8](AstichiLeanNestedNames-ReviewState.md) | Apply the same correction to the shared argument scope. | Passing a positional singleton to the extracting function must give `[23,23]` in both orders. |
| [State P0-7](AstichiLeanNestedNames-ReviewState.md) | Distinguish row locals that shadow a declaration in this part from explicit outer reads that can still receive an ancestor's name. | The mixed middle and leaf in a row must give `[45,45]` for `renamed` with all assembly orders. Keep direct row masking and child-owned row controls. |

Check each case against independent application and the executable tree
materialized by Astichi. Run the prior controls, package matrix, survey
and graph regressions. Preserve the explicit name convention for any
unresolved outer read. Only Astichi Lean changes. The user authorized
this scope in the [review brief](AstichiLeanNestedNames.md).
