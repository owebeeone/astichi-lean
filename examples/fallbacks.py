"""Generate Lean assertions about real fallback choices and the resulting reads."""

import ast
from dataclasses import replace
from hashlib import sha256
import sys

import astichi

from astichi_lean import CompositionObserver, Unsupported, prelude


def host(*, independent=False, imported=False, inner=False):
    source = "def record(cost):\n"
    if independent:
        source += "    extra = astichi_pass(cost)\n"
    source += "    with astichi_hole(load) as astichi_fallback:\n"
    if inner:
        source += "        with astichi_hole(inner) as astichi_fallback:\n            temp = astichi_pass(cost)\n"
    elif imported:
        source += "        astichi_import(cost)\n        temp = cost\n"
    else:
        source += "        temp = astichi_pass(cost)\n"
    return astichi.compile(source + "    astichi_hole(read)").bind_identifier(cost="price")


def build(*, staged=False, replaced=True, independent=False, imported=False, slot=False, inner=False):
    b = astichi.build()
    b.add.Host(host(independent=independent, imported=imported, inner=inner))
    reader = (astichi.compile("return astichi_pass(slot)").bind_identifier(slot="cost")
              if slot else astichi.compile("return astichi_pass(cost, outer_bind=True)"))
    b.add.Read(reader)
    b.Host.read.add.Read()
    if staged:
        first = b.build()
        b = astichi.build()
        b.add.Saved(first)
    if replaced:
        b.add.Replace(astichi.compile("temp = 0"))
        (b.Saved.Host if staged else b.Host).load.add.Replace()
    return b.build()


def nested():
    saved = build(replaced=False)
    pair = astichi.build()
    pair.add.Left(saved)
    pair.add.Right(saved)
    pair.add.Change(astichi.compile("pass"))
    pair.Left.Host.load.add.Change()
    wrap = astichi.build()
    wrap.add.Container(pair.build())
    return wrap.build()


IMPORTS = {
    "conditional": "        if True:\n            astichi_import(cost)\n            temp = cost\n",
    "function": "        def inner():\n            astichi_import(cost)\n            return cost\n",
    "class": "        class Inner:\n            astichi_import(cost)\n            held = cost\n",
}


def importing(placement, *, replaced, reader):
    """Declare the import somewhere inside the default, not as its direct statement."""
    tail = "    astichi_hole(read)" if reader else "    return cost"
    b = astichi.build()
    b.add.Host(astichi.compile(
        "def record(cost):\n    with astichi_hole(load) as astichi_fallback:\n"
        + IMPORTS[placement] + tail
    ).bind_identifier(cost="price"))
    if reader:
        b.add.Read(astichi.compile("return astichi_pass(cost, outer_bind=True)"))
        b.Host.read.add.Read()
    if replaced:
        b.add.Replace(astichi.compile("pass"))
        b.Host.load.add.Replace()
    return b.build()


def expanded():
    """One edge fills the same target in both arms of a conditional."""
    b = astichi.build()
    b.add.Host(astichi.compile(
        "def record(cost):\n    if cost:\n        astichi_hole(a)\n    else:\n        astichi_hole(a)"
    ))
    b.add.Layer(astichi.compile(
        "with astichi_hole(load) as astichi_fallback:\n"
        "    temp = astichi_pass(cost)\n"
        "astichi_hole(inner)"
    ).bind_identifier(cost="price"))
    b.Host.a.add.Layer()
    b.add.Read(astichi.compile("return astichi_pass(cost, outer_bind=True)"))
    b.Layer.inner.add.Read()
    return b.build()


def wrapped():
    """Save a sole root twice, then replace its default through both wrappers."""
    b = astichi.build()
    b.add.Host(host())
    b.add.Read(astichi.compile("return astichi_pass(cost, outer_bind=True)"))
    b.Host.read.add.Read()
    for name in ("Mid", "Final"):
        saved = b.build()
        b = astichi.build()
        getattr(b.add, name)(saved)
    b.add.Replace(astichi.compile("temp = 0"))
    b.Final.load.add.Replace()
    return b.build()


