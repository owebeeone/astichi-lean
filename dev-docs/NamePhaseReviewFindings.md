# Open findings after consolidating name resolution

[Code](AstichiLeanNamePhase-ReviewCode-3.md) and
[State](AstichiLeanNamePhase-ReviewState-3.md) withheld acceptance at
`30e664fcdf3a75de4aa84d299860dc77c1ed9837`. The [previous three defects](NameResolutionReviewFindings.md)
were fixed. Two further defects remain in function-local import handling.
Both block acceptance. The review-loop limit has been reached.

These findings describe the historical revision. See the [binding identity follow-up](AstichiLeanBindingIdentity.md) for the next gate.

## Impact and recommendation

* **State P0-29, false composition.** A contributed write can capture the
  destination of a local import. Astichi gives the write a private name
  while the Lean model writes the outer variable. Starting from 22, the
  executable function returns 22. The composed term returns 5. A proof
  about the assembled fragments can therefore give a wrong answer for
  the generated Python. Check destination reads and distinguish a private
  local from a write through a supplied identifier.
* **Code P2-25 and State P2-11, valid write rejected.** Both reviewers
  independently identified this. An inserted writer explicitly imports
  `x` and writes through it. Binding `x` to `renamed` makes the target
  `renamed`. The check still sees the authored `x` and rejects the whole
  assembly. Compare resolved targets in assignments and loops, retaining
  a control that rejects an unimported shadow.

For these cases inspect and translate the materialized executable AST.
Treat fragment-level proofs as insufficient until the mismatch is resolved.
A further redesign should represent binding identity for each contributed
read and write before deciding whether two occurrences collide. Use both
examples below, both fill orders, projection and the earlier regression
suite as acceptance criteria. These findings do not establish a bug in
Lifecycle or change the cycle theorem.

## Reproduction

Run in this repository with the [survey prerequisites](../README.md#reproduce)
and Python assertions enabled. The script uses fixed local examples.
Success reproduces the two discrepancies at the reviewed revision.

```sh
ASTICHI_LOWER_ENGINE=python PYTHONPATH=src:../astichi/src:../yidl/src python - <<'PY'
import ast
import subprocess
import astichi
from astichi_lean import compile_fragment as F, prelude

proof = [prelude(), "open AstichiLean", """
def env : Locals := fun n => if n = "renamed" then some (.int 22) else none
"""]


def example(label, result, assignment, read=None):
    root = astichi.compile(
        "def fn():\n astichi_import(x)\n astichi_hole(a)\n return " + result
    )
    writer = astichi.compile(assignment)
    builder = astichi.build()
    builder.add.Host(root.bind_identifier(x="renamed"))
    builder.add.Writer(writer)
    builder.Host.a.add.Writer()
    host = F(root.tree, function="fn")
    step = F(writer.tree)
    early = host.bind_identifier(x="renamed").fill("a", step)
    late = host.fill("a", step).bind_identifier(x="renamed")
    proof.extend([host.definition(label + "Host"), step.definition(label + "Step")])
    terms = f'{label}Host m "renamed" ({label}Step m "renamed")'
    if read:
        reader = astichi.compile(read)
        builder.add.Reader(reader)
        builder.Host.b.add.Reader()
        value = F(reader.tree.body[0].value)
        early, late = early.fill("b", value), late.fill("b", value)
        proof.append(value.definition(label + "Read"))
        terms += f' ({label}Read.operand m "renamed")'
    tree = builder.build().to_executable_ast()
    print(ast.unparse(tree))
    namespace = {"renamed": 22}
    exec(compile(ast.fix_missing_locations(tree), "<fixture>", "exec"), namespace)
    actual = namespace["fn"]()
    proof.append(F(tree, function="fn").definition(label + "Tree"))
    if label == "capture":
        assert actual == 22
        proof.extend([early.definition("firstFill"), late.definition("lastFill")])
        proof.append(f"example {{S : Type}} (m : Machine S) : {terms} = firstFill m := rfl")
        for name, value in [("captureTree", 22), ("firstFill", 5), ("lastFill", 5)]:
            proof.extend([
                f"example : ({name} basic env).1 = .error (.returned (.int {value})) := rfl",
                f'example : ({name} basic env).2 "z" = some (.int {value}) := rfl',
            ])
    else:
        assert actual == 2
        for part in (early, late):
            assert any("shadowed boundary" in i.reason for i in part.issues)
        proof.extend([
            f"example {{S : Type}} (m : Machine S) : {terms} = writerTree m := rfl",
            "example : (writerTree basic env).1 = .error (.returned (.int 2)) := rfl",
        ])


example("capture", "renamed", "renamed=5\nz=astichi_pass(x,outer_bind=True)")
example("writer", "astichi_hole(b)", "astichi_import(x,outer_bind=True)\nx=1",
        "astichi_pass(x,outer_bind=True)+1")
subprocess.run(["lean", "-DwarningAsError=true", "--stdin"],
               text=True, input="\n\n".join(proof), check=True)
print("Reproduced both defects.")
PY
```

## Separate performance observation

Code P3-3 is nonblocking. Nesting
`astichi_pass(f)(E,kw__astichi_arg__=lambda v:astichi_pass(x).rank)`
around an initial `E = []` and emitting the definition of `return E`
produced 1,253 characters at depth one, 83,573 at four and 1,337,973
at six. Repeated conditional branches copy the same call. Sharing the
argument computation and adding a growth test could reduce the cost
of generating and checking deeply nested symbolic calls. This optimization
was outside the correction and has no bearing on the verdict.
