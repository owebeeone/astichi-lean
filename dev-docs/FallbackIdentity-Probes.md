# Can the same binding request supply two insertions?

**Answer on the [reviewed pair](FallbackIdentity-Decision.md) — no, in general.**
The running program can distinguish two fresh copies from two uses of the
same bound object. Both engines report the same answer, including when
that answer violates the [composition laws](CompositionLaws.md).

## Minimal paired experiment

Give each layer one default containing the only explicit request to
forward `cost` to `price`. Nest B inside A and insert the reader into B.
The parameter `cost` is 7 and the external `price` is 41. Replace the
default in B. The reader should reach A because B has lost its only
declaration. No spelling or order changes between the two columns.
Only the choice between `b.add.B(layer())` and `b.add.B(host)` changes.

| When the assembly is saved | Separate equivalent layers | Same layer used twice | Expected |
|---|---:|---:|---:|
| No save | 41 | **7** | 41 |
| Before adding the reader | 41 | **7** | 41 |
| After adding the reader | 41 | **7** | 41 |

All other rows in this 24-case comparison gave the expected value.
Replacing neither default or just A keeps B live. Replacing both
leaves the original parameter. Even that last result can have an
incomplete route, so value equality is only one check.

The direct case shows where ownership disappears. With fresh layers
the exported decisions decline B at `(4, 3, 2)` and accept A at `(4, 3)`.
With reuse, they decline **B twice**, even though the inventory still
contains A. In the staged versions, only B is attempted. A declaration
on a live, distinct physical owner is lost to the reader.

A second experiment reuses a swap at two levels. Two swaps restore the
original. The direct build gives 11, but both applications cite the same
owner. Saving before adding the reader gives 22. The staged control with
fresh layers gives 11. The wider [original permutation probe](CompositionLawsProbes.md)
also repeated the original 11 and five failures on each engine with
identical failing words. These are overlapping families, not 16 defects.

The additional theorem `survivingOfferMissed` asks the generated
support predicate directly about the outer owner. Lean establishes that
the outer declaration is eligible and that **both** recorded attempts
were declined. For this witness the observer already supplies enough
information to detect a missing application. The production checks ask
about each reported attempt in isolation. They do not require a complete
route. The review assertion uses specific addresses and operation numbers
from this recording. It is independent of the spelling in the final tree.

## How to repeat the checks

Use the reviewed Astichi with its native extension and Astichi Lean
available on the Python import path. Save the Python block below as
`reproduce.py` in a scratch directory and run the shell block there. Each
mode compares observed and ordinary executable ASTs. The Lean examples
check each computed result against the actual execution. The four
theorems then prove **inequality** of the generated model results.
These are checked counterexamples, independent of a tactic failing to
prove equality. The expected equivalence comes from the original inputs,
under L2 and L4. Python execution, translation and inventory extraction
remain outside these proofs.

```sh
set -eu
for engine in python native; do
  ASTICHI_LOWER_ENGINE="$engine" python -B reproduce.py >"$engine.lean" 2>"$engine.log"
done
cmp python.lean native.lean
cmp python.log native.log
cp python.lean Reuse.lean
lean -DwarningAsError=true -o Reuse.olean Reuse.lean
LEAN_PATH=. leanchecker -v Reuse
```

The recorded run used Python 3.14.3 and Lean 4.37.0. Both comparisons
were byte-identical. Leanchecker replayed the module. The five theorems
report only `propext`, `Classical.choice` and `Quot.sound`. After a fix,
the four inequality statements should be replaced with the expected equalities
and distinct physical owners should be required even when results coincide.

