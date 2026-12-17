# Astichi Lean name resolution

## Review brief

The user asked to “revisit the name resolution semantics, fix the four
remaining defects, commit it and put it through another review loop.”
The original requirement was “I want the Lean representation generated
from each Astichi composable, including its open holes, and composed as
those holes are filled.”

This focused acceptance review starts at
`2be969e2f9b673e70fa7a507c5ae9ea3f2068ab2`. The [last Code review](AstichiLeanNestedNames-ReviewCode-3.md)
and [last State review](AstichiLeanNestedNames-ReviewState-3.md) identify
the [four failures](NestedNameReviewFindings.md). The preceding checkpoint
is historical. This directive authorizes changes to the name semantics,
IR, Lean emission, proof consumers, tests and documentation in
`astichi-lean` only. Astichi, YIDL and Lifecycle supply reference inputs.
No changes to production clients, dependencies, the graph theorem or
workspace configuration are needed.

## What must agree

Compare the independent Lean applications, the prefilled intermediate,
the completed fragment and the translation of the real Astichi executable
tree. Matching inputs include the supplied name and which shell applies
a rename. Use distinct observable values for the two possible names.

| Prior finding | Acceptance witness |
|---|---|
| Code P0-12 | With `error` an object and `renamed` equal to 22, return 22. Delete the literal alias `x` and preserve `renamed`. |
| State P0-12 | Given the same outer read, the middle import rewrites the inserted target and returns `[10]`. A transparent middle returns `[23]`. Exercise explicit, serialized and API-bound reads. |
| Code P2-16 | The flat loop accepts symbolic targets. Return 1 both standalone and through an enclosing import. Store the first value in the resolved slot and the second in `z`. |
| State P2-7 | Imports in a class body supply both decorator and base holes. Every order closes without an extra argument. |

Use all five legal orders for the three-part chains and both orders
for the two-part loop. The [fixture](../examples/resolution.py) joins
the existing scope survey. Check both positive equations and deliberately
incorrect expectations. Retain the standard offline wheel, Lean replay,
graph comparisons and fault controls as regression gates.

## Resolution model under review

* Resolve explicit boundary reads against visible declarations. Include
  the header when entering a function or class and when revisiting it.
* Distinguish name nodes and parameters from raw string fields. Exceptions
  and declarations keep literal names. A definition can still take an
  explicit identifier slot. Flat unpacking uses the same name references
  as a single-target loop.
* A host binding applied before insertion can supply a read without
  rewriting the inserted row. A shell import receiving a name from
  outside after inline insertion can rewrite both. Preserve this fact
  when linking and apply it to ordinary names in the IR. Statement
  and parameter contributions begin fresh scopes. Argument and clause
  imports apply to assembled payloads. Local imports supply references.
  See [remediation 1](AstichiLeanResolution-RemPlan-1.md) for the
  closure criteria, including rejection of replaceable handler filters.
* The generated [independent interface](../README.md#a-rename-applied-after-insertion)
  takes a spelling map through `inScope` for contributions subject to
  that later rename. The same traversal instantiates ordinary names on
  emission from the filled IR. Existing calls without a late rename
  retain their argument lists. The [second remediation](AstichiLeanResolution-RemPlan-2.md)
  covers projected clauses, ambiguous carrier chains and keyed sorts.
  The [last local correction](AstichiLeanResolution-RemPlan-3.md)
  checks those same semantics on slices, authored carrier names and
  reversed substitutions. Check parameter uniqueness after substitution.

A matching application is a caller obligation when wiring terms in Lean.
The experiment assumes client hygiene, explicit wiring between siblings
and the supplied machine semantics. Conflicting nested imports remain
unsupported. Compare the executable tree for assemblies requiring client
renames. These checks cannot establish general Python equivalence.

## Reference inputs

| Reference checkout | HEAD |
|---|---|
| Astichi | `2cd743bb4e8d344c982cc249fb122d3374342b45` |
| YIDL | `f1ef88fb1ec6217f13391caf08d8a23bf153c11d` |
| Lifecycle | `e247dc9561c9480d6ef1d28079fd394f1659f515` |

Astichi and YIDL had pre-existing local edits. The survey used the
working checkouts. The two blind reviewers assess the committed package
and this draft against the user directive. The [checkpoint](CurrentProgramCheckpoint.md)
records the reviewed revision and the outcome.
