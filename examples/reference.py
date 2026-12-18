"""Check Lean's model of observed builds against the reference evaluator.

The expected values come from Astichi's `tests/reference` evaluator,
which derives them from the author's wiring alone. Run with both source
trees and the Astichi repository root on the import path:

    PYTHONPATH=src:../astichi/src:../astichi python examples/reference.py > Reference.lean

The second half corrupts one evidence link at a time and reports which
corruptions this package's consumer refuses by itself.
"""

import ast
from dataclasses import replace
from hashlib import sha256
import re
import sys

import astichi

from astichi_lean import CompositionObserver, Unsupported, prelude
from tests.reference import cases
from tests.reference.evaluate import Returned, evaluate
from tests.reference.model import Function, Register, walk
from tests.reference.render import Rendering


def observed(assembly, observer):
    with astichi.observe(observer) as session:
        rendering = Rendering(assembly)
        for action in assembly.actions:
            if isinstance(action, Register):
                rendering.piece(action.piece)
        piece = rendering.builder().build()
        return piece, session.finish(piece)


def checkable(case):
    """Cases the basic machine can run: one plain function returning a number."""
    if case.open or case.unobserved or not isinstance(case.expected, Returned):
        return False
    pieces = [a.piece for a in case.assembly.actions if isinstance(a, Register)]
    nested = any(place.functions for p in pieces for i, place in walk(p.items) if isinstance(i, Function))
    return isinstance(case.expected.value, int) and not nested


def environment(case):
    """Outside values, then the arguments under their parameter names."""
    values = dict(case.assembly.outside)
    for action in case.assembly.actions:
        if isinstance(action, Register):
            for item, _ in walk(action.piece.items):
                if isinstance(item, Function) and item.params:
                    values.update(zip(item.params, case.assembly.arguments))
    return values


def literal(value):
    return f".bool {str(value).lower()}" if isinstance(value, bool) else f".int {value}"


def corruptions():
    def reader(layout, change):
        (index,) = [i for i, entry in enumerate(layout.inputs) if entry.forwarding]
        entry = replace(layout.inputs[index], forwarding=change(layout.inputs[index].forwarding))
        return replace(layout, inputs=(*layout.inputs[:index], entry, *layout.inputs[index + 1:]))

    declined, applied = "nested reuse, B replaced", "swap twice, one build"
    return {
        "a declined step is deleted": (declined, lambda s: s[1:]),
        "the applied step is deleted": (declined, lambda s: s[:1]),
        "a step is duplicated": (declined, lambda s: (*s, s[-1])),
        "the steps are reordered": (applied, lambda s: s[::-1]),
        "a declined step is reported as applied": (declined, lambda s: (replace(s[0], applied=True), *s[1:])),
        "a step names the wrong owner": (applied, lambda s: (replace(s[0], owner=s[1].owner), s[1])),
    }, reader


def main():
    definitions = [prelude()]
    digest = sha256()
    checked = skipped = 0
    for case in cases.ALL:
        if not checkable(case):
            skipped += 1
            continue
        # The expectation is computed here, from the facts, before Astichi runs.
        expected = evaluate(case.assembly).outcome
        assert expected == case.expected, case.name
        piece, model = observed(case.assembly, CompositionObserver(function="fn"))
        ordinary = Rendering(case.assembly).builder().build().to_executable_ast()
        assert ast.dump(piece.to_executable_ast()) == ast.dump(ordinary), case.name
        label = "ref" + "".join(w.capitalize() for w in re.findall(r"[A-Za-z0-9]+", case.name))
        rows = " else\n  ".join(
            f'if k = "{name}" then some ({literal(value)})'
            for name, value in environment(case).items()
        )
        definitions += [
            f"open AstichiLean in\ndef {label}Inputs : Locals := fun k =>\n  {rows} else none",
            model.definition(label),
            f"open AstichiLean in\nexample : ({label} basic {label}Inputs).1 = "
            f".error (.returned ({literal(expected.value)})) := rfl",
        ]
        digest.update(repr(model.evidence).encode())
        checked += 1

    # Which corruptions does the consumer refuse without the evaluator?
    table, reader = corruptions()
    refused = []
    for name, (case_name, change) in table.items():
        class Corrupt(CompositionObserver):
            def compose(self, layout):
                super().compose(reader(layout, change))

            def rename(self, decisions):
                super().rename(tuple(
                    replace(d, forwarding=change(d.forwarding)) if d.forwarding else d
                    for d in decisions
                ))

        try:
            observed(cases.named(case_name).assembly, Corrupt(function="fn"))
        except Unsupported:
            refused.append(name)
    accepted = [name for name in table if name not in refused]
    # The consumer validates each step it is given. It has no independent
    # route to compare with. A step that should have been there can be left
    # out, and a step can cite another owner that also holds a live offer.
    # The evaluator's comparison in Astichi's tests/reference catches all six.
    assert refused == [
        "the applied step is deleted", "a step is duplicated", "the steps are reordered",
        "a declined step is reported as applied",
    ], refused
    assert accepted == ["a declined step is deleted", "a step names the wrong owner"], accepted

    print("\n\n".join(definitions))
    print(
        f"{checked} programs checked against the evaluator, {skipped} outside the basic machine, "
        f"{len(refused)} of {len(table)} corruptions refused by the consumer, "
        f"trace {digest.hexdigest()}",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