def recompiled():
    """Emit an assembly whose default is replaced, then build it again from text."""
    b = astichi.build()
    b.add.Host(astichi.compile(
        "def record(cost):\n    with astichi_hole(load) as astichi_fallback:\n        return 0"
    ))
    b.add.Replace(astichi.compile("return price"))
    b.Host.load.add.Replace()
    again = astichi.build()
    again.add.Other(astichi.compile(b.build().emit(), source_kind="astichi-emitted"))
    return again.build()


def layered(*, cut, reuse=True):
    """Nest one bound layer inside itself and replace only the inner default."""
    def layer():
        return astichi.compile(
            "with astichi_hole(load) as astichi_fallback:\n"
            "    temp = astichi_pass(cost)\n"
            "astichi_hole(inner)"
        ).bind_identifier(cost="price")

    outer = layer()
    b = astichi.build()
    b.add.Top(astichi.compile("def record(cost):\n astichi_hole(top)"))
    b.add.A(outer)
    b.add.B(outer if reuse else layer())
    b.Top.top.add.A()
    b.A.inner.add.B()

    def read(owner):
        b.add.Read(astichi.compile("return astichi_pass(cost, outer_bind=True)"))
        owner.inner.add.Read()

    if cut != "before":
        read(b.B)
    inner = b.B
    if cut != "none":
        saved = b.build()
        b = astichi.build()
        b.add.Saved(saved)
        inner = b.Saved.Top.A.B
        if cut == "before":
            read(inner)
    b.add.Change(astichi.compile("pass"))
    inner.load.add.Change()
    return b.build()


