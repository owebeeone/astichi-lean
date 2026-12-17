"""Cross the binding boundary with real Astichi decisions and open Lean terms."""

import ast
from dataclasses import replace

from astichi_lean import (
    Unsupported,
    compile_bindings,
    prelude,
    project,
)


def check_snapshots(astichi, definitions, equations):
    # Only the two class bodies below. Run the body in a separate namespace
    # with outer reads, discard class writes, and propagate failure.
    definitions.append("""open AstichiLean in
def evidenceMachine : Machine Locals := { basic with
  buildClass := fun _ _ body s => match body s with
    | (.ok _, _) => (.ok .nil, s)
    | (.error e, _) => (.error e, s) }""")

    def check(label, built, *, nested=True):
        snapshot = built.binding_snapshot()
        executable = built.to_executable_ast()
        if ast.dump(snapshot.tree) != ast.dump(executable):
            raise AssertionError("requesting evidence changed execution")
        plan = compile_bindings(snapshot, function="fn")
        definitions.append(plan.definition(label))
        if not plan.children or (nested and not plan.children[0][1].children):
            raise AssertionError("missing open contribution")

        # Supply stale or incomplete evidence without changing the tree.
        changed = next(
            item for item in snapshot.decisions if item.source_name == "renamed"
        )
        for invalid in [
            replace(snapshot, decisions=snapshot.decisions[:-1]),
            replace(snapshot, statements=snapshot.statements[:-1]),
            replace(snapshot, decisions=snapshot.decisions + (changed,)),
            replace(
                snapshot,
                decisions=tuple(
                    (
                        replace(item, emitted_name="wrong_binding")
                        if item is changed
                        else item
                    )
                    for item in snapshot.decisions
                ),
            ),
        ]:
            try:
                compile_bindings(invalid, function="fn")
            except Unsupported:
                continue
            raise AssertionError("accepted invalid evidence")
        ns = {"renamed": 22}
        exec(compile(ast.fix_missing_locations(executable), "<binding>", "exec"), ns)
        return plan, ns["fn"]

    # Supply the expected result independently of either engine's spelling.
    for suffix, result, shared in (
        ("Resolved", "renamed", False),
        ("Authored", "x", False),
        ("PassOnly", None, False),
        ("Shared", "renamed", True),
        ("SharedSource", "x", True),
    ):
        b = astichi.build()
        host = astichi.compile(
            "def fn():\n astichi_import(x)\n astichi_hole(a)"
            + (f"\n return {result}" if result else "")
        )
        b.add.Host(host.bind_identifier(x="renamed"))
        if shared:
            writer = astichi.compile("astichi_import(x,outer_bind=True)\nx=5\nz=x")
        else:
            writer = astichi.compile(
                "slot__astichi_arg__=5\nz=astichi_pass(x,outer_bind=True)"
                + ("" if result else "\nreturn z")
            ).bind_identifier(slot="renamed")
        b.add.Writer(writer)
        b.Host.a.add.Writer()
        label = "function" + suffix
        plan, run = check(label, b.build(), nested=False)
        expected = 5 if shared else 22
        if run() != expected:
            raise AssertionError(f"{label} returned the wrong value")
        equations.extend(
            [
                f"example : ({label} basic identityEnv).1 = .error (.returned (.int {expected})) := rfl",
                f'example : ({label} basic identityEnv).2 "z" = some (.int {expected}) := rfl',
                f'example : ({label} basic identityEnv).2 "renamed" = some (.int {expected}) := rfl',
            ]
        )

    for label, statement in (("evidenceRead", "z=x"), ("evidenceWrite", "x=5")):
        b = astichi.build()
        b.add.Host(astichi.compile("def fn():\n astichi_hole(a)\n return renamed"))
        wrapper = astichi.compile("class C:\n astichi_import(x)\n astichi_hole(b)")
        b.add.Wrapper(wrapper.bind_identifier(x="renamed"))
        b.add.Leaf(astichi.compile("astichi_import(x,outer_bind=True)\n" + statement))
        b.Host.a.add.Wrapper()
        b.Wrapper.b.add.Leaf()
        plan, run = check(label, b.build())
        nested = plan.children[0][1].children[0][1]
        definitions.append(nested.fragment.definition(label + "Body"))
        selected = (
            plan.fragment.root.body.statements[0].inserted[0].body.statements[0].body
        )
        definitions.append(
            project(plan.fragment, selected).definition(label + "Selected")
        )
        equations.append(
            f"example {{S : Type}} (m : Machine S) : {label}Body m = {label}Selected m := rfl"
        )
        if run() != 22:
            raise AssertionError("class body changed the outer value")
        if statement == "z=x":
            equations.append(
                f'example : ({label}Body basic identityEnv).2 "z" = some (.int 22) := rfl'
            )
        else:
            equations.append(
                f'example : ({label}Body basic identityEnv).2 "renamed" = some (.int 5) := rfl'
            )
            equations.append(
                f'example : ({label} evidenceMachine identityEnv).2 "renamed" = some (.int 22) := rfl'
            )
        equations.append(
            f"example : ({label} evidenceMachine identityEnv).1 = .error (.returned (.int 22)) := rfl"
        )

    # A class in an untaken branch still contributes to lexical hygiene.
    b = astichi.build()
    host = astichi.compile(
        "def fn():\n astichi_hole(a)\n renamed=5\n return astichi_pass(k)"
    )
    cls = astichi.compile(
        "if False:\n class C:\n  astichi_import(x)\n  astichi_hole(b)"
    )
    b.add.Host(host.bind_identifier(k="renamed"))
    b.add.Wrapper(cls.bind_identifier(x="renamed"))
    b.add.Leaf(astichi.compile("astichi_import(x,outer_bind=True)\nz=x"))
    b.Host.a.add.Wrapper()
    b.Wrapper.b.add.Leaf()
    _, run = check("evidenceUntaken", b.build())
    if run() != 5:
        raise AssertionError("unreachable class captured the host's assignment")
    equations.append(
        "example : (evidenceUntaken basic identityEnv).1 = .error (.returned (.int 5)) := rfl"
    )

    # A multi-statement contribution needs sequence associativity when flattened.
    b = astichi.build()
    b.add.Host(astichi.compile("def fn(x):\n astichi_hole(body)\n return x"))
    b.add.First(astichi.compile("x=1\nfoo=2"))
    b.add.Second(astichi.compile("x=3"))
    b.Host.body.add.First()
    b.Host.body.add.Second()
    built = b.build()
    siblings = compile_bindings(built.binding_snapshot(), function="fn")
    if len(siblings.children) != 2:
        raise AssertionError("distinct insertions were merged")
    ns = {}
    exec(compile(built.to_executable_ast(), "<siblings>", "exec"), ns)
    if ns["fn"](22) != 22:
        raise AssertionError("an inserted local captured a parameter")
    definitions.append(siblings.definition("evidenceSiblings"))
    equations.append(
        'example : (evidenceSiblings basic (fun n => if n = "x" then some (.int 22) else none)).1 = .error (.returned (.int 22)) := rfl'
    )

    b = astichi.build()
    b.add.Outer(
        astichi.compile("astichi_import(x)\nastichi_hole(f)").bind_identifier(
            x="renamed"
        )
    )
    fn = astichi.compile(
        "def fn():\n astichi_import(x,outer_bind=True)\n astichi_hole(a)\n renamed=5\n return astichi_pass(k)"
    )
    b.add.Fn(fn.bind_identifier(k="renamed"))
    b.add.Middle(astichi.compile("if False: astichi_hole(b)"))
    b.add.Leaf(astichi.compile("astichi_import(x,outer_bind=True)\nz=x"))
    b.Outer.f.add.Fn()
    b.Fn.a.add.Middle()
    b.Middle.b.add.Leaf()
    plan, run = check("evidenceSlice", b.build())
    if run() != 22:
        raise AssertionError("private assignment captured the outer return")
    body = plan.fragment
    definitions.append(
        project(body, body.root.body, start=-2).definition("evidenceTail")
    )
    for name in ("evidenceTail", "evidenceSlice", "evidenceSliceActual"):
        equations.append(
            f"example : ({name} basic identityEnv).1 = .error (.returned (.int 22)) := rfl"
        )


if __name__ == "__main__":
    import astichi

    defs = [
        prelude(),
        'open AstichiLean in\ndef identityEnv : Locals := fun n => if n = "renamed" then some (.int 22) else none',
    ]
    equations = []
    check_snapshots(astichi, defs, equations)
    print("\n\n".join([*defs, "open AstichiLean", *equations]))
