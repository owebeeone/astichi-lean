# Nested name composition

## Review scope

The user asked to “fix the remaining composition defect, commit it and
put it through another review loop.” The original requirement was to
generate Lean from each composable, including open holes, and compose
those representations as the holes are filled.

This focused acceptance review starts at
`3d9363773b4bf892d06abe8093a955d3c34498ff`. It covers the Astichi Lean
emitter, affected proof consumers, examples, tests and documentation
in this repository. Astichi, YIDL and Lifecycle supply reference inputs
only. The two reviewers assess code and state independently. The earlier
[checkpoint](CurrentProgramCheckpoint.md) records the prior package review.

## Required result

[Code P0-8](AstichiLean-ReviewCode-3.md) and
[State P0-6](AstichiLean-ReviewState-3.md) found the same error.
The [old reproduction](NestedNamesFinding.md) shows that the emitter
could replace a nested outer read with a constant name while still
accepting a different name from its caller.

Filling a hole does not resolve an outer name by itself. Composition
already links visible imports, exports and row locals. The emitter must
preserve every remaining free name, even when it occurs only in a leaf.
A matching name supplied to each independent definition must give the
same result as the composed definition. The [API notes](../README.md#plugging-independently-generated-terms)
explain how to request the original spelling explicitly.

| Input with x = 11 and renamed = 22 | Previous | Required |
|---|---:|---:|
| Explicit parent import and child read | 11 | 22 |
| Only the leaf reads x, then two increments | 13 | 24 |
| Middle and leaf both read x, then one increment | 34 | 45 |

## Acceptance evidence

* [Regression tests](../tests/test_review.py) check those values and
  distinguish two independent free names. Lean must reject the old
  assertions of 11 and 34 for the renamed reads.
* [Scope comparisons](../examples/scope.py) check each intermediate
  application for arbitrary machine and name arguments. They compare
  binding before, between and after the two fills as well as inserting
  a prefilled middle into an open or already bound parent. The concrete
  reference comes from Astichi's executable tree. Host and child
  comprehensions exercise different shadowing rules.
* The [guard example](../examples/Guard.lean) applies the real comparison
  fragment to two setter locals. Exercise both rejection and an active
  edit so the latter actually evaluates those reads.
* Repeat the [package and survey checks](../README.md#reproduce),
  including the graph controls. The existing graph proof is a regression
  check. Its [scope and assumptions](CycleProofAssessment.md) are unchanged.

These checks cover the reported forms. Client-provided hygiene and
agreement of independently supplied arguments remain assumptions.
The materialized and composed paths share the lowering and Lean
semantics. This comparison cannot establish universal Python equivalence.
