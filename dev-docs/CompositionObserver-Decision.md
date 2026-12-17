# Composition observer decision

18 December 2026 · joint gate · first review of the observer

| Repository | Base | Reviewed commit |
|---|---|---|
| Astichi | `0619491c517075483eef96ad47fd677c7af177a7` | `f7f0661ee5bc675a4b41734c3326ba7c4c7109db` |
| Astichi Lean | `ba3fc9d970a6c086b3d4da8e9631b0ae0eb008e1` | `7c73073a9ca32f66953e16926f7d88276748e5ab` |

[Contract](CompositionObserver.md) · [Code review](CompositionObserver-ReviewCode.md) · [State review](CompositionObserver-ReviewState.md) · [Disposition and closure tests](CompositionObserver-RemPlan-1.md)

## Decision

**NO-GO on both axes. The observer addresses part of the problem.**
The [Code](CompositionObserver-ReviewCode.md) and
[State](CompositionObserver-ReviewState.md) reviewers independently
classified the same two architectural causes. First, pending inputs
can lose their immediate parent when the producer merges name maps.
Second, the observer infers participation from spellings and relies on
transient links that transformations can discard. These failures occur
before the final executable comparison.

The reviewers also converged on an empty external bind discarding
existing wiring and on ordinary materialization erasing history. Each
reviewer reported five P0 and three P2 findings. Combining the four
overlapping reports leaves eight P0 and four P2 dispositions. Code also
reported one nonblocking diagnostic issue. Both reviewers closed the
specific counterexamples they inherited from the earlier function
binding review. New variants still fail.

**Recommendation.** Keep the observer. Move the decision about which
occurrences participate into the resolver that owns that decision. Give
the Python and native paths the same explicit selection of occurrences,
or reject an operation a path cannot represent. Resolve forwarded inputs
in the context of each insertion, while the parent is known. Drive the
rewrite and observer event from that single decision. A later operation
must preserve the link, explicitly replace it, account for an intentionally
discarded input or stop verification. The executable snapshot remains a
useful independent check of the final translation.

The evidence supports changing binding resolution and its interface to
consumers. It does not establish a need to redesign unrelated composable
features. The source-only Lean API must refuse ambiguous cases whenever
it lacks the information needed to match Astichi. Keep separate
expectations on returned values and ownership in the acceptance fixtures.

## Reproduction · the same child in two parents

I repeated State P0-1 with the two parent bindings in opposite orders.
Here is the ordinary build, with the observation around it so the first
function can also be checked in Lean.

```python
import astichi
from astichi_lean import CompositionObserver

with astichi.observe(CompositionObserver(function="first")) as session:
    b = astichi.build()
    b.add.A(astichi.compile(
        "def first():\n astichi_import(x)\n astichi_hole(a)"
    ).bind_identifier(x="left"))
    b.add.B(astichi.compile(
        "def second():\n astichi_import(x)\n astichi_hole(a)"
    ).bind_identifier(x="right"))
    b.add.Child(astichi.compile("astichi_import(x,outer_bind=True)\nreturn x"))
    b.A.a.add.Child()
    b.B.a.add.Child()
    piece = b.build()
    plan = session.finish(piece)

ns = {"left": 11, "right": 22}
exec(compile(piece.to_executable_ast(), "<probe>", "exec"), ns)
print(ns["first"](), ns["second"]())
```

| Parent bindings | Expected | Import on both engines | Pass on both engines |
|---|---|---|---|
| left, right | 11, 22 | 22, 22 | 11, 22 |
| right, left | 22, 11 | 22, 22 | 22, 11 |

The pass control replaces the child with
`return astichi_pass(x,outer_bind=True)`. Lean accepted the assembly
and the recorded first return in all eight runs, including 22 for
the first parent bound to left. Both engines agree on the faulty import
because they use the same materialization step. The two contextual
bindings have become one dictionary entry for `x`.

## What the observer tells us

The implementation moves one important check earlier. If a linked pass
changes between binding and hygiene, the consumer can refuse it. The original
simultaneous swap now returns `(22, 11)` on both engines. The earlier
[trial](CompositionObserverTrial.md) showed why a late snapshot missed
the second substitution.

The architectural question is whether the events express *which operation
was authorized on which occurrence*. The observable stages on the reviewed
commits are as follows.

| Stage | Source of evidence | What remains trusted |
|---|---|---|
| Eager binding | Astichi `src/astichi/observation.py`, `_record` compares names before and after specialization and consults the requested map. | A change from a requested spelling to its requested destination can still affect the wrong occurrence. Identity mappings are especially ambiguous. |
| Builder insertion | The builder carries origin tags on private tree copies. `remember` indexes the tags that survive. | Whether all required occurrences survived and whether the chosen child, order and destination were correct. |
| Composition and hygiene | Materialization reports the normalized layout, then the live rename decisions. [The consumer](../src/astichi_lean/observer.py) opens and fills surviving blocks and checks the two sets of identities. | The producer owns lexical decisions. The consumer receives a realized layout at completion. It cannot reconstruct every earlier insertion from this layout. |
| Lean | [Assembly.definition](../src/astichi_lean/bindings.py) generates equations for the open application, the bound term and a separately translated executable. | Both translations share a compiler. The standard equations have no independent input describing which source occurrences may change. |

