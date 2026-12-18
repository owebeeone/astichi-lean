# Astichi Lean review checkpoint

18 December 2026

## Insertion identity and fallback selection

**NO-GO** on Astichi `f0bed2a4f02f6c67374658c15e9947f530f49753`
and Astichi Lean `8f2a465db4fbc1f8c3de6401a949f7feaaf4ac96`.
The [Code and Surface](FallbackIdentity-ReviewCode.md) and
[State](FallbackIdentity-ReviewState.md) reviews both reject the
[specific implementation](FallbackIdentity.md) and general binding
correctness. The [decision](FallbackIdentity-Decision.md) merges three
P0 and eight P2 issues plus one P3. [Checked counterexamples](FallbackIdentity-Probes.md)
show the outer supplier is still available even when both attempts
refer to the inner one. The single-owner controls pass.
[Proposed remediation](FallbackIdentity-RemPlan-1.md) awaits direction.
No corrective patch or re-review has been made. Historical binding
findings below remain open.

## Composition laws

**GO for design only** at Astichi Lean
`c909bea1baf0c9e3cfef2bf4944dd6be32c45e66` against Astichi
`eef76bd8e8633b330486623e7da2617a0a8acf66` after one revision.
[Consistency](CompositionLaws-ReviewConsistency-1.md) and
[Safety](CompositionLaws-ReviewSafety-1.md) both reported GO.
The [decision](CompositionLaws-Decision.md) records the checked Lean
counterexample, discarded fallback and inventory difference. The
runtime remains NO-GO. Next proposed step is to test the independent
reference rules against the unchanged runtime before attempting fixes.

The [composition laws](CompositionLaws.md)
and [read-only probes](CompositionLawsProbes.md) address the operator's
request for a broader design before another implementation. The owner
drafts. Two independent reviewers assess Consistency including Surface,
and Safety. This dual gate covers the proposed observer contract and
the preservation boundary. It cannot close runtime findings. Astichi,
YIDL, Lifecycle and all runtime code remain read-only.

Initial **NO-GO** on Astichi Lean `38d71fa799791c7e0b61155e0036fde1f173e830`
against Astichi `eef76bd8e8633b330486623e7da2617a0a8acf66`. The
[first plan](CompositionLaws-RemPlan-1.md) merges the independent
reviews, records two separate runtime observations and sets the checks
for the revised supplier and legacy-source rules.

## Composition observer

**Staged placement accepted** at Astichi `eef76bd8e8633b330486623e7da2617a0a8acf66`
and Astichi Lean `eeae6890c0c0e69889c63b6dc308fbb5b3de81e6` after
[Code](CompositionObserver-ReviewCode-2.md) and [State](CompositionObserver-ReviewState-2.md)
both reported GO for placement. [Decision 2](CompositionObserver-Decision-2.md)
records the reviewed pairs, native reload and cache correction, five
remaining P0 cases and two P2 reports on lost binding evidence.

**NO-GO on the shared plan.** [Code and Surface](CompositionObserver-ReviewCode-1.md)
and [State](CompositionObserver-ReviewState-1.md) both verified the
original cases. Both found failures in repeated use of a swapping
fragment and private capture of an inserted read. Their other findings
and the placement correction are tracked in [plan 2](CompositionObserver-RemPlan-2.md).

The [previous decision](CompositionObserver-Decision.md)
was NO-GO for Astichi `f7f0661ee5bc675a4b41734c3326ba7c4c7109db`
and Astichi Lean `7c73073a9ca32f66953e16926f7d88276748e5ab`.
[Code and Surface](CompositionObserver-ReviewCode.md) and
[State](CompositionObserver-ReviewState.md) found eight P0 and four P2
issues after combining duplicates, plus a P3 diagnostic. The
[remediation plan](CompositionObserver-RemPlan-1.md) records the original
dispositions. The user subsequently authorised the architectural changes.

The [trial](CompositionObserverTrial.md) showed why starting with a
finished tree can miss a double substitution. Astichi now selects
occurrences before applying a batch, retains immediate suppliers through
staged assembly and preserves links through supported transformations.
The [consumer](../src/astichi_lean/observer.py) takes those decisions
directly. Lean checks the request and forwarding equations for each
reported assembly. Selection and lexical hygiene remain trusted.

