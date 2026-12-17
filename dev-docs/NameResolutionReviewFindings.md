# Findings at the end of the previous name resolution review

Historical baseline. See the [new phase](AstichiLeanNamePhase.md)
for the response to these three findings.

Both [Code](AstichiLeanResolution-ReviewCode-3.md) and
[State](AstichiLeanResolution-ReviewState-3.md) withheld acceptance
at `7c89696b1414e6162e1fe84b27003059d5a8bdc5`. The four findings that prompted
the work and the cases from the first three review passes have regression
coverage. Three more cases remain. All reproduce on that commit.
These are limitations of the translation. The cycle proof file is unchanged.

| Finding | Observed impact | Suggested correction and test |
|---|---|---|
| Code P0-21 and State P0-20 | A keyed call through `astichi_pass` resolving to `sorted` reports an unbound name on empty locals. The materialized tree returns `[]`. This is false composition. | Recognize the lowered local reference and dispatch on its resolved spelling. Compare both marker forms, missing and recorded lookup, independent applications and the five orders. |
| Code P2-19 and State P2-8 | Projecting a block inside an inserted statement before filling an expression can lose the host's supplier. Reversing the order closes the import. | Carry the supplies visible to explicit reads across the statement boundary separately from ordinary-name substitution. Check the inserted body and a conditional sub-block. |
| Code P2-20 | A keyed call with a lambda that shadows an import can silently read a different identifier from the executable tree. | Check the lambda scope before specializing a keyed call. Reject the conflicting binder and retain a control with a distinct name. |

Each finding blocks general acceptance of the reviewed change. For
affected inputs, check the executable AST before relying on an equation
about the composed model. In particular, inspect the actual lambda
binding and use sites. These observations establish no production bug
in Lifecycle. A separate review of any client-side hygiene issue would
require its own scope.

## Reproduction

Run from this repository with the [survey prerequisites](../README.md#reproduce)
on PATH and assertions enabled. This is a failing-behavior witness.
A successful run confirms the three discrepancies at the reviewed revision.

```sh
ASTICHI_LOWER_ENGINE=python PYTHONPATH=src:examples:../astichi/src:../yidl/src python - <<'PY'
import ast
import subprocess

import astichi
from astichi_lean import ImportedName, compile_fragment as F, prelude, project
from resolution import orders


def materialize(host, bindings, middle=None, leaf=None):
    builder = astichi.build()
    builder.add.Host(host.bind_identifier(**bindings))
    if middle is not None:
        builder.add.Middle(middle)
        builder.add.Leaf(leaf)
        builder.Host.a.add.Middle()
        builder.Middle.b.add.Leaf()
    tree = builder.build().to_executable_ast()
    print(ast.unparse(tree))
    return tree


proof = [prelude(), "open AstichiLean"]
host = astichi.compile("astichi_import(f)\nastichi_hole(a)")
mid = astichi.compile("astichi_import(f)\nreturn astichi_hole(b)")
for flag, name in [("outer_bind", "explicit"), ("bound", "serialized")]:
    leaf = astichi.compile(f"astichi_pass(f,{flag}=True)([],key=lambda v:v.rank)")
    tree = materialize(host, {"f": "sorted"}, mid, leaf)
    actual = name + "Tree"
    proof.extend([
        F(tree).definition(actual),
        f"example : ({actual} basic (fun _ => none)).1 = .error (.returned (.items [])) := by\n"
        f"  simp [{actual}, sortedBy, bindE, pureE, evalAll, basic, stop]",
    ])
    for i, assembled in enumerate(
        orders(F(host.tree), F(mid.tree), F(leaf.tree.body[0].value), f="sorted")
    ):
        composed = name + str(i)
        proof.extend([
            assembled.definition(composed),
            f'example : ({composed} basic (fun _ => none)).1 = .error (.unsupported "unbound sorted") := rfl',
        ])

host = astichi.compile("astichi_import(x)\nastichi_hole(a)")
for prefix in ["", "if True: "]:
    mid = astichi.compile(prefix + "return astichi_hole(b)")
    leaf = astichi.compile("astichi_pass(x)+1")
    materialize(host, {"x": "renamed"}, mid, leaf)
    stage = F(host.tree).bind_identifier(x="renamed").fill("a", F(mid.tree))

    def select(piece):
        block = piece.root.body.statements[1].inserted[0].body
        return project(piece, block.statements[0].yes if prefix else block)

    read = F(leaf.tree.body[0].value)
    assert select(stage).fill("b", read).holes == (ImportedName("x"),)
    assert select(stage.fill("b", read)).closed

host = astichi.compile("astichi_import(x)\nreturn f([],key=lambda x:x.rank)")
tree = materialize(host, {"x": "renamed"})
lam = tree.body[0].value.keywords[0].value
assert lam.args.args[0].arg != lam.body.value.id
assert 'readVar "renamed"' in F(host.tree).bind_identifier(x="renamed").definition()
subprocess.run(["lean", "-DwarningAsError=true", "--stdin"], input="\n\n".join(proof), text=True, check=True)
print("Reproduced all three findings.")
PY
```
