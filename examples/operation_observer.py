"""Experiment only. Transform open Lean fragments without importing the producer."""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from typing import Protocol

from astichi_lean import Assembly, BlockHole, Fragment, Unsupported, compile_fragment
from astichi_lean.fragment import _compile_tree


class Occurrence(Protocol):
    index: int
    initial: str
    scope: int | None
    domain: int | None


@dataclass(frozen=True)
class Applied:
    path: tuple[str | int, ...]
    source_name: str
    emitted_name: str


@dataclass
class Part:
    template: Fragment
    current: Fragment
    children: dict[str, int] = field(default_factory=dict)


class Model:
    """A single attempt. Only finish can produce a candidate for checking."""

    def __init__(self) -> None:
        self.parts: dict[int, Part] = {}
        self.slots: dict[Occurrence, str] = {}
        self.attached: set[int] = set()
        self.applied: dict[str, Applied] | None = None
        self.sealed = False

    def _start(self, valid: bool, reason: str) -> None:
        if self.sealed or not valid:
            self.sealed = True
            raise Unsupported(reason)
        # An exception during an update invalidates the attempt.
        self.sealed = True

    def define(
        self, part: int, tree: ast.Module, names: dict[ast.Name, Occurrence]
    ) -> None:
        self._start(
            self.applied is None and part == len(self.parts), "unexpected definition"
        )
        slots = {}
        for node, occurrence in names.items():
            key = f"slot{occurrence.index}"
            if key in self.slots.values() or node.id != occurrence.initial:
                raise Unsupported("duplicate or stale occurrence")
            self.slots[occurrence] = slots[node] = key
        term = _compile_tree(tree, f"part{part}", None, slots)
        if term.issues:
            raise Unsupported(str(term.issues))
        self.parts[part] = Part(term, term)
        self.sealed = False

    def insert(self, parent: int, hole: str, child: int) -> None:
        self._start(
            self.applied is None
            and parent in self.parts
            and child in self.parts
            and parent < child
            and child not in self.attached
            and parent not in self.attached,
            "duplicate or stale insertion",
        )
        target, source = self.parts[parent], self.parts[child]
        if hole in target.children or any(
            isinstance(h, BlockHole) for h in source.current.holes
        ):
            raise Unsupported("duplicate or incomplete insertion")
        target.current = target.current.fill(hole, source.current)
        target.children[hole] = child
        self.attached.add(child)
        self.sealed = False

    def resolve(self, decisions: dict[Occurrence, str]) -> None:
        self._start(
            self.applied is None
            and 0 in self.parts
            and self.attached == set(self.parts) - {0}
            and decisions.keys() == self.slots.keys(),
            "incomplete or stale resolution",
        )
        # Use distinct inputs even when two variables initially share a spelling.
        self.applied = {
            self.slots[o]: Applied((o.index,), o.initial, name)
            for o, name in decisions.items()
        }
        for part in self.parts.values():
            values = {
                h.name: self.applied[h.name].emitted_name
                for h in part.current.holes
                if h.name in self.applied
            }
            part.current = part.current.bind_identifier(**values)
            if not part.current.closed:
                raise Unsupported("incomplete or unsupported operation")
        self.sealed = False

    def finish(self, reference: ast.Module, function: str) -> Assembly:
        self._start(self.applied is not None, "missing resolution")
        # Only the independent check reads the executable.
        ref = compile_fragment(reference, function=function)
        if not ref.closed:
            raise Unsupported("executable reference unavailable")

        def assembled(index: int) -> Assembly:
            part = self.parts[index]
            return Assembly(
                part.template,
                tuple(
                    (h.name, self.applied[h.name])
                    for h in part.template.holes
                    if h.name in self.applied
                ),
                tuple((key, assembled(i)) for key, i in part.children.items()),
                part.current,
                ref if index == 0 else part.current,
            )

        return assembled(0)