```python
"""Reproduce two physical applications of the same x/y swap in Astichi."""
import ast
import sys

import astichi
from astichi_lean import CompositionObserver, prelude


def assemble(*, save, reuse):
    def swap():
        return astichi.compile(
            "astichi_import(x)\nastichi_import(y)\nastichi_hole(a)"
        ).bind_identifier(x="y", y="x")

    first = swap()
    b = astichi.build()
    b.add.Root(astichi.compile("def fn():\n astichi_hole(top)"))
    b.add.A(first)
    b.Root.top.add.A()
    b.add.B(first if reuse else swap())
    b.A.a.add.B()
    if save:
        saved = b.build()
        b = astichi.build()
        b.add.Saved(saved)
        target = b.Saved.Root.A.B.a
    else:
        target = b.B.a
    b.add.Leaf(astichi.compile("return astichi_pass(x, outer_bind=True)"))
    target.add.Leaf()
    return b.build()



def nested(*, cut, reuse, replace):
    def layer():
        return astichi.compile(
            "with astichi_hole(load) as astichi_fallback:\n"
            "    t = astichi_pass(cost)\n"
            "astichi_hole(inner)"
        ).bind_identifier(cost="price")

    b = astichi.build()
    b.add.Top(astichi.compile("def fn(cost):\n astichi_hole(top)"))
    host = layer()
    b.add.A(host)
    b.add.B(host if reuse else layer())
    b.Top.top.add.A()
    b.A.inner.add.B()

    def read(owner):
        b.add.Read(astichi.compile("return astichi_pass(cost, outer_bind=True)"))
        owner.inner.add.Read()

    if cut != "before":
        read(b.B)
    if cut == "none":
        a, inner = b.A, b.B
    else:
        saved = b.build()
        b = astichi.build()
        b.add.Saved(saved)
        a = b.Saved.Top.A
        inner = a.B
        if cut == "before":
            read(inner)
    if "A" in replace:
        b.add.R1(astichi.compile("pass"))
        a.load.add.R1()
    if "B" in replace:
        b.add.R2(astichi.compile("pass"))
        inner.load.add.R2()
    return b.build()


print(prelude())
print('open AstichiLean in\ndef inputs : Locals := fun k =>\n'
      '  if k = "x" then some (.int 11) else if k = "y" then some (.int 22) else\n'
      '  if k = "cost" then some (.int 7) else if k = "price" then some (.int 41) else none')


def examine(label, build, options, expected, *args):
    ordinary = build(**options).to_executable_ast()
    with astichi.observe(CompositionObserver(function="fn")) as session:
        piece = build(**options)
        model = session.finish(piece)
    assert ast.dump(ordinary) == ast.dump(piece.to_executable_ast())
    env = dict(x=11, y=22, price=41)
    exec(compile(ordinary, "<probe>", "exec"), env)
    actual = env["fn"](*args)
    decisions = [(d.owner, d.applied) for u in model.evidence.uses for d in u.decisions]
    print(label, "expected", expected, "got", actual, decisions, file=sys.stderr)
    print(model.definition(label))
    print(f"open AstichiLean in\nexample : ({label} basic inputs).1 = "
          f".error (.returned (.int {actual})) := rfl")


for label, save, reuse in [
    ("oneShot", False, True), ("fresh", True, False), ("reused", True, True)
]:
    examine(label, assemble, dict(save=save, reuse=reuse), 11)
for cut in ("none", "before", "after"):
    for reuse in (False, True):
        for replace in ("", "A", "B", "AB"):
            expect = 7 if replace == "AB" else 41
            label = cut + ("Same" if reuse else "New") + replace
            examine(label, nested, dict(cut=cut, reuse=reuse, replace=replace), expect, 7)

for theorem, lhs, rhs, left, right in [
    ("reuseBreaksStaging", "reused", "oneShot", 22, 11),
    ("reuseLosesOuter", "noneSameB", "noneNewB", 7, 41),
    ("reuseLosesOuterBefore", "beforeSameB", "beforeNewB", 7, 41),
    ("reuseLosesOuterAfter", "afterSameB", "afterNewB", 7, 41),
]:
    print(f"""open AstichiLean in
theorem {theorem} : ({lhs} basic inputs).1 ≠ ({rhs} basic inputs).1 := by
  have a : ({lhs} basic inputs).1 = .error (.returned (.int {left})) := rfl
  have b : ({rhs} basic inputs).1 = .error (.returned (.int {right})) := rfl
  rw [a, b]
  intro h
  cases h
#print axioms {theorem}""")


# An extra review assertion using only the exported Lean table for this build.
print("""
theorem survivingOfferMissed :
    noneSameBSupported [4, 3, 2, 0] [4, 3] 0 "cost" = true ∧
    noneSameBAllowed3At0 = false ∧ noneSameBAllowed3At1 = false := by decide
#print axioms survivingOfferMissed""")
```
