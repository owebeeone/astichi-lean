# Astichi Lean review checkpoint

18 December 2026

**Status — NO-GO at `804deb8e76e2f9f9186a695d108445329b83aaf9`.**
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

## Next decision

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
