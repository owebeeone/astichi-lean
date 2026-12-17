"""Run the observer trial with both example directories on PYTHONPATH."""

from __future__ import annotations

import ast
from hashlib import sha256
from dataclasses import replace
from types import SimpleNamespace
import subprocess
from textwrap import indent

import astichi
from astichi_lean import Unsupported, prelude
from observe import observe
from pair import observe_binding
from operation_observer import Model


def host(statement: str, child: str = "", *, nested: bool = False):
    body = "astichi_import(x)\n" + ("astichi_hole(a)\n" if child else "") + statement
    piece = astichi.compile("def fn():\n" + indent(body, " ")).bind_identifier(
        x="renamed"
    )
    if not child:
        return piece
    b = astichi.build()
    b.add.Host(piece)
    b.add.Child(astichi.compile(child))
    if nested:
        b.add.Wrapper(astichi.compile("astichi_hole(b)"))
        b.Wrapper.b.add.Child()
        b.Host.a.add.Wrapper()
    else:
        b.Host.a.add.Child()
    return b.build()


def check_lean(text: str, *, valid: bool = True) -> None:
    result = subprocess.run(
        ["lean", "-DwarningAsError=true", "--stdin"],
        input=text,
        capture_output=True,
        text=True,
    )
    if valid and result.returncode:
        raise AssertionError(result.stdout[-1200:] + result.stderr[-500:])
    if not valid and (
        not result.returncode
        or "error:" not in result.stdout
        or not any(
            reason in result.stdout
            for reason in (
                "Type mismatch\n  rfl",
                "definitional equality",
                "unsolved goals",
                "simp` made no progress",
            )
        )
    ):
        raise AssertionError("expected a failed Lean equality\n" + result.stdout[-800:])


