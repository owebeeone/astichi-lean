"""Emit a standalone Lean module from observed Astichi operations."""

from __future__ import annotations

import ast
import os
from dataclasses import replace
from hashlib import sha256
import sys
from textwrap import indent
from types import SimpleNamespace

import astichi
from astichi_lean import (
    CompositionObserver,
    Unsupported,
    compile_fragment,
    prelude,
    project,
)


class Trace(CompositionObserver):
    """Compare the actual stream as well as the resulting Lean code."""

    def __init__(self):
        super().__init__(function="fn")
        self.events = []

    def bind_identifiers(self, batch):
        self.events.append((batch.operation, batch.substitutions))
        super().bind_identifiers(batch)

    def compose(self, composition):
        self.events.append((composition.inputs, composition.statements))
        super().compose(composition)

    def rename(self, decisions):
        self.events.append(decisions)
        if decisions and self.open_fragment.closed:
            raise AssertionError("expected open name arguments before hygiene")
        super().rename(decisions)


class PassPair(Trace):
    """For this independent control the two bare pass inputs are the whole program."""

    def bind_identifiers(self, batch):
        super().bind_identifiers(batch)
        terms = compile_fragment(batch.template, function="fn")
        self.immediate = terms.bind_identifier(
            **{s.source_name: s.emitted_name for s in batch.substitutions}
        )


def host(statement, child="", *, nested=False, edge=False):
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
    elif edge:
        b.Host.a.add.Child(arg_names={"slot": "renamed"})
    else:
        b.Host.a.add.Child()
    return b.build()


