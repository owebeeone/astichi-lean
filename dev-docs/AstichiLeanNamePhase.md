# One name resolution phase

## Review brief

DRAFT for dual review of Code including Surface, and State. The new
user directive follows the capped [previous review](NameResolutionReviewFindings.md).

> Okay, go ahead and consolidate name resolution into a single explicit phase, fix the three remaining defects, commit it and put it through another review loop.

The underlying requirement remains “I want the Lean representation
generated from each Astichi composable, including its open holes, and
composed as those holes are filled.”

Baseline `0e28a4c0c4f31c4d3d2009980a4e7da755d9f811`. Only the Python translator,
its examples, tests and documentation in `astichi-lean` may change.
Reference inputs are Astichi `2cd743bb4e8d344c982cc249fb122d3374342b45`,
YIDL `f1ef88fb1ec6217f13391caf08d8a23bf153c11d` and Lifecycle
`e247dc9561c9480d6ef1d28079fd394f1659f515`. No production client,
graph theorem, workspace configuration or dependency changes are required.

## Decisions under review

Lowering records syntax, markers, binders and source positions. Assembly
splices contributions at free occurrences, preserving the authored tree.
Each new fragment runs [resolution](../src/astichi_lean/resolution.py)
once. A traversal resolves each reference with separate rules for explicit
suppliers, authored names and substitutions that reach inline children.
It records the two readings needed by ordinary and `inScope` definitions
together. Validation and call selection consume those bindings. Emission
prints the result. Projection replays the recorded enclosing frames so
that a later fill can supply names even across a fresh statement scope.

The independent interface carries a string for an identifier and a
value and test computation for an operand. A call can branch on the
string. Recognizing a new specialized call across a syntax hole would
require syntax unavailable in the independently supplied operand.
Reject that composition and direct the caller to the materialized tree.

## Acceptance evidence

| Prior finding | Required witness |
|---|---|
| Code P0-21 and State P0-20 | Pass a keyed callee explicitly in both marker forms. Across the five assembly orders, independent applications and executable tree agree. Sorting empty inputs avoids lookup. Reversing the rename records the call. |
| Code P2-19 and State P2-8 | Both an inserted body and its conditional block retain the parent's explicit supplier when projected before or after filling. Ordinary reads keep their local spelling. |
| Code P2-20 | Reject the conflicting lambda binder on generic and specialized paths. A distinct binder still emits. |

Use the [scope fixture](../examples/resolution.py) and focused
[diagnostic tests](../tests/test_review.py). Check the offline wheel on
Python 3.12 through 3.15, all 121 definitions, six Lean replays, graph
comparisons and deliberate fault controls as in [validation](../VALIDATION.md).
The evidence concerns these compositions under the documented machine
assumptions. General correspondence to Python and the client's hygiene
algorithm remain outside this gate.
