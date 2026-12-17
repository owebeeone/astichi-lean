"""Structural traversal shared by assembly and resolution."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import fields, replace
from itertools import count

from . import ir


def children(node: ir.Node) -> Iterator[ir.Node]:
    for f in fields(node):
        v = getattr(node, f.name)
        if isinstance(v, ir.Node):
            yield v
        if isinstance(v, tuple):
            yield from (c for c in v if isinstance(c, ir.Node))


def walk(
    node: ir.Node, path: tuple[str, ...] = ()
) -> Iterator[tuple[ir.Node, tuple[str, ...]]]:
    yield node, path
    if isinstance(node, ir.Port):
        path = (*path, node.hole.name)
    elif isinstance(node, ir.Part) and node.via:
        path = (*path, node.via)
    for child in children(node):
        yield from walk(child, path)


def map_children(node: ir.Node, fn: Callable[[ir.Node], ir.Node]) -> ir.Node:
    updates = {}
    for f in fields(node):
        v = getattr(node, f.name)
        if isinstance(v, ir.Node):
            updates[f.name] = fn(v)
        elif isinstance(v, tuple):
            updates[f.name] = tuple(fn(c) if isinstance(c, ir.Node) else c for c in v)
    return replace(node, **updates) if updates else node


type Address = tuple[int, ...]


def descend(
    node: ir.Node, path: Address, visit: Callable[[ir.Node, Address], ir.Node]
) -> ir.Node:
    """Address occurrences, since one immutable child can occupy several sites."""
    positions = count()
    return map_children(node, lambda child: visit(child, (*path, next(positions))))