def main():
    definitions = [
        prelude(),
        """open AstichiLean in
def initial : Locals := fun k =>
  if k = "x" then some (.int 11) else
  if k = "renamed" || k = "y" then some (.int 22) else none""",
    ]
    trace = sha256()
    count = 0

    def check(label, make, expected=22, value=".int 22", *, attribute=False):
        nonlocal count
        observer = PassPair() if label == "passes" else Trace()
        with astichi.observe(observer) as session:
            piece = make()
            candidate = session.finish(piece)
        tree = piece.to_executable_ast()
        if ast.dump(tree) != ast.dump(make().to_executable_ast()):
            raise AssertionError("observer changed the executable for " + label)
        env = {"x": 11, "y": 22, "renamed": SimpleNamespace(_=9) if attribute else 22}
        exec(compile(tree, "<observer>", "exec"), env)
        if env["fn"]() != expected:
            raise AssertionError(f"{label} returned {env['fn']()!r}")
        definitions.append(candidate.definition(label))
        if isinstance(observer, PassPair):
            definitions.append(observer.immediate.definition("immediate"))
            definitions.append("""open AstichiLean in
example {S : Type} (m : Machine S) : immediate m = passes m := rfl""")
        if label == "classSwap":
            model = candidate.fragment
            body = project(model, model.root.body.statements[0].body)
            definitions.append(body.definition("classBody"))
            definitions.append(
                """open AstichiLean in
example : (classBody basic initial).2 "values" = some (.tuple [.int 22, .int 11]) := rfl"""
            )
        if label == "reused" and len(candidate.children) != 2:
            raise AssertionError("collapsed separate uses of a single contribution")
        if value:
            definitions.append(
                f"open AstichiLean in\nexample : ({label} basic initial).1 = "
                f".error (.returned ({value})) := rfl"
            )
        trace.update(repr(observer.events).encode())
        count += 1
        return piece

    def private():
        return host("return x", "renamed=5")

    check("privateWrite", private)
    check("edgeWrite", lambda: host("return x", "slot__astichi_arg__=5", edge=True))
    check(
        "sharedWrite",
        lambda: host("return x", "astichi_import(x,outer_bind=True)\nx=5"),
        5,
        ".int 5",
    )
    check(
        "passRead",
        lambda: host("", "renamed=5\nreturn astichi_pass(x,outer_bind=True)"),
    )
    check("unreachable", lambda: host("return x", "if False: z=renamed"))
    check(
        "commentOnly",
        lambda: host("return x", "if True: astichi_comment('hi')\nrenamed=5"),
    )
    check("nestedRead", lambda: host("return x", "renamed=5", nested=True))
    check(
        "row",
        lambda: host("return [x+1 for x in [1,2]]"),
        [2, 3],
        ".items [.int 2, .int 3]",
    )
    check("attributeRead", lambda: host("return x._"), 9, None, attribute=True)
    check("caught", lambda: host("try:\n return x\nexcept BaseException:\n return 7"))
    check(
        "sibling",
        lambda: astichi.compile(
            "def side():\n astichi_import(x)\n return x\ndef fn(): return x",
            arg_names={"x": "renamed"},
        ),
    )

    check(
        "innerRead", lambda: host("def inner(): return x\nreturn inner()"), value=None
    )

    def redirect():
        builder = astichi.build()
        builder.add.Root(
            astichi.compile(
                "def fn():\n astichi_import(x)\n astichi_hole(a)"
            ).bind_identifier(x="renamed")
        )
        builder.add.Child(
            astichi.compile("return astichi_pass(slot)").bind_identifier(slot="x")
        )
        builder.Root.a.add.Child()
        return builder.build()

    check("forward", redirect)

    def reused():
        builder = astichi.build()
        builder.add.Root(
            astichi.compile(
                "def fn():\n astichi_import(x)\n astichi_hole(a)\n return x"
            ).bind_identifier(x="renamed")
        )
        builder.add.Child(
            astichi.compile("slot__astichi_arg__=5").bind_identifier(slot="renamed")
        )
        builder.Root.a.add.Child(order=2)
        builder.Root.a.add.Child(order=1)
        return builder.build()

    check("reused", reused)
    check(
        "classSwap",
        lambda: astichi.compile(
            "def fn():\n class C:\n  astichi_import(x)\n  astichi_import(y)\n  values=(x,y)\n return C.values"
        ).bind_identifier(x="y", y="x"),
        (22, 11),
        None,
    )
    pair = (22, 11), ".tuple [.int 22, .int 11]"
    for label, source in [
        ("imports", "astichi_import(x)\nastichi_import(y)\nreturn x,y"),
        ("passes", "return astichi_pass(x),astichi_pass(y)"),
        ("mixed", "astichi_import(x)\nreturn x,astichi_pass(y)"),
        ("reverseMixed", "astichi_import(y)\nreturn astichi_pass(x),y"),
        (
            "suffixPass",
            "return astichi_pass(x__astichi_arg__),astichi_pass(y__astichi_arg__)",
        ),
        ("suffix", "astichi_import(x)\nreturn x,y__astichi_arg__"),
    ]:

        def swap():
            bound = astichi.compile(
                "def fn():\n" + indent(source, " ")
            ).bind_identifier(x="y", y="x")
            return bound.bind_identifier(x="y", y="x")

        piece = check(label, swap, *pair)
        serialized = piece.emit(provenance=False)
        check(label + "Again", lambda: astichi.compile(serialized), *pair)
        definitions.append(
            f"open AstichiLean in\nexample {{S : Type}} (m : Machine S) : {label} m = {label}Again m := rfl"
        )

    class Stale(Trace):
        def bind_identifiers(self, batch):
            bad = tuple(replace(s, emitted_name="wrong") for s in batch.substitutions)
            super().bind_identifiers(replace(batch, substitutions=bad))

    class Missing(Trace):
        def rename(self, decisions):
            super().rename(decisions[:-1])

    class Omit(Trace):
        def compose(self, composition):
            super().compose(
                replace(composition, statements=composition.statements[:-1])
            )

    class Unlinked(Trace):
        def compose(self, composition):
            bad = tuple(replace(i, origin=None) for i in composition.inputs)
            super().compose(replace(composition, inputs=bad))

    class Duplicate(Trace):
        def bind_identifiers(self, batch):
            super().bind_identifiers(batch)
            super().bind_identifiers(batch)

    class Capture(Trace):
        def rename(self, decisions):
            super().rename(
                tuple(replace(d, emitted_name=d.source_name) for d in decisions)
            )

    failures = [
        (Stale, private, "binding changed"),
        (Missing, private, "rename evidence"),
        (Omit, private, "missing statement evidence"),
        (Unlinked, private, "rename evidence"),
        (Duplicate, private, "binding batch"),
        (Capture, private, "mismatched executable"),
        (Trace, lambda: host("with x as value: pass"), "With"),
    ]
    for observer_type, make, reason in failures:
        try:
            with astichi.observe(observer_type()) as session:
                session.finish(make())
        except (ValueError, Unsupported) as exc:
            if reason not in str(exc):
                raise
        else:
            raise AssertionError("unexpected success for " + reason)
    print("\n\n".join(definitions))
    print(
        f"{count} programs, {len(failures)} refusals, trace {trace.hexdigest()}",
        file=sys.stderr,
    )


if __name__ == "__main__":
    from astichi.lower_engine.native import select_lower_engine
    from astichi.perf_counters import collect_perf_counters

    with collect_perf_counters() as counters:
        main()
    if os.environ.get("ASTICHI_LOWER_ENGINE") == "native":
        if not select_lower_engine().selected_engine.startswith("native-"):
            raise AssertionError("requested native engine was not selected")
        if not counters.counts["native_specialize_identifier"]:
            raise AssertionError("native identifier specialization was never exercised")
