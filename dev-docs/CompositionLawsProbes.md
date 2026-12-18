# Two ways to lose a binding

18 December 2026 · Read-only baseline for the [composition laws](CompositionLaws.md)

Astichi `eef76bd8e8633b330486623e7da2617a0a8acf66`, Python 3.14,
Python and native modes from a clean source export with a fresh native build.
Each probe starts a new interpreter per mode with `ASTICHI_LOWER_ENGINE`
set to `python` or `native`. These probes compare the public executable
AST with a prediction from the builder inputs. Native mode can share
lowering with Python. Neither independence of those paths nor a new Lean
run is claimed.

## A. Staging and reuse

Give each layer a simultaneous permutation of the incoming names.
Read `x` at the bottom. Compute the answer on the original list of
maps by applying them **from the inside out**. The expected value is
independent of every builder decision, including which fragments it
thinks it inserted.

| Maps at each layer | Depth | Cases per mode | Wrong in one build | Wrong staged with fresh pieces | Wrong staged with reuse |
|---|---|---:|---:|---:|---:|
| Identity or exchange x/y | 1 through 4 | 120 | 0 | 0 | 11 |
| Exchange y/z or exchange x/y | 1 through 3 | 56 | 0 | 0 | 5 |

Both modes produced the same rows and failing words. Each word was
tried in four ways. Each tree contained one return. In the first family,
the failure counts by depth were 0, 1, 3, 7. All failures had a positive
even count of swaps and returned 22 instead of 11. With three identical
swaps, both one swap and three give 22. A value alone cannot count the
applications. In the second family, `001` gave 33 instead of 22 and
`010` gave 22 instead of 33. Those words have the same multiset of maps.
These families overlap. Counts describe executions, not distinct bugs.

### Compact reproduction

Run the following with Astichi importable in each mode. A bit string
lists owners from outermost to innermost. A cut saves the whole chain
in memory before attaching the reader. Recursion depth, temporal cuts
and map choices are bounded in this probe.

```python
from itertools import product
import ast
import astichi


def check(bits, maps, cut, reuse):
    key = "x"
    for bit in reversed(bits):
        key = maps[bit][key]
    values = dict(x=11, y=22, z=33)
    expected = values[key]

    def make(bit):
        src = "".join(f"astichi_import({k})\n" for k in maps[bit])
        return astichi.compile(src + "astichi_hole(a)").bind_identifier(**maps[bit])

    b = astichi.build()
    b.add.Root(astichi.compile("def fn():\n astichi_hole(top)"))
    shared = {n: make(n) for n in set(bits)}
    parent = b.Root.top
    names = "ABCD"[:len(bits)]
    for name, bit in zip(names, bits):
        b.add(name, shared[bit] if reuse else make(bit))
        getattr(parent.add, name)()
        parent = getattr(b, name).a
    if cut:
        saved = b.build()
        b = astichi.build()
        b.add.Saved(saved)
        owner = b.Saved.Root
        for name in names:
            owner = getattr(owner, name)
        parent = owner.a
    b.add.Leaf(astichi.compile("return astichi_pass(x,outer_bind=True)"))
    parent.add.Leaf()
    tree = b.to_executable_ast()
    assert sum(isinstance(n, ast.Return) for n in ast.walk(tree)) == 1
    exec(compile(tree, "<probe>", "exec"), values)
    return expected, values["fn"]()


for limit, maps in [
    (4, (dict(x="x", y="y"), dict(x="y", y="x"))),
    (3, (dict(x="x", y="z", z="y"), dict(x="y", y="x", z="z"))),
]:
    for n in range(1, limit + 1):
        for bits in product((0, 1), repeat=n):
            for cut, reuse in product((False, True), repeat=2):
                want, got = check(bits, maps, cut, reuse)
                if want != got:
                    print(limit, bits, cut, reuse, want, got)
```

## B. Two histories with the same source

This case needs just one insertion. It does not depend on the handling
of repeated object identities.

```python
import ast
import astichi

swap = astichi.compile(
    "astichi_import(x)\nastichi_import(y)\nastichi_hole(a)"
).bind_identifier(x="y", y="x")
same = astichi.compile(
    "astichi_import(y)\nastichi_import(x)\nastichi_hole(a)"
).bind_identifier(x="x", y="y")
print(swap.emit(provenance=False) == same.emit(provenance=False))
for part in (swap, same):
    for emit in (None, False, True):
        b = astichi.build()
        b.add.Root(astichi.compile("def fn():\n astichi_hole(top)"))
        owner = part if emit is None else astichi.compile(
            part.emit(provenance=emit), source_kind="astichi-emitted"
        )
        b.add.A(owner)
        b.Root.top.add.A()
        b.add.Leaf(astichi.compile("return astichi_pass(x,outer_bind=True)"))
        b.A.a.add.Leaf()
        print(emit, ast.unparse(b.to_executable_ast()))
```

Both sources without provenance contain the following three lines.

```python
astichi_import(y, bound=True)
astichi_import(x, bound=True)
astichi_hole(a)
```

| Original owner | Direct return | Reload without tail | Reload with tail |
|---|---|---|---|
| Swap | y | x | x |
| Reversed declarations, identity map | x | x | x |

Identical input cannot determine two different original maps. A new
insertion ID alone cannot restore the missing bit of information.
The Astichi reference in `docs/reference/materialize-and-emit.md`
requires the body to carry semantics independently of provenance.
The confirmed limitation is loss of the original supplier for a later
edit. This blocks a universal claim about preserving that edit through
today's text format. It does not block closed execution or this design
review. Preserve the distinction in the body for resumable owners or
explicitly refuse the ambiguous operation. The design discusses the
compatibility decision. No format or runtime has been changed.
