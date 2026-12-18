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

    def __init__(self, function="fn"):
        super().__init__(function=function)
        self.events = []

    def bind_identifiers(self, batch):
        self.events.append((batch.operation, batch.requests, batch.substitutions))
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
  if k = "x" || k = "xA" then some (.int 11) else
  if k = "xB" then some (.int 22) else
  if k = "z" then some (.int 33) else
  if k = "renamed" || k = "y" then some (.int 22) else none""",
    ]
    trace = sha256()
    count = 0

    def check(
        label, make, expected=22, value=".int 22", *, attribute=False, function="fn"
    ):
        nonlocal count
        observer = PassPair() if label == "passes" else Trace(function)
        with astichi.observe(observer) as session:
            piece = make()
            candidate = session.finish(piece)
        tree = piece.to_executable_ast()
        if ast.dump(tree) != ast.dump(make().to_executable_ast()):
            raise AssertionError("observer changed the executable for " + label)
        env = {
            "xA": 11,
            "xB": 22,
            "x": 11,
            "y": 22,
            "z": 33,
            "renamed": SimpleNamespace(_=9) if attribute else 22,
        }
        exec(compile(tree, "<observer>", "exec"), env)
        if (actual := env[function]()) != expected:
            raise AssertionError(f"{label} returned {actual!r}, expected {expected!r}")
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

    def replay(label, make, expected=22, value=".int 22", *, function="fn"):
        built = check(label, make, expected, value, function=function)
        text = built.emit(provenance=False)
        check(
            label + "Reload",
            lambda: astichi.compile(text, source_kind="astichi-emitted"),
            expected,
            value,
            function=function,
        )

    replay(
        "localPass",
        lambda: astichi.compile(
            "def fn():\n x=5\n return x,astichi_pass(x)"
        ).bind_identifier(x="y"),
        (5, 22),
        ".tuple [.int 5, .int 22]",
    )

    def blocks(source, *children):
        b = astichi.build()
        b.add.Root(source)
        for i, child in enumerate(children):
            name = f"Contrib{i}"
            b.add(name, child)
            b.Root.a.add(name, order=i)
        return b.build()

    for shape, reader in (
        ("Pass", "return astichi_pass(x__astichi_arg__)"),
        ("Import", "astichi_import(x__astichi_arg__)\nreturn y"),
    ):

        def siblings():
            return blocks(
                astichi.compile("def fn(): astichi_hole(a)"),
                astichi.compile("if False: q=astichi_pass(y)").bind_identifier(y="z"),
                astichi.compile(reader).bind_identifier(x="y"),
            )

        replay("suffixSibling" + shape, siblings)

    def private_writers(count, shared=False):
        source = astichi.compile(
            "def fn():\n astichi_hole(a)\n return astichi_pass(x)"
        ).bind_identifier(x="renamed")
        writer = astichi.compile(
            "astichi_import(x,outer_bind=True)\nx=5" if shared else "renamed=5"
        )
        return blocks(source, *([writer] * count))

    replay("onePrivate", lambda: private_writers(1))
    replay("twoPrivate", lambda: private_writers(2))
    replay("sharePass", lambda: private_writers(1, True), 5, ".int 5")

    for label, decl in [
        ("otherFunction", "def side():\n astichi_import(x)\n return x\n"),
        ("moduleImport", "astichi_import(x)\n"),
    ]:
        replay(
            label,
            lambda: blocks(
                astichi.compile(
                    decl + "def fn():\n astichi_hole(a)\n return x"
                ).bind_identifier(x="renamed"),
                astichi.compile("renamed=5"),
            ),
        )

    for empty in (False, True):

        def copied():
            parent = astichi.compile(
                "def fn():\n astichi_import(x)\n astichi_hole(a)"
            ).bind_identifier(x="renamed")
            return blocks(
                parent.bind({}) if empty else parent.bind(),
                astichi.compile("return astichi_pass(x,outer_bind=True)"),
            )

        replay("emptyDict" if empty else "emptyBind", copied)

    for kind, body in [
        ("Import", "astichi_import(x,outer_bind=True)\nreturn x"),
        ("Pass", "return astichi_pass(x,outer_bind=True)"),
    ]:
        # A child maps x to z. An enclosing z -> y must reach a later
        # insertion too, while an enclosing x -> y must leave z alone.
        for outer, expected in (("z", 22), ("x", 33)):
            for later in (False, True):

                def chain():
                    b = astichi.build()
                    b.add.Root(
                        astichi.compile(
                            f"astichi_import({outer})\nastichi_hole(a)"
                        ).bind_identifier({outer: "y"})
                    )
                    b.add.Child(
                        astichi.compile(
                            "def fn():\n astichi_import(x)\n astichi_hole(b)"
                        ).bind_identifier(x="z")
                    )
                    b.Root.a.add.Child()
                    if later:
                        saved = b.build()
                        b = astichi.build()
                        b.add.Saved(saved)
                        parent = b.Saved.Root
                    else:
                        parent = b
                    b.add.Leaf(astichi.compile(body))
                    parent.Child.b.add.Leaf()
                    return b.build()

                replay(
                    "forwardChain" + kind + outer + str(later),
                    chain,
                    expected,
                    f".int {expected}",
                )

        for left, right in (("xA", "xB"), ("xB", "xA")):
            for reverse in (True, False):

                def owners(staged=False):
                    b = astichi.build()
                    roots = (("A", "fn", left), ("B", "second", right))
                    for name, function, target in reversed(roots) if reverse else roots:
                        root = astichi.compile(
                            f"def {function}():\n astichi_import(x)\n astichi_hole(a)"
                        )
                        b.add(name, root.bind_identifier(x=target))
                    if staged:
                        saved = b.build().bind()
                        b = astichi.build()
                        b.add.Saved(saved)
                        parent = b.Saved
                    else:
                        parent = b
                    b.add.Child(astichi.compile(body))
                    parent.A.a.add.Child()
                    parent.B.a.add.Child()
                    return b.build()

                for fn, target in (("fn", left), ("second", right)):
                    number = 11 if target == "xA" else 22
                    for staged in (False, True):
                        replay(
                            "owners" + kind + left + str(reverse) + fn + str(staged),
                            lambda: owners(staged),
                            number,
                            f".int {number}",
                            function=fn,
                        )

            def nested_supplier():
                b = astichi.build()
                b.add.Root(
                    astichi.compile(
                        "def fn():\n astichi_import(x)\n astichi_hole(a)"
                    ).bind_identifier(x=left)
                )
                b.add.Wrapper(
                    astichi.compile(
                        "astichi_import(x)\nastichi_hole(b)"
                    ).bind_identifier(x=right)
                )
                b.add.Leaf(astichi.compile(body))
                b.Root.a.add.Wrapper()
                b.Wrapper.b.add.Leaf()
                return b.build()

            number = 11 if right == "xA" else 22
            replay(
                "nestedSupplier" + kind + left,
                nested_supplier,
                number,
                f".int {number}",
            )

    def retained_swap():
        # A saved root and the shell wrapping it carry the same request.
        # The path crosses two shells, but only one swap was requested.
        base = astichi.build()
        base.add.Core(
            astichi.compile(
                "def fn():\n astichi_import(x)\n astichi_import(y)\n astichi_hole(a)"
            ).bind_identifier(x="y", y="x")
        )
        middle = astichi.build()
        middle.add.Root(astichi.compile("astichi_hole(b)"))
        middle.add.Saved(base.build())
        middle.Root.b.add.Saved()
        b = astichi.build()
        b.add.Top(middle.build())
        b.add.Leaf(astichi.compile("return astichi_pass(x,outer_bind=True)"))
        b.Top.Root.Saved.Core.a.add.Leaf()
        return b.build()

    replay("retainedSwap", retained_swap)

    def nested_placement(*, bound, reload_host=False):
        first = astichi.build()
        first.add.Host(astichi.compile("def fn():\n astichi_hole(a)"))
        child = astichi.compile(
            "astichi_import(x)\nastichi_hole(b)" if bound else "astichi_hole(b)"
        )
        first.add.Child(child.bind_identifier(x="y") if bound else child)
        first.Host.a.add.Child()
        second = astichi.build()
        saved = first.build()
        if reload_host:
            saved = astichi.compile(
                saved.emit(provenance=False), source_kind="astichi-emitted"
            )
        second.add.Saved(saved)
        leaf = "return astichi_pass(x,outer_bind=True)" if bound else "return 42"
        second.add.Leaf(astichi.compile(leaf))
        second.Saved.Host.Child.b.add.Leaf()
        return second.build()

    replay("nestedPlacement", lambda: nested_placement(bound=False), 42, ".int 42")
    replay("nestedPlacementBound", lambda: nested_placement(bound=True))
    check(
        "nestedHostReload",
        lambda: nested_placement(bound=False, reload_host=True),
        42,
        ".int 42",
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