As a control, I bound `astichi_pass(x)` to `y`, bound `astichi_pass(z)` to
`y`, and used a direct read of `y`. The Python callback histories differed.
All three `plan.lean("exampleFn")` outputs were byte-identical and passed
Lean. This is valid for equivalent programs. It shows that binding history
is checked outside the standard theorem. The extra early equation for
`PassPair` in [the fixture](../examples/composition.py) is specific to that
example.

## Reproduction A · the two engines disagree without a fault injection

Run this with each setting of `ASTICHI_LOWER_ENGINE`, first `python`, then
`native`, with the reviewed packages and a current native extension available.

```python
import astichi
from astichi_lean import CompositionObserver

with astichi.observe(CompositionObserver(function="fn")) as session:
    piece = astichi.compile(
        "def fn():\n x=5\n return x, astichi_pass(x)"
    ).bind_identifier(x="y")
    plan = session.finish(piece)

ns = {"y": 22}
tree = piece.to_executable_ast()
exec(compile(tree, "<probe>", "exec"), ns)
print(ns["fn"]())
```

| Selection | Executable function body | Result | Ordinary Lean equations |
|---|---|---|---|
| Python | `x = 5` then `return (x, y)` | `(5, 22)` | Pass |
| Native Rust | `y = 5` then `return (y, y)` | `(5, 5)` | Pass |

Both unobserved builds and recompiling the marker-bearing emission gave
the same per-engine results. I loaded the previous Astichi Python sources
from the base commit with the same native extension and reproduced both
answers there too. The observer did not introduce this discrepancy.

The value-form pass supplies an expression. It does not declare a
piece-wide import. Under the distinction in Astichi's
`docs/reference/scoping-hygiene.md`, the Python result preserves the local.
Regardless of how that distinction evolves, both results cannot satisfy
the requested engine parity. Astichi `src/astichi/model/basic.py:607–646,766–772`
dispatches the native identifier overlay. In
`native_engine/src/materialize_ir.rs:476–484,5198–5237` the native path
walks the module by spelling. The Python pass visitor at
`src/astichi/materialize/api.py:5395–5419` targets marker operands.
The observer sees changes compatible with the requested spellings in both
cases. The native specialization counter was nonzero.

Append this independent requirement to `plan.lean("observed")` and run
`lean -DwarningAsError=true --stdin` on the combined text.

```lean
open AstichiLean in
def initial : Locals := fun k => if k = "y" then some (.int 22) else none
open AstichiLean in
example : (observed basic initial).1 =
  .error (.returned (.tuple [.int 5, .int 22])) := rfl
```

Lean accepted the Python model and rejected the native one. Changing
only the second expected value to 5 reversed those outcomes. This is why
a single shared postcondition is useful even when each assembly already
has two successful equations.

## Reproduction B · lost links during an insertion

This was an intentional in-memory mutation. The ordinary builder passed.
A host `def fn(): astichi_hole(a)` received
`return astichi_pass(x), astichi_pass(y)` with simultaneous bindings
`x="y", y="x"`. Immediately after the ordinary `_replace_targets_in_tree`
call, I reversed the two pass operands again in two ways.

| Mutation | Observation on both engines |
|---|---|
| Change the existing operand nodes in place | `Unsupported` before hygiene because the names disagreed with their recorded origins. |
| Replace the same operands with fresh `ast.Name` nodes, copying source locations | Both names reached composition and rename with no origin. The resulting program returned `(11, 22)`. Both generated equations passed. An independent expectation of `(22, 11)` failed. |

The names in the second case looked like ordinary unbound inputs to the
consumer. This tests a failure of the trusted producer. It does not show
that the unmodified builder introduces that particular mutation. Requiring
a count of every prior binding to survive would also reject legitimate
discarded branches. The producer must account for *selected* occurrences.

## Checks on the reviewed commits

I compared every tracked Astichi Python source and test with the isolated
copy containing the fresh Rust extension. All matched. I reran 246 focused
Astichi tests and four standalone consumer tests. The 27-program fixture
and seven negative cases produced the same event digest and Lean module
in all eight combinations of Python 3.12–3.15 and the two engines. Lean
checked 86 examples and Leanchecker replayed the module. The
[earlier full runs](../VALIDATION.md#composition-observer) are separate
evidence. These finite checks do not override a new counterexample.

## Scope and status

The user's directive authorizes the paired commits and another review.
The Astichi review rule requires a separate instruction before changing
runtime behaviour in response to findings. No remediation patch or
re-verdict has run on this object. The review-loop skill calls for one
combined correction and new independent reviewers if ownership or the
shared interface changes. Two architectural causes were identified.
The earlier snapshot review is historical. No third cause was declared
in this observer gate. YIDL, Lifecycle, unrelated experiments and the
workspace membership are outside this decision.
