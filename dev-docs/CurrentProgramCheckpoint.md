# Astichi Lean review checkpoint

18 December 2026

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
