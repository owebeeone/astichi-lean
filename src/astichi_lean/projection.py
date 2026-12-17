"""Select checked subtrees for local obligations, preserving the entire source snapshot."""

from __future__ import annotations

from dataclasses import replace
from . import ir
from .fragment import Fragment, walk


def project(
    fragment: Fragment,
    node: ir.Block | ir.Loop,
    *,
    start: int | None = None,
    stop: int | None = None,
) -> Fragment:
    """Use a block (or loop) in the existing IR. Never reparse or replace an operation."""
    if not isinstance(node, (ir.Block, ir.Loop)):
        raise TypeError("expected a block or a loop")
    if not any(n is node for n, _ in walk(fragment.root)):
        raise ValueError("projection outside the fragment")
    if start is not None or stop is not None:
        if not isinstance(node, ir.Block):
            raise ValueError("only a statement block can be sliced")
        node = ir.Block(node.statements[start:stop])
    return Fragment(replace(fragment.root, body=node))