The [regression run](../VALIDATION.md#composition-observer) covers
142 programs and seven refusals on both engines. A changed request
with unchanged executable syntax fails in Lean. This does not settle
the open binding findings under the [observer gate](CompositionObserver.md).

## Function binding review

The [DRAFT and regression contract](AstichiLeanFunctionBindings.md)
covers the Astichi snapshot producer, class and function corrections and
the Astichi Lean consumer. [Code](AstichiLeanFunctionBindings-ReviewCode.md)
and [State](AstichiLeanFunctionBindings-ReviewState.md) both reported
**NO-GO**. [Remediation 1](AstichiLeanFunctionBindings-RemPlan-1.md)
was paused for the observer work. The new reviewers retraced all eleven
earlier findings. See the closure tables in their reports for the cases
that passed and the newly discovered variants.

## Binding snapshot follow-up

The user authorized a separate implementation after the review limit,
including a correction to the Python stitcher for class imports. The two
review cases now reject unsupported source-only wiring and have checked
examples using actual binding decisions. See [validation](../VALIDATION.md#binding-snapshots).
The prior review verdict below applies to the named revision. No new
independent review is claimed.

## Previous review

**Status — NO-GO at `1f4d470090600a8f0994c037d600453d8be0cc4f`.**
The two [original defects](NamePhaseReviewFindings.md) are closed.
The review ended after the initial review and three corrections.
Two further [confirmed defects with runnable examples](BindingIdentityReviewFindings.md)
still allow Lean to check an incorrect model. Further changes require a
new decision under the review-loop limit.

## Binding identity

The [brief](AstichiLeanBindingIdentity.md) records the new authorization
after the [preceding review](NamePhaseReviewFindings.md). Both inherited
failures were reproduced at `21d7e2012831620cab7661462dfdaf371b9c1e72` and independently
verified closed on the first revision. The fixes and reviews affect only
the translator, fixtures, tests and documentation in this repository.
Astichi, YIDL and Lifecycle served as read-only inputs.

| Reviewed implementation | Independent verdicts and corrections |
|---|---|
| `6815ce63c59be3427cef9d4c22ac5fe5c5212da2` | [Code](AstichiLeanBindingIdentity-ReviewCode.md) and [State](AstichiLeanBindingIdentity-ReviewState.md) reported **NO-GO**. Both identified supplied writes, inline expressions and class headers. State also identified a competing row. The owner reproduced the class case and an overlapping parameter read. [Remediation 1](AstichiLeanBindingIdentity-RemPlan-1.md) addressed the seven reviewer IDs and both owner controls. |
| `c8027c13c089739fafc304afa42478ed527ad8c6` | [Code](AstichiLeanBindingIdentity-ReviewCode-1.md) and [State](AstichiLeanBindingIdentity-ReviewState-1.md) verified those closures and reported **NO-GO**. Both found late inline substitution and a child supplying its own destination. Code also found a class projection gap. [Remediation 2](AstichiLeanBindingIdentity-RemPlan-2.md) addressed the four IDs. |
| `5f2d542ab1b06e5f068569e129bfad5f2b2230dc` | [Code](AstichiLeanBindingIdentity-ReviewCode-2.md) and [State](AstichiLeanBindingIdentity-ReviewState-2.md) verified those closures and returned **NO-GO**. Both found missing class-local declarations in enclosing checks. State also found an intermediate wrapper with no import. [Remediation 3](AstichiLeanBindingIdentity-RemPlan-3.md) covered the three local IDs. |
| `1f4d470090600a8f0994c037d600453d8be0cc4f` | [Code](AstichiLeanBindingIdentity-ReviewCode-3.md) and [State](AstichiLeanBindingIdentity-ReviewState-3.md) closed the preceding findings. **NO-GO**. Both found a class-local import incorrectly extending ownership through a wrapper. State found stale projection checks. These three P0 IDs represent two distinct open defects. |

Two rounds changed the internal representation or resolution path.
Each had a fresh pair of reviewers. Code classified the separate lookup
logic as an architectural cause in the first re-review. The second pair
classified the remaining issues as local. The same pair rechecked the
third and final local patch. Blind convergence concerned three cases
initially, then two substitution failures, then the class environment.

### Checks on `1f4d470090600a8f0994c037d600453d8be0cc4f`

* Black passed. The offline wheel declared zero runtime dependencies.
  All 44 tests passed on each of Python 3.12.12, 3.13.12, 3.14.7 and 3.15.2.
* Lean checked 563 Scope examples with warnings fatal. A separate run
  rejected all 51 deliberately incorrect equations. The independent
  application with the actual private key preserves 22, and the explicit
  writer followed by the reader returns 2. Real Astichi output agreed
  with collision detection in all 14 forwarding patterns for one to
  three wrappers.
* All 121 Lifecycle resources translated. Leanchecker replayed Survey,
  Scope, Factory, Guard, Cycle and Renamed. Python and Lean agreed on
  1,062 graph executions, all 32 graph mutations were rejected and the
  generated Cycle file remained byte-identical to the prior baseline.

The [identity fixture](../examples/identity.py) demonstrates independent
application with the client's actual private identifier. Raw overlapping
identities can require a materialized tree. An independently hand-wired
Lean application still relies on the caller supplying compatible names.
These checks do not establish universal correspondence with Python.
The separate [P3-3](AstichiLeanNamePhase-ReviewCode-1.md) performance
observation concerns growth of nested symbolic sort expressions. Sharing
their argument computations would be a separate optimization. It does
not block this correction. No production client defect was confirmed.

## Previous checkpoint

18 December 2026

**Status — NO-GO at `30e664fcdf3a75de4aa84d299860dc77c1ed9837`.**
The resolver is consolidated and the three original witnesses are closed.
Both independent reviewers withheld acceptance after the initial review
and three remediation rounds. The [two remaining defects and runnable
examples](NamePhaseReviewFindings.md) concern function-local imports.
One permits a false proof about the generated program. The other rejects
a correct writer. The review-loop limit applies. Further implementation
requires a new decision on redesign or acceptance of the limitation.

## Single name resolution phase

The [brief](AstichiLeanNamePhase.md) records the user's authorization
and the original open-composition requirement. The previous capped
review ended at `7c89696`. The three examples in its [findings](NameResolutionReviewFindings.md)
were reproduced before work began at `0e28a4c0c4f31c4d3d2009980a4e7da755d9f811`.
All changes are local to `astichi-lean`. No production clients, graph
theorem, dependencies or workspace settings changed.

| Reviewed implementation | Independent verdicts and disposition |
|---|---|
| `0cf4b21e1f98f10aa3afd1c3606c94a2331060c4` | [Code](AstichiLeanNamePhase-ReviewCode.md) and [State](AstichiLeanNamePhase-ReviewState.md) confirmed the three original witnesses. Both rejected the revision. They independently identified shadowing with symbolic parameters, missing projection checks, argument lanes and receiver matching. [Remediation 1](AstichiLeanNamePhase-RemPlan-1.md) also covered external attributes and erased identifier arguments. |
| `2b5a1ff8a66f8886e67677e90aab5d0eb142cf8d` | Replacement [Code](AstichiLeanNamePhase-ReviewCode-1.md) and [State](AstichiLeanNamePhase-ReviewState-1.md) reviewers closed all ten preceding blocking IDs. Both rejected live binding omissions, retained fallback ports and forwarded arguments. [Remediation 2](AstichiLeanNamePhase-RemPlan-2.md) covered all five new blocking IDs. |
| `1fc4fdc046bbd35adc33d3fa7d046aacf28c1971` | Replacement [Code](AstichiLeanNamePhase-ReviewCode-2.md) and [State](AstichiLeanNamePhase-ReviewState-2.md) reviewers closed those witnesses. Both identified the same incorrect result for a return slice. They also found local and serialized import collisions. Both classified these failures as local. [Remediation 3](AstichiLeanNamePhase-RemPlan-3.md) addressed the four IDs together. |
| `30e664fcdf3a75de4aa84d299860dc77c1ed9837` | [Code](AstichiLeanNamePhase-ReviewCode-3.md) and [State](AstichiLeanNamePhase-ReviewState-3.md) rechecked the final local correction. Both verified closure of their previous findings. Both found the valid imported writer rejection. State also found a false composition involving a private write. **NO-GO**. |

The first two corrections changed the shared representation and call
paths. Each had a new independent pair. The same two reviewers returned
for the final local patch. This gate covers the resolver, live binding
checks, projections and their generated Lean applications. It gives no
general proof of Python correspondence.

### Verification on the last reviewed revision

* Black passed. The offline wheel declared no runtime dependencies.
  All 40 tests passed on each of Python 3.12.12, 3.13.12, 3.14.7 and 3.15.2.
* Lean checked 475 Scope examples with warnings fatal. A separate run
  rejected all 29 incorrect equations. CPython checks on the materialized
  trees confirmed the direct and renamed calls, the two projected reads,
  and the name errors from the conflicting symbolic parameters.
* The [full survey](../VALIDATION.md) translated 121 Lifecycle resources.
  Leanchecker replayed Survey, Scope, Factory, Guard, Cycle and Renamed.
  The 1,062 graph executions matched and all 32 deliberate faults failed
  verification. The generated Cycle file was byte-identical to the baseline,
  SHA-256 `4ac9757ebc3c9f98f583700c53d43dc05120e09142df23cc75eada8dff51960c`.
* The scope check is specific to the supported inputs and assumptions.
  Independently supplied strings must satisfy the binding checks. A caller
  supplying an entire key lambda through an opaque argument list cannot
  rely on specialized sorting. Use the materialized tree for that case.

No push, tag or release. The subsequent records commit contains documentation only.

## Historical checkpoint before the single resolution phase

**Status — NO-GO at `7c89696b1414e6162e1fe84b27003059d5a8bdc5`.**
All four original examples are fixed. The final pair reported three
additional blockers, one P0 and two P2s. See the [findings and runnable
reproductions](NameResolutionReviewFindings.md). Acceptance remains
withheld after the initial review and three remediation rounds. The
review-loop limit has been reached. No release or push was performed.

## Name resolution review

The [review brief](AstichiLeanResolution.md) records the user directive,
the [four initial findings](NestedNameReviewFindings.md) and reference
checkouts. This review covers the name-resolution changes in this package
only. Astichi, YIDL, Lifecycle and workspace configuration stayed untouched.

| Reviewed commit | Reports and outcome |
|---|---|
| `ef1613a73f881a38a69a5ce3a2cba12e6df41c84` | [Code](AstichiLeanResolution-ReviewCode.md) and [State](AstichiLeanResolution-ReviewState.md) closed the four historical examples. Both withheld acceptance. [Remediation 1](AstichiLeanResolution-RemPlan-1.md) addressed four distinct causes. |
| `54be5371f2d2c792af979f49b5851f8ffa6b2bad` | [Code](AstichiLeanResolution-ReviewCode-1.md) and [State](AstichiLeanResolution-ReviewState-1.md) closed those findings. [Remediation 2](AstichiLeanResolution-RemPlan-2.md) addressed three more distinct cases involving projection of a clause, overlapping imports and specialization of a renamed callee. |
| `1dcb9d62d8bb5e778506dcb2f47f9432f02b7819` | [Code](AstichiLeanResolution-ReviewCode-2.md) and [State](AstichiLeanResolution-ReviewState-2.md) closed the earlier witnesses. Both found mismatches for carrier-authored names and calls renamed to `sorted`. Code found two more involving subtree projections and parameter collisions. All were classified as local. [Remediation 3](AstichiLeanResolution-RemPlan-3.md) addresses these four causes. |
| `7c89696b1414e6162e1fe84b27003059d5a8bdc5` | [Code](AstichiLeanResolution-ReviewCode-3.md) and [State](AstichiLeanResolution-ReviewState-3.md) verified the preceding closures. Both identified explicit callees that resolve to `sorted` and missing imports after projection. Code also found a lambda shadowing check bypass. |

Both reviewers independently found the transparent wrapper and
replaceable exception filter. Code also identified parameter capture,
and State found that a directly bound argument import must rewrite the
assembled payload. The same timing applies to conditional clauses.
Fresh pairs checked the expanded coverage of the generated `inScope`
form and the new diagnostics for overlapping imports. The findings concern the translator and its model. No failure of
production Lifecycle or an escaped release defect was demonstrated.

### Verification

* All 32 tests passed using an offline wheel with no runtime dependencies
  on Python 3.12.12, 3.13.12, 3.14.7 and 3.15.2. Black and whitespace
  checks passed.
* Lean 4.37.0 checked 363 scope examples. Twenty deliberately incorrect
  equations failed. Direct CPython execution of materialized examples
  also checked alias cleanup, flat unpacking, class headers, row keys,
  nested wrappers, parameter defaults, payloads and typed exception
  propagation. The overlapping carriers produced `[23]` and a renamed
  sort called the supplied function once. The reverse rename produced
  an empty list, ordinary and explicit reads summed to 34 and CPython
  reported a duplicate lambda argument.
* Leanchecker replayed Survey, Scope, Factory, Guard, Cycle and Renamed.
  The survey translated 121 resources, matched 1,062 traversal runs and
  rejected all 32 graph mutations. The regenerated cycle module matched
  the prior bytes. The [graph proof boundary](../VALIDATION.md#proof-boundary)
  is unchanged.

The [independent interface](../README.md#a-rename-applied-after-insertion)
requires the caller to supply matching spellings and the appropriate
shell map. The Lean comparisons share the lowerer. These examples leave
general correspondence with Python and the client's hygiene machinery
outside the proof.

## Historical checkpoint before this request

**Status — NO-GO at `df9e3235036cc0e3182efc7b54152652bddd2993`.**
The original frozen outer-name defect is fixed. Both reviewers closed
the prior witnesses. Four separate blockers remain, including two
cases where the composed term disagrees with the materialized program.
See [the findings and executable reproductions](NestedNameReviewFindings.md).

## Focused review of nested names

The new operator request authorized a separate correction of
[the outstanding composition defect](NestedNamesFinding.md) and another
dual review. The [brief](AstichiLeanNestedNames.md) limits changes to this
package and its verification fixtures. All sibling projects remained
read-only. No publication or workspace changes were requested.

| Commit | Review and remediation | Disposition |
|---|---|---|
| `924ed141398d51b33dbe6765f19fafd8804457a4` | [Code](AstichiLeanNestedNames-ReviewCode.md), [State](AstichiLeanNestedNames-ReviewState.md), [plan 1](AstichiLeanNestedNames-RemPlan-1.md) | Both closed the original witnesses. Both independently identified lost argument imports. State also found capture by an intermediate row. Two distinct causes. |
| `554a41f8d353446f8b6c2b43f32f4cbe277a25c2` | [Code](AstichiLeanNestedNames-ReviewCode-1.md), [State](AstichiLeanNestedNames-ReviewState-1.md), [plan 2](AstichiLeanNestedNames-RemPlan-2.md) | Both verified the two corrections. Both identified lost identity of a renamed row beneath another row. Four distinct causes including function-local imports, export capture and prefilled clause scope. Code identified row identity as an architectural cause. |
| `e28f79abd253e4964a67a0493931359028322bd7` | [Code](AstichiLeanNestedNames-ReviewCode-2.md), [State](AstichiLeanNestedNames-ReviewState-2.md), [plan 3](AstichiLeanNestedNames-RemPlan-3.md) | Both verified the earlier corrections. Code identified two remaining propagation errors in transparent blocks and function signatures. State found a frozen name in a serialized marker. All three were classified as local. |
| `df9e3235036cc0e3182efc7b54152652bddd2993` | [Code](AstichiLeanNestedNames-ReviewCode-3.md), [State](AstichiLeanNestedNames-ReviewState-3.md) | All prior witnesses closed. Two P0s and two P2s remain. The two reviewers found distinct failures in this round. |

The fresh pairs replaced earlier reviewers because the generated
signatures or row representation changed. Each pair received
the prior counterexamples for its axis. All findings arose before any
release. No production Lifecycle defect was demonstrated.

### Verification of the focused correction

* The installed wheel passed 29 tests on each of Python 3.12.12, 3.13.12,
  3.14.7 and 3.15.2 with zero runtime dependencies. Black passed.
* Lean 4.37.0 rejected the historical wrong equalities. The
  [scope fixture](../examples/scope.py) includes 168 checks covering independently emitted
  terms, intermediate applications, fill orders and executable Astichi
  trees. An overlapping rename discovered during remediation now leads
  to a diagnostic. See [validation](../VALIDATION.md#composition-checks)
  for the counterexample.
* All 121 Lifecycle definitions compiled. Leanchecker replayed Survey,
  Scope, Factory, Guard, Cycle and Renamed. The 1,062 comparison cases
  agreed and all 32 traversal mutations failed their proof checks.
  The cycle module was byte-identical to the previous module.
  [Its assumptions](CycleProofAssessment.md) remain unchanged.
* Regenerate definitions that previously fixed free names. Supply matching
  Lean name arguments explicitly, including the effective name of a
  renamed row. The tests compare the supported examples, with the same
  lowering and semantics on both sides. They cannot certify arbitrary
  Python or independent client hygiene.

### Disposition

The four final findings violate the requested composition behavior using
supported inputs. All are accepted as blockers. The review-loop skill
permits two remediation rounds and one final local-only correction.
This used all three. State identified the intermediate row case as a
recurrence of the earlier row-identity cause. Neither reviewer identified
a new architectural cause in the final round.

Keep this revision unaccepted. A subsequent design should account for
how Astichi treats each binding site across insertion boundaries before
extending the name resolver again. The two P0 counterexamples are the
first acceptance checks for that work.

## Earlier package review

The following record preserves the original review and the issue that
triggered the focused correction above.

**Earlier status — NO-GO at `804deb8e76e2f9f9186a695d108445329b83aaf9`.**
The two final reviews independently found the same remaining composition
defect. The graph theorem holds under its stated assumptions. Neither
reviewer approved the general composition API.

## Authority

The user requested a local commit and a review loop, with special attention
to the cycle proof. The implementation target is this standard-library
Python package, the generic generator, its open composition semantics,
coverage of the 121 current LifecycleBase resources and the closed-graph
experiment. No sibling implementation, publication, tag or workspace
configuration change is part of the review. The full program claim is
assessed separately in [the proof assessment](CycleProofAssessment.md).

## Review history

| Reviewed revision | Evidence | Result |
|---|---|---|
| `4eda8b5d00ff8a3f27d643384da1a453c0ab07d5` | [Code](AstichiLean-ReviewCode.md), [State](AstichiLean-ReviewState.md), [plan 1](AstichiLean-RemPlan-1.md) | NO-GO on both axes. Ten distinct blocking causes after merging overlaps. |
| `ec5ff9aa84f6f2ef96bfe5a9b35f4256441bf68b` | [Code](AstichiLean-ReviewCode-1.md), [State](AstichiLean-ReviewState-1.md), [plan 2](AstichiLean-RemPlan-2.md) | Both closed the original witnesses. NO-GO on six distinct new blockers. |
| `1a1fe15bbe254a17cb573fd5aaa29dab6199b6b2` | [Code](AstichiLean-ReviewCode-2.md), [State](AstichiLean-ReviewState-2.md) | Both closed prior findings. NO-GO on six distinct local blockers. [Local plan](AstichiLean-RemPlan-3.md) |
| `804deb8e76e2f9f9186a695d108445329b83aaf9` | [Code](AstichiLean-ReviewCode-3.md), [State](AstichiLean-ReviewState-3.md) | NO-GO on one shared P0. [Counterexamples](NestedNamesFinding.md). |

Each round used two independent, read-only reviewers. The rounds after
changes to the Lean term interfaces used replacement reviewers with the
prior counterexamples. Both original reviewers found the same row-machine,
free-import, singleton-unpack, duplicate-target and graph-cursor mistakes.
The second pair converged on short-circuit context, row shadowing and
unavailable root reads. The two distinct architectural causes they labelled
were missing predicate interpretation and missing outer-name information.

The third pair independently found scope leakage in a lambda, a missing
reserved sort keyword and failure of forwarded positional sorting.
They classified the new problems as local. The review loop permitted
one final local correction. The same reviewers checked that range.

## Gates at the final implementation revision

* A clean offline wheel install ran 28 tests successfully on each of
  Python 3.12.12, 3.13.12, 3.14.7 and 3.15.2. The wheel declared no runtime
  dependencies. Black passed on package, example and test Python sources.
* Lean 4.37.0 accepted all 121 resource definitions. Leanchecker replayed
  Survey, Scope, Factory, Guard, Cycle and Renamed. The named graph
  theorems printed only standard axioms. The standalone module's SHA-256
  was `4ac9757ebc3c9f98f583700c53d43dc05120e09142df23cc75eada8dff51960c`.
  Recreate it using [the survey command](../README.md#reproduce).
* The operation matched the inserted Astichi tree. All 1,062 Python
  comparisons passed and 32 mutation runs failed in the proof section.
  See [the control experiments](CycleProofAssessment.md) for failures
  outside the graph theorem. The tests do not establish Python equivalence.
* Read-only reference checkouts at review time were Astichi
  `2cd743bb4e8d344c982cc249fb122d3374342b45`, YIDL
  `f1ef88fb1ec6217f13391caf08d8a23bf153c11d` and Lifecycle
  `e247dc9561c9480d6ef1d28079fd394f1659f515`. The existing local YIDL
  working changes were left in place. Only Astichi Lean was a settled
  review target.

No production Lifecycle fault was established. All exhibited faulty
traversals were deliberately changed copies. The initial and subsequent
defects recorded here were found during local review before any publication.

## Historical decision before the focused correction

Code P0-8 and State P0-6 remain open on the same emitter path. The
lane owner reproduced both examples directly with Lean. The graph proof
uses projections of a single supplied tree and does not use the failing
intermediate outer-binding operation.

The review-loop skill allows two remediation rounds and one local-only
exception, now exhausted. The reports identify a local recurrence,
with no third architectural cause. Keep this checkpoint unaccepted.
The next work should isolate nested name resolution, preserve the free
parameter during intermediate emission and check equivalence across all
assembly orders before reconsidering acceptance.
