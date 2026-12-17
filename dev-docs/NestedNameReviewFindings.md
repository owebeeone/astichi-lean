# Four composition findings at the prior checkpoint

This is a historical failure recipe for `df9e323`. Run the
[resolution checks](../examples/resolution.py) through the scope fixture
for the current expectations.

The [Code](AstichiLeanNestedNames-ReviewCode-3.md) and
[State](AstichiLeanNestedNames-ReviewState-3.md) reviews withheld acceptance
of `df9e3235036cc0e3182efc7b54152652bddd2993`. The lane owner reproduced
all four cases independently at that revision. The first two can give a
checked proof about the wrong computation. The other two block translation
or leave an extra parameter.

| Finding | Observed failure | Required correction and control |
|---|---|---|
| Code P0-12 | The composed term returns the exception object and deletes `renamed`. The materialized tree returns 22 and keeps `renamed`. | Keep the exception alias distinct from an imported name. Check the result and both final bindings. |
| State P0-12 | With a middle import, the materialized expression returns `[10]`. Without it the result is `[23]`. The composed terms are definitionally equal. | Preserve whether insertion rewrites the target as well as the read. Check the two cases with identical supplied names. |
| Code P2-16 | An unpacking loop with an imported target becomes unsupported. | Carry symbolic target names through unpacking and compare standalone, bound and materialized routes. |
| State P2-7 | A class-local import stays open in three of five orders when used from a base expression or decorator. | Make the same class declarations visible to both sites. All five orders must close and agree. |

The graph module remains unchanged. These examples concern other
compositions. They do not establish a production bug in any reference
project. Use the materialized tree to inspect affected assemblies, with
the usual assumptions about the translator and runtime model.

## Reproduce the outstanding failures

Run the following from this repository with the same Astichi checkout
and environment as [the survey](../README.md#reproduce), Python 3.12
and Lean 4.37.0 on PATH. Leave Python assertions enabled. **Success
reproduces the defects** at this commit. The Lean comparisons use
the same lowerer and machine for both paths.

```sh
ASTICHI_LOWER_ENGINE=python PYTHONPATH=src:../astichi/src:../yidl/src python - <<'PY'
import ast, astichi, subprocess
from astichi_lean import compile_fragment as f, prelude

root = astichi.compile("astichi_import(x)\nastichi_hole(a)")
mid = astichi.compile(
    "astichi_import(x,bound=True)\ntry: raise error\nexcept BaseException as x: astichi_hole(b)"
)
leaf = astichi.compile("return astichi_pass(x,outer_bind=True)")
b = astichi.build()
b.add.Root(root.bind_identifier(x="renamed"))
b.add.Mid(mid)
b.add.Leaf(leaf)
b.Root.a.add.Mid()
b.Mid.b.add.Leaf()
tree = b.build().to_executable_ast()
print(ast.unparse(tree))
r, m, l = map(lambda p: f(p.tree), (root, mid, leaf))
early = r.bind_identifier(x="renamed").fill("a", m).fill("b", l)
late = r.fill("a", m.fill("b", l)).bind_identifier(x="renamed")
assert not early.holes and not late.holes
loop = astichi.compile(
    "astichi_import(y)\nfor y,z in [(1,2)]: return y"
).bind_identifier(y="x")
assert any("unsupported For" in issue.reason for issue in f(loop.tree).issues)
assert (
    f(loop.tree).issues
    and r.fill("a", f(loop.tree)).bind_identifier(x="renamed").issues
    and r.bind_identifier(x="renamed").fill("a", f(loop.tree)).issues
)
b = astichi.build()
b.add.Root(root.bind_identifier(x="renamed"))
b.add.Loop(loop)
b.Root.a.add.Loop()
loop_tree = b.build().to_executable_ast()
print(ast.unparse(loop_tree))
proof = [
    prelude(),
    early.definition("early"),
    late.definition("late"),
    f(tree).definition("actual"),
    f(loop_tree).definition("loopTree"),
]
proof.append("""
open AstichiLean
def env : Locals := fun k => if k = "error" then some (.obj 7) else some (.int 22)
example : (early basic env).1 = .error (.returned (.obj 7)) := rfl
example : (late basic env).1 = .error (.returned (.obj 7)) := rfl
example : (late basic env).2 "renamed" = none := rfl
example : (actual basic env).1 = .error (.returned (.int 22)) := rfl
example : (actual basic env).2 "renamed" = some (.int 22) := rfl
example : (loopTree basic env).1 = .error (.returned (.int 1)) := rfl
""")
p = subprocess.run(
    ["lean", "-DwarningAsError=true", "--stdin"],
    input="\n\n".join(proof),
    text=True,
    capture_output=True,
)
assert p.returncode == 0, p.stdout + p.stderr

proof = [prelude()]
for kind, top, mid, leaf in [
    (
        "marker",
        "astichi_import(x)\nastichi_hole(a)",
        "astichi_import(x,outer_bind=True)\nreturn astichi_hole(b)",
        "[astichi_pass(x,outer_bind=True)+1 for x in [9]]",
    ),
    (
        "simple",
        "astichi_import(x)\nastichi_hole(a)",
        "return astichi_hole(b)",
        "[astichi_pass(x,outer_bind=True)+1 for x in [9]]",
    ),
    (
        "bases",
        "class Cl(astichi_hole(a)):\n    astichi_import(x)\n    pass",
        "astichi_hole(b).__base__",
        "astichi_pass(x).Base",
    ),
    (
        "deco",
        "@astichi_hole(a)\nclass Cl:\n    astichi_import(x)\n    pass",
        "astichi_hole(b).__base__",
        "astichi_pass(x).Base",
    ),
]:
    r, m, l = map(astichi.compile, [top, mid, leaf])
    b = astichi.build()
    b.add.Root(r.bind_identifier(x="renamed"))
    b.add.Mid(m)
    b.add.Leaf(l)
    b.Root.a.add.Mid()
    b.Mid.b.add.Leaf()
    tree = b.build().to_executable_ast()
    print(kind, ast.unparse(tree))
    r, m, l = (
        f(r.tree),
        f(m.tree if kind in ["marker", "simple"] else m.tree.body[0].value),
        f(l.tree.body[0].value),
    )
    midfilled = m.fill("b", l)
    early = r.bind_identifier(x="renamed")
    partial = r.fill("a", m)
    values = [
        early.fill("a", m).fill("b", l),
        partial.bind_identifier(x="renamed").fill("b", l),
        early.fill("a", midfilled),
        partial.fill("b", l).bind_identifier(x="renamed"),
        r.fill("a", midfilled).bind_identifier(x="renamed"),
    ]
    if kind in ["bases", "deco"]:
        assert [tuple(h.name for h in v.holes) for v in values] == [("x",)] * 3 + [
            ()
        ] * 2
    if kind in ["marker", "simple"]:
        proof.extend([values[0].definition(kind), f(tree).definition(kind + "Tree")])
proof.append("""
open AstichiLean
def env : Locals := fun k => some (.int (if k = "renamed" then 22 else 11))
example : (markerTree basic env).1 = .error (.returned (.items [.int 10])) := rfl
example : (simpleTree basic env).1 = .error (.returned (.items [.int 23])) := rfl
example : (marker basic env).1 = .error (.returned (.items [.int 23])) := rfl
example {S : Type} (m : Machine S) : marker m = simple m := rfl
""")
p = subprocess.run(
    ["lean", "-DwarningAsError=true", "--stdin"],
    input="\n\n".join(proof),
    text=True,
    capture_output=True,
)
assert p.returncode == 0, p.stdout + p.stderr
print("Reproduced all four open findings.")
PY
```
