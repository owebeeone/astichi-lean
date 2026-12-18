# Recorded witnesses under the reference rules

18 December 2026 · **DRAFT for Phase 0 of the [evaluator plan](ReferenceEvaluatorPlan.md).**

Every case a review recorded, with the [rule](ReferenceRules.md) that
decides it and the outcome the rules give. The expected column is
derived from the rules and the author's wiring. It was not read off
Astichi.

The last column is what Astichi `aadca3dd5a44315f112d5ea505fa79a820c72a13`
does, measured on both engines on 18 December 2026. It is there to show
where the two agree. It is not the source of any expectation.

Values used throughout: outside `x = 11`, `y = renamed = 22`, `z = 33`,
`price = 41`. An argument for a parameter `cost` is 7.

## Cases the first version decides

| Case | Wiring | Rules | Expected | Astichi now |
|---|---|---|---|---|
| Discarded default, one owner | `def fn(cost)` holds a default with `pass cost`, bound `cost → price`, then a hole with `return pass cost outer`. Default replaced | S5, Q5, F3, F1.3 | 7. Route: the owner declined | 7 |
| Same, default selected | As above, default kept | F1.1, F2 | 41. Route: the owner applied | 41 |
| Second live declaration | As above, replaced, with another `pass cost` outside the default | Q5, F1.1 | 41 | 41 |
| F1 nested reuse | One bound layer as A and as B inside A, reader in B, B's default replaced | S1, F3, F1.1 | 41. Route: B declined, A applied | 41 |
| F1 both replaced | As above, both defaults replaced | F3, F1.3 | 7. Route: B declined, A declined | 7 |
| F1 saved | The nested reuse, saved before or after the reader is added | C2 | 41, same route | 41 |
| P0-1 swap twice | One piece bound `x → y, y → x` as A and as B inside A, `return pass x outer` in B, in one build and after a save | Q1, S1, F1.1, F4, C2 | 11. Route: B applied, A applied | 11 |
| Single retained swap | The same swap once, in a saved build that is inserted into another piece and saved again | F4 | 22. Route: one application | 22 |
| F2 conditional import | A default holds `if True: import x`, bound `x → y`. Reader `return pass x outer` beside it | Q3, S5, Q5, F3 | Selected 22, replaced 11 | 22, 11 |
| F3 nested definition | A default holds a function or class with `import x`, bound `x → y`. The host function then returns its own `x` | Q3, X5 | 11 selected or replaced. A parameter `x` keeps its name | 11 |
| F4 two targets | A function with the same hole in both arms of a conditional. One bound layer on that edge, a reader inside it | S1, F1.1 | 22 on either arm. Two layer uses, two reader uses, one route each | 22, two uses |
| F6 collapsed root | A sole root saved zero, one or two times, then its default replaced | C2, C4 | 11 each time. The replacement belongs to the default's own use | 11 |
| F7 supply sites | `import x`, `temp = x`, a hole. Bound `x → y`, reader in the hole | Q2, C4 | 22. One supply site: the import | 22, one site |
| F11 nested default | A default inside a default. The outer one replaced | S4, S5 | Neither is selected | Neither |
| Sibling private writer | `def fn()` with one hole. A private write of `renamed` and a reader bound `x → renamed`, in either order, as a pass or an import | F0, F1.4, X1, X2 | 22 in both orders | 22 |
| Explicitly shared writer | As above, the writer imports `renamed outer` and writes first | X3, X4 | 5 | 5 |
| Private writer at a saved hole | A saved child imports `x` bound `x → y`. At its hole: a private write of `y` and `return pass x outer`, either order | F1.1, F1.4, X1 | 22 | 22 |
| Parameter still wins | `def fn(renamed)`, a private writer and a reader bound `x → renamed` | F1.3, X1 | The argument | The argument |
| Function outer import | A host imports `x` bound `x → y`. A child function holds `import x outer` and returns `x` | Q3, F0, F1.1 | 22, as for the outer pass | 22 |
| Explicit wins over parameter | `def fn(x)` with `v = pass x` bound `x → y`, then a hole with `return pass x outer` | F1.1 before F1.3 | 22. Without the pass and its request: the argument | 22, argument |
| Pass supplier | A host with `v = pass x` bound `x → renamed`. A child `return pass slot` bound `slot → x` | F0, F1.1 | 22 | 22 |
| Edge redirect of a bound read | A child `return pass slot` bound `slot → x` inside H, which imports `x`. H is inserted with `arg_names x → renamed` | F5, F1.1 | 22. Route: one application at H's edge | 22. Observation refuses the build |
| Second redirect, direct | `return pass x, pass y` bound `x → y`, then `y → z` on the same piece | Q4 | Refused at bind | Refused |
| Bind selecting nothing | A function holding `import x outer`, then a request for `x` on that piece | Q4 | Refused at bind | Refused |

