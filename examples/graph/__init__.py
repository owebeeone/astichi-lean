"""An independent graph obligation over the generator's open state machine."""

from pathlib import Path

from astichi_lean import compile_fragment, ir, prelude, project
from astichi_lean.fragment import walk
from astichi_lean.lean import quote

HERE = Path(__file__).parent


def definitions(tree, *, function: str, reporter: str) -> str:
    """Select the nested function, its inner loop and the following driver.

    All emitters use the same operation tree. Projection supplies intermediate
    terms for rewriting in Lean. No Python template matching or DFS translation.
    """
    program = compile_fragment(tree)
    containers = [
        (b, i, f)
        for b, _ in walk(program.root)
        if isinstance(b, ir.Block)
        for i, f in enumerate(b.statements)
        if isinstance(f, ir.Function) and f.name == function
    ]
    if len(containers) != 1:
        raise ValueError("expected one nested function")
    outer, i, fn = containers[0]
    if i < 4 or i + 2 >= len(outer.statements):
        raise ValueError("missing initialization or driver")
    reporters = [
        f
        for f in outer.statements[:i]
        if isinstance(f, ir.Function) and f.name == reporter
    ]
    if len(reporters) != 1:
        raise ValueError("missing or ambiguous diagnostic function")
    r = outer.statements.index(reporters[0])
    if not r:
        raise ValueError("missing initial counter")
    children = [s for s in fn.body.statements if isinstance(s, ir.Loop)]
    driver = outer.statements[i + 1]
    if len(children) != 1 or not isinstance(driver, ir.Loop):
        raise ValueError("this obligation needs an inner loop and a driver loop")
    return "\n\n".join(
        [
            program.definition("operation"),
            project(program, program.root.body, stop=2).definition("readInputs"),
            project(program, fn.body).definition("callback"),
            project(program, fn.body, start=0, stop=1).definition("guardA"),
            project(program, fn.body, start=1, stop=2).definition("guardB"),
            project(program, fn.body, start=2).definition("descend"),
            project(program, outer, start=i - 4, stop=i + 1).definition("setup"),
            project(program, outer, start=r - 1, stop=r + 1).definition(
                "reporterSetup"
            ),
            project(program, reporters[0].body, start=-1).definition("deliver"),
            project(program, reporters[0].body, stop=1).definition("increment"),
            project(program, outer, start=i + 2, stop=i + 3).definition(
                "diagnosticGate"
            ),
            project(program, children[0].body).definition("innerIteration"),
            project(
                program, fn.body, start=fn.body.statements.index(children[0]) + 1
            ).definition("afterLoop"),
            project(program, driver).definition("driver"),
            project(program, driver.body).definition("outerIteration"),
        ]
    )


def roles(bindings: dict[str, str]) -> str:
    if any(not name.isascii() or not name.isidentifier() for name in bindings):
        raise ValueError("invalid role")
    if len(set(bindings.values())) != len(bindings):
        raise ValueError("ambiguous role bindings")
    return "\n".join(
        f"@[match_pattern] def Role.{name} : String := {quote(value)}"
        for name, value in bindings.items()
    )


def proof_module(tree, bindings: dict[str, str]) -> str:
    return "\n\n".join(
        [
            prelude(),
            (HERE / "Graph.lean").read_text(),
            definitions(
                tree, function=bindings["visit"], reporter=bindings["diagnostic"]
            ),
            roles(bindings),
            (HERE / "Proof.lean").read_text(),
        ]
    )
