# Astichi Lean review checkpoint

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