## The three open cases

| Case | Wiring | Rules | Expected | Astichi now |
|---|---|---|---|---|
| Outer import beside a same-spelled local | Outer imports `x` bound `x → renamed`. A child function holds `import x outer`, a local write of `renamed`, and returns `x` | F0, F1.1, X1, X2 | 22. The local keeps its own value | **11.** The import is left unredirected |
| A function's local and a read bound into it | The same child function, returning `pass k` bound `k → renamed`. A reader `import x outer` sits directly in its hole | F0, F1.2, F1.1, X1 | 22 for the return and for the reader | **Unbound local.** The local captures both |
| Bound import under a pass supplier, source only | The pass-supplier row above, with the child reading through `import slot` bound `slot → x`. Astichi Lean's source-only model | F0, F1.1 | Agree with 22 or refuse | Not yet run |

The first two follow from the decision on what a bound name denotes.
The existing binding-snapshot fixture expects the second and passes
only because its reader sits under an extra wrapper, after which
statement order happens to favour it.

## Recorded cases outside the first version

| Case | Why it is outside | Where it is checked instead |
|---|---|---|
| F5 keep overlay moves evidence | Keep overlays are later scope | Astichi `tests/test_observation.py` |
| F8 replayed forwarding step | A check on forged evidence, not on a composition | Plan step 4.1 |
| F9 recompiled replacement shell | Emit and recompile are later scope | Astichi `tests/test_observation.py` |
| F10 default status in native projection | An engine parity check with no composition rule | Astichi `tests/test_native_engine_occurrence_store.py` |
| Second redirect after recompile | Emit and recompile are later scope. The direct form is above | Astichi `tests/test_boundaries.py` |
| Source-only pass supplier | A property of Astichi Lean's source-only resolver | Astichi Lean `tests/test_review.py`, then plan step 4.2 |
| Assign aliases, exports, unrolling | Later scope | Astichi golden fixtures |

## Blind readings

Each reader was independent and fresh. It was given the rule sheet and
the wiring of 27 cases, 44 variants in all, with the expected and
measured columns removed. It read nothing else and ran nothing.

| Reading | Rule sheet | Agreed | Differed |
|---|---|---:|---|
| First | Revision 0 | 43 of 44 | The second redirect on one piece. The reader found no refusal |
| Second | Revision 1 | 44 of 44 | None |

**After the first reading.** Q4 said "a completed site and an open site
of the key" and did not say the completed site counts by its current
symbol. Revision 1 says so. The reader also reported wording gaps:
"declaration" was used for pass sites that M3 said declare nothing, S3
read literally forbade a multi-level build, no rule said a save decides
nothing, X4 contradicted X1 and X3, and F4 did not say which owners are
recorded. All were revised.

**After the second reading.** Every outcome and route matched. The
reader ranked five places where another reading would have changed an
answer. In each it chose the reading the table uses. Revision 2 states
those readings outright:

- a piece cannot bind an outer import in its own function, but an owner
  still reaches that site by forwarding;
- an owner that declines is still tried for its imports, parameters and
  locals;
- Python's function rule also covers reads in pieces inserted into the
  function;
- an ordinary read of a parameter's symbol reads the parameter;
- a plain local write never becomes shared, and Astichi must rename it
  apart.

**Since the readings.** Revision 4 of the rules changes what an import
may take, by an operator decision of 19 December. No case in this
table changes its answer. The new wording has not been read blind.

**Milestone.** Phase 0 asks for two readers to reach the same answers.
The second reader and the table agree on all 44 variants of revision 1,
so it is met. Revision 2 changes no answer and has not itself been read
blind.

## Result of Phase 2

Every row in the first table passes end to end on both engines. The
first two open cases fail, each for the reason in its row: 11, and an
unbound local. The cases are Astichi `tests/reference/cases.py`. Two
further cases were added there while building the evaluator. Both are
open and both are in the [findings](ReferenceFindings.md): an unfilled
hole beside a filled one of the same name, and a use below a sole root
saved twice.