def main() -> None:
    definitions = [
        prelude(),
        """open AstichiLean in
def initial : Locals := fun k =>
  if k = "x" then some (.int 11) else
  if k = "renamed" || k = "y" then some (.int 22) else none""",
    ]
    count = 0

    def check(
        label: str,
        piece,
        expected: object,
        lean_value: str | None,
        *,
        attribute: bool = False,
    ) -> None:
        nonlocal count
        model = Model()
        observe(piece, "fn", model)
        # This is the first time the observer sees any finished program.
        tree = piece.binding_snapshot().tree
        if ast.dump(tree) != ast.dump(piece.to_executable_ast()):
            raise AssertionError("observer changed the executable")
        assembly = model.finish(tree, "fn")
        env = {"x": 11, "y": 22, "renamed": SimpleNamespace(_=9) if attribute else 22}
        exec(compile(tree, "<observer>", "exec"), env)
        if env["fn"]() != expected:
            raise AssertionError(f"wrong executable result for {label}")
        definitions.append(assembly.definition(label))
        if lean_value:
            definitions.append(
                f"open AstichiLean in\nexample : ({label} basic initial).1 = "
                f".error (.returned ({lean_value})) := rfl"
            )
        count += 1

    private = host("return x", "renamed=5")
    original = astichi.build()
    original.add.Host(
        astichi.compile(
            "def fn():\n astichi_import(x)\n astichi_hole(a)\n return renamed"
        ).bind_identifier(x="renamed")
    )
    original.add.Writer(
        astichi.compile(
            "slot__astichi_arg__=5\nz=astichi_pass(x,outer_bind=True)"
        ).bind_identifier(slot="renamed")
    )
    original.Host.a.add.Writer()
    check("original", original.build(), 22, ".int 22")
    check("privateWrite", private, 22, ".int 22")
    check(
        "sharedWrite",
        host("return x", "astichi_import(x,outer_bind=True)\nx=5"),
        5,
        ".int 5",
    )
    check(
        "passRead",
        host("", "renamed=5\nreturn astichi_pass(x,outer_bind=True)"),
        22,
        ".int 22",
    )
    check("unreachable", host("return x", "if False: z=renamed"), 22, ".int 22")
    check(
        "commentOnly",
        host("return x", "if True: astichi_comment('hi')\nrenamed=5"),
        22,
        ".int 22",
    )
    check("nestedRead", host("return x", "renamed=5", nested=True), 22, ".int 22")
    check("row", host("return [x+1 for x in [1,2]]"), [2, 3], ".items [.int 2, .int 3]")
    check("attributeRead", host("return x._"), 9, None, attribute=True)
    check(
        "caught",
        host("try:\n return x\nexcept BaseException:\n return 7"),
        22,
        ".int 22",
    )
    sibling = astichi.compile(
        "def side():\n astichi_import(x)\n return x\ndef fn(): return x"
    )
    check("sibling", sibling.bind_identifier(x="renamed"), 22, ".int 22")
    swap = astichi.compile(
        "def fn():\n astichi_import(x)\n astichi_import(y)\n return x,y"
    )
    swap = swap.bind_identifier(x="y", y="x")
    check("swapOnce", swap, (22, 11), ".tuple [.int 22, .int 11]")
    check(
        "roundTrip",
        astichi.compile(swap.emit(provenance=False)),
        (22, 11),
        ".tuple [.int 22, .int 11]",
    )

    class Missing(Model):
        def resolve(self, decisions):
            decisions.pop(next(iter(decisions)))
            super().resolve(decisions)

    class Stale(Model):
        def resolve(self, decisions):
            key = next(iter(decisions))
            decisions[replace(key, initial="stale")] = decisions.pop(key)
            super().resolve(decisions)

    class Duplicate(Model):
        def insert(self, parent, hole, child):
            super().insert(parent, hole, child)
            super().insert(parent, hole, child)

    class Omitted(Model):
        def insert(self, parent, hole, child):
            pass

    failures = [
        (private, Missing(), "incomplete or stale"),
        (private, Stale(), "incomplete or stale"),
        (private, Duplicate(), "duplicate or stale"),
        (private, Omitted(), "incomplete or stale"),
        (host("def inner(): return x\nreturn inner()"), Model(), "nested definitions"),
        (
            astichi.compile(
                "def fn(x,renamed):\n astichi_import(x)\n return x"
            ).bind_identifier(x="renamed"),
            Model(),
            "zero-argument function",
        ),
    ]
    for piece, model, reason in failures:
        try:
            observe(piece, "fn", model)
        except (ValueError, Unsupported) as exc:
            if reason not in str(exc):
                raise
        else:
            raise AssertionError("unexpected success for " + reason)

    # Is the observation point early enough? An eager pass substitution
    # can be applied again before hygiene. Test correspondence and intent
    # separately, and keep this diagnostic useful after a producer fix.
    early = astichi.compile("def fn(): return astichi_pass(x),astichi_pass(y)")
    bound_model = Model()
    early = observe_binding(early, {"x": "y", "y": "x"}, bound_model)
    before = bound_model.parts[0].current
    definitions.append(before.definition("immediate"))
    definitions.append(
        """open AstichiLean in
example : (immediate basic initial).1 = .error (.returned (.tuple [.int 22, .int 11])) := rfl"""
    )
    model = Model()
    observe(early, "fn", model)
    tree = early.binding_snapshot().tree
    ns = {"x": 11, "y": 22}
    exec(compile(tree, "<swap>", "exec"), ns)
    actual = ns["fn"]()
    definitions.append(model.finish(tree, "fn").definition("passSwap"))
    if actual != (22, 11):
        if actual != (11, 22):
            raise AssertionError(f"unexpected pass result {actual}")
        # Positive evidence of a concrete difference, independently of
        # whether Lean can close the universal preservation goal.
        definitions.append("""open AstichiLean in
example : (passSwap basic initial).1 = .error (.returned (.tuple [.int 11, .int 22])) := rfl
open AstichiLean in
example : (immediate basic initial).1 ≠ (passSwap basic initial).1 := by
  intro same
  cases same""")
    # The bound marker-bearing program must also survive serialization.
    check(
        "serializedPass",
        astichi.compile(early.emit(provenance=False)),
        (22, 11),
        ".tuple [.int 22, .int 11]",
    )
    positive = "\n\n".join(definitions)
    check_lean(positive)
    preserved = """open AstichiLean in
example {S : Type} (m : Machine S) : immediate m = passSwap m := rfl"""
    check_lean(positive + "\n" + preserved, valid=actual == (22, 11))
    print(
        f"Pass swap: observed {actual}, expected (22, 11), "
        f"binding preservation {'met' if actual == (22,11) else 'REJECTED'}"
    )

    class Capture(Model):
        def resolve(self, decisions):
            for occurrence in decisions:
                if occurrence.initial == "renamed":
                    decisions[occurrence] = "renamed"
            super().resolve(decisions)

    bad = Capture()
    observe(private, "fn", bad)
    broken = bad.finish(private.binding_snapshot().tree, "fn").definition("changed")
    check_lean(prelude() + "\n" + broken, valid=False)
    print(
        f"{count} positive programs plus a separate pass swap, {positive.count('example ')} Lean checks, "
        f"{len(failures)} explicit refusals and a failed equality for a corrupted rename"
    )
    print("Generated module SHA-256", sha256(positive.encode()).hexdigest())


if __name__ == "__main__":
    main()