def main():
    definitions = [
        prelude(),
        """open AstichiLean in
def inputs : Locals := fun k =>
  if k = "cost" then some (.int 7) else
  if k = "price" then some (.int 41) else none""",
    ]
    digest = sha256()
    for name, expected, options in [
        ("selected", 41, dict(replaced=False)),
        ("discarded", 7, {}),
        ("nestedSelected", 41, dict(inner=True, replaced=False)),
        ("nestedDiscarded", 7, dict(inner=True, staged=True)),
        ("late", 7, dict(staged=True)),
        ("earlierBinding", 7, dict(staged=True, slot=True)),
        ("anotherSource", 41, dict(staged=True, independent=True)),
        ("liveImport", 41, dict(imported=True, replaced=False)),
        ("inactiveImport", 7, dict(imported=True)),
    ]:
        with astichi.observe(CompositionObserver(function="record")) as session:
            piece = build(**options)
            model = session.finish(piece)
        if options.get("inner"):
            outer, inner = model.evidence.selection.gates
            assert inner.parents == (0,) and not inner.replacements
            assert inner.selected == outer.selected == (expected == 41)
        actual = piece.to_executable_ast()
        assert ast.dump(actual) == ast.dump(build(**options).to_executable_ast())
        ns = {"price": 41}
        exec(compile(actual, "<binding>", "exec"), ns)
        assert ns["record"](7) == expected
        digest.update(repr(model.evidence).encode())
        definitions += [
            model.definition(name),
            f"open AstichiLean in\nexample : ({name} basic inputs).1 = "
            f".error (.returned (.int {expected})) := rfl",
        ]

    # Reuse the reader operation itself. The two physical routes disagree.
    with astichi.observe(CompositionObserver()) as session:
        pair = session.finish(nested())
    reads = [u for u in pair.evidence.uses if u.decisions]
    assert [u.before for u in reads] == ["cost", "price"]
    assert reads[0].decisions[0].origin == reads[1].decisions[0].origin
    assert reads[0].decisions[0].owner != reads[1].decisions[0].owner
    definitions.append(pair.definition("nested"))
    digest.update(repr(pair.evidence).encode())

    # An import anywhere inside a default belongs to that default. It supplies
    # an inserted reader only while selected and never renames the host's own read.
    for name, expected, placement, options in [
        ("conditionalImport", 41, "conditional", dict(replaced=False, reader=True)),
        ("conditionalInactive", 7, "conditional", dict(replaced=True, reader=True)),
        ("functionInactive", 7, "function", dict(replaced=True, reader=False)),
        ("classInactive", 7, "class", dict(replaced=True, reader=False)),
    ]:
        with astichi.observe(CompositionObserver(function="record")) as session:
            piece = importing(placement, **options)
            model = session.finish(piece)
        actual = piece.to_executable_ast()
        assert ast.dump(actual) == ast.dump(importing(placement, **options).to_executable_ast())
        ns = {"price": 41}
        exec(compile(actual, "<binding>", "exec"), ns)
        assert ns["record"](cost=7) == expected
        applied = [d.applied for u in model.evidence.uses for d in u.decisions]
        assert applied == ([expected == 41] if options["reader"] else [])
        digest.update(repr(model.evidence).encode())
        definitions += [
            model.definition(name),
            f"open AstichiLean in\nexample : ({name} basic inputs).1 = "
            f".error (.returned (.int {expected})) := rfl",
        ]

    # One bound layer used at two nested positions has two owners. The inner
    # default is gone, so the reader must reach the outer use of that request.
    for name, cut in [("reusedDirect", "none"), ("reusedBefore", "before"), ("reusedAfter", "after")]:
        with astichi.observe(CompositionObserver(function="record")) as session:
            piece = layered(cut=cut)
            model = session.finish(piece)
        actual = piece.to_executable_ast()
        assert ast.dump(actual) == ast.dump(layered(cut=cut).to_executable_ast())
        assert ast.dump(actual) == ast.dump(layered(cut=cut, reuse=False).to_executable_ast())
        ns = {"price": 41}
        exec(compile(actual, "<binding>", "exec"), ns)
        assert ns["record"](7) == 41
        (read,) = [u for u in model.evidence.uses if u.decisions]
        declined, applied = read.decisions
        assert (declined.applied, applied.applied) == (False, True)
        assert declined.supplier == applied.supplier and declined.key == applied.key == "cost"
        assert len(applied.owner) < len(declined.owner)
        assert declined.owner[:len(applied.owner)] == applied.owner
        assert read.insertion[:len(declined.owner)] == declined.owner
        digest.update(repr(model.evidence).encode())
        definitions += [
            model.definition(name),
            f"open AstichiLean in\nexample : ({name} basic inputs).1 = "
            ".error (.returned (.int 41)) := rfl",
        ]

    # Placement: each realized expansion, each collapsed root and each insert
    # shell that arrives in recompiled source is a physical use of its own.
    for name, expected, assemble in [
        ("expandedTwice", 41, expanded), ("doubleWrapped", 7, wrapped),
        ("recompiledReplacement", 41, recompiled),
    ]:
        with astichi.observe(CompositionObserver(function="record")) as session:
            piece = assemble()
            model = session.finish(piece)
        actual = piece.to_executable_ast()
        assert ast.dump(actual) == ast.dump(assemble().to_executable_ast())
        ns = {"price": 41}
        exec(compile(actual, "<binding>", "exec"), ns)
        assert ns["record"](7) == expected
        gates = model.evidence.selection.gates
        if assemble is expanded:
            first, second = gates
            assert first.selected and second.selected and first.insertion != second.insertion
            owners = [d.owner for u in model.evidence.uses for d in u.decisions]
            assert owners == [first.insertion, second.insertion]
        else:
            (gate,) = gates
            (replacement,) = gate.replacements
            assert not gate.selected and replacement[:-1] == gate.insertion
        digest.update(repr(model.evidence).encode())
        definitions += [
            model.definition(name),
            f"open AstichiLean in\nexample : ({name} basic inputs).1 = "
            f".error (.returned (.int {expected})) := rfl",
        ]

    class Stale(CompositionObserver):
        def compose(self, layout):
            bad = tuple(
                replace(i, forwarding=tuple(replace(f, applied=True) for f in i.forwarding))
                for i in layout.inputs
            )
            super().compose(replace(layout, inputs=bad))

    try:
        with astichi.observe(Stale(function="record")) as session:
            session.finish(build())
    except Unsupported as error:
        assert "disagrees with fallback" in str(error)
    else:
        raise AssertionError("accepted a discarded source")
    print("\n\n".join(definitions))
    print(f"20 programs, 1 refusal, trace {digest.hexdigest()}", file=sys.stderr)


if __name__ == "__main__":
    main()
