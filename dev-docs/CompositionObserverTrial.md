# Can the binding observer catch a wrong program?

18 December 2026 · feasibility trial · review remediation paused

This records the historical counterexample. The
[binding-time observer](../VALIDATION.md#composition-observer) now
checks the corrected result with the public Astichi interface.

**Yes, when observation starts at binding time.** A model built at hygiene
time alone reproduced the wrong answer faithfully. The check became useful
once an independently recorded earlier decision constrained the later one.

## A concrete counterexample

Take two inputs, `x = 11` and `y = 22`. Ask Astichi to swap the names once.

```python
source = "def fn(): return astichi_pass(x), astichi_pass(y)"
bound = astichi.compile(source).bind_identifier(x="y", y="x")
```

| Evidence | Pair |
|---|---|
| Immediate operands in the bound piece | `(y, x)` |
| Lean evaluation of the recorded binding | `(22, 11)` |
| Direct materialization on both engines | `(11, 22)` |
| Lean evaluation of the late record | `(11, 22)` |
| Recompiling marker-bearing emission | `(22, 11)` |

The early probe takes the two resolved operands from the actual bound
piece. It does not feed the requested mapping into Lean. The late probe
independently reads the producer's live occurrences before hygiene and
observes the names assigned to them. The two calculated results disagree.
Lean checked a proof of inequality on this concrete input. The candidate
universal equality failed to check.

Both engine selections reach common Python code for overlapping names in
the paused remediation. The materializer applies the retained substitution
to already bound pass arguments. This also affects a mixed import and pass.
The same direct/recompiled comparison returned `(22, 22)` and `(22, 11)`
respectively in the mixed case. The discrepancy blocks a preservation
claim for those forms. The experiment leaves the runtime untouched.

## What ran

The producer trial is in Astichi's composition-observer experiment.
[The consumer](../examples/operation_observer.py) uses the standard
library and local Astichi Lean code. Its open definitions have separate
arguments for distinct occurrences. Insertion applies `fill` while those
arguments are open. Resolution applies the observed names as a batch.
Only the final comparison gets an executable tree.

[The harness](../examples/check_observer.py) runs 14 positive programs
and the separate pass swap. Cases include the original function-local
failure, a private and an explicit shared write, a pass-only read,
an earlier unreachable read, a comment-only suite, a nested insertion,
a comprehension, an attribute, an exception handler, a sibling, and
round trips. The attribute has a Python value check and two model
equalities. The basic Lean machine has no general Python object semantics.

Each run checked 46 Lean examples including the counterexample. Six
attempts stopped explicitly on missing or stale decisions, duplicate
or omitted insertion, a nested definition or a parameterized function.
The last case is rejected by the pilot's zero-argument restriction.
It is not evidence for general signature validation. Corrupting only a
private rename caused a separate Lean equality to fail.

Python and native mode on Python 3.12 through 3.15 produced the same
positive module digest
`144cb9d597614cd36fcb58b21d678ca5cddf7ac0cc4c3ed89f86dd2cbb17b837`.
A fresh native build was used in an isolated copy with the same changed
Astichi sources. The run used the paused worktrees including the pending
lowering and binding changes. These results do not apply to the earlier
reviewed commits in isolation.

## Reproduction

Use a matching Astichi checkout with its native extension built. Put
its source directory in `ASTICHI_SRC` and its composition-observer
experiment directory in `OBSERVER_DIR`. Run from the Astichi Lean root
with Lean on the command search path.

```sh
export PYTHONPATH="src:$ASTICHI_SRC:$OBSERVER_DIR"
for engine in python native; do
  ASTICHI_LOWER_ENGINE="$engine" python examples/check_observer.py || exit 1
done
```

The harness checks expected failures. A successful diagnostic run with
`binding preservation REJECTED` means the discrepancy was detected.
It is not a release gate. Production verification must refuse the claim.

## Limits and next decision

The pilot uses two narrow observation points, a direct pair of passes
and a pre-hygiene capture of ordered block contributions in a selected
zero-argument function. The latter normalizes a private copy using the
producer's structural passes. It cannot recover selection history or
earlier substitutions. Actual reusable declaration identities, emission
and cache round trips, an observer lifecycle and full native assembly
remain design work. Both sides rely on the Python-to-Lean translation.

Start the production design with a single, atomic binding decision and
a stable occurrence link through subsequent materialization. Record a
deliberate later substitution as a new operation. Withhold verification
when the link is missing or contradictory. The new interface has a
concrete acceptance test before broader changes to composables.
