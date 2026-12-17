# Remaining binding identity errors

Historical findings for the reviewed revision. The
[snapshot follow-up](../VALIDATION.md#binding-snapshots) also identified a
Python stitcher defect in the original class oracle. The explicit outer
read must see 22. Reproducing the original mismatch requires the earlier
client as well as the reviewed translator.

**NO-GO at `1f4d470090600a8f0994c037d600453d8be0cc4f`.**
The [Code](AstichiLeanBindingIdentity-ReviewCode-3.md) and
[State](AstichiLeanBindingIdentity-ReviewState-3.md) reports agree that
a class-local declaration can incorrectly join two bindings. State also
found a projection that checks an obsolete binding. Both problems
break the [composition requirement](AstichiLeanBindingIdentity.md).
They are defects in the translator. They give no evidence that Lean's
kernel or the cycle checker is incorrect.

## What the witnesses establish

* **Code P0-36 and State P0-38.** When a class is itself inserted,
  an import in that class can provide a name without granting access to
  the outer binding. The resolver counts it as forwarding ownership.
  The projected class proves a read of 22 while the client generates
  an unbound name. A write to the same key appears to replace 22 with 5
  in the projection even though the client writes to a private name.
  The State variant returns a wrong result even with an unreachable class.
* **State P0-39.** Selecting a slice excludes an earlier read of x.
  A later enclosing import maps x to renamed. The full check detects
  the collision but the slice checks facts from before the substitution.
  The emitted model returns 5 and the executable returns 22.

Both are blocking. For these patterns inspect and translate the client's
materialized executable tree before relying on a proof. A manually wired
term or a successful Lean run alone does not validate the wiring.

## Decision after the review limit

The two regular corrections and final local correction have been reviewed.
The next decision is whether to authorize a further correction or accept
the limitation. I recommend keeping the gate closed. Distinguish shell
imports from declarations that only supply names when checking the owner
path. Replay resolved excluded occurrences under the final environment
when validating a projection. Use the two reproductions below, the State
class variant and both binding orders as acceptance checks alongside
a valid shell forwarding chain and unrelated destination controls.
No sibling or environment change is needed.

## Reproduce at the reviewed revision

Use the [survey prerequisites](../README.md#reproduce) with Python
assertions enabled. The script deliberately asserts the discrepancies
on this revision. It runs fixed examples in memory.

```sh
ASTICHI_LOWER_ENGINE=python PYTHONPATH=src:../astichi/src:../yidl/src python - <<'PY'
import ast
import subprocess

import astichi
from astichi_lean import compile_fragment, prelude, project

host = astichi.compile("def fn():\n astichi_hole(a)\n return renamed")
wrapper = astichi.compile("class C:\n astichi_import(x)\n astichi_hole(b)")
proof = [prelude(), "open AstichiLean", """
def env : Locals := fun n => if n = "renamed" then some (.int 22) else none
"""]


def witness(name, operation):
    leaf = astichi.compile("astichi_import(x,outer_bind=True)\n" + operation)
    b = astichi.build()
    b.add.Host(host)
    b.add.Wrapper(wrapper.bind_identifier(x="renamed"))
    b.add.Leaf(leaf)
    b.Host.a.add.Wrapper()
    b.Wrapper.b.add.Leaf()
    tree = b.build().to_executable_ast()
    print(ast.unparse(tree))
    entry = compile_fragment(host.tree, function="fn")
    outer = compile_fragment(wrapper.tree).bind_identifier(x="renamed")
    model = entry.fill("a", outer).fill("b", compile_fragment(leaf.tree))
    selected = model.root.body.statements[0].inserted[0].body.statements[0].body
    proof.append(project(model, selected).definition(name))
    actual = ast.Module(body=tree.body[0].body[0].body, type_ignores=[])
    proof.append(compile_fragment(actual).definition(name + "Tree"))
    ns = {"renamed": 22}
    exec(compile(ast.fix_missing_locations(tree), "<example>", "exec"), ns)
    return ns["fn"]


read = witness("classRead", "z=x")
try:
    read()
except NameError as error:
    missing = error.name
else:
    raise AssertionError("expected an unbound class-body read")
assert witness("classWrite", "x=5")() == 22
proof.append(f"""
example : (classRead basic env).2 "z" = some (.int 22) := rfl
example : (classReadTree basic env).1 = .error (.unsupported "unbound {missing}") := rfl
example : (classWrite basic env).2 "renamed" = some (.int 5) := rfl
example : (classWriteTree basic env).2 "renamed" = some (.int 22) := rfl
""")

outer = astichi.compile("astichi_import(x)\nastichi_hole(f)")
fn = astichi.compile("def fn():\n astichi_import(x,outer_bind=True)\n astichi_hole(a)\n renamed=5\n return astichi_pass(k)")
middle = astichi.compile("if False: astichi_hole(b)")
leaf = astichi.compile("astichi_import(x,outer_bind=True)\nz=x")
b = astichi.build()
b.add.Outer(outer.bind_identifier(x="renamed"))
b.add.Fn(fn.bind_identifier(k="renamed"))
b.add.Middle(middle)
b.add.Leaf(leaf)
b.Outer.f.add.Fn()
b.Fn.a.add.Middle()
b.Middle.b.add.Leaf()
tree = b.build().to_executable_ast()
print(ast.unparse(tree))
ns = {"renamed": 22}
exec(compile(ast.fix_missing_locations(tree), "<example>", "exec"), ns)
assert ns["fn"]() == 22
body = compile_fragment(fn.tree, function="fn").bind_identifier(k="renamed")
body = body.fill("a", compile_fragment(middle.tree)).fill("b", compile_fragment(leaf.tree))
partial = project(body,body.root.body,start=-2)
shell = compile_fragment(outer.tree).bind_identifier(x="renamed")
assert shell.fill("f",body).issues
stage = shell.fill("f",partial)
proof.append(stage.definition("stale"))
proof.append(compile_fragment(tree, function="fn").definition("actual"))
proof.append("""
example : (stale basic env).1 = .error (.returned (.int 5)) := rfl
example : (actual basic env).1 = .error (.returned (.int 22)) := rfl
""")
subprocess.run(["lean", "-DwarningAsError=true", "--stdin"],
               input="\n".join(proof), text=True, check=True)
print("Reproduced both binding errors.")
PY
```
