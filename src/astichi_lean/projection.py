"""Select checked subtrees for local obligations, preserving the entire source snapshot."""

from __future__ import annotations

from dataclasses import replace
from . import ir
from .fragment import Fragment, children, declarations_of


def _enclosing(
    current: ir.Node, target: ir.Node, scope: tuple[ir.Node, ...] = ()
) -> tuple[ir.Node, ...] | None:
    """Find the declarations in scope at the selected operation by identity."""
    if current is target:
        return scope
    # A separately inserted statement shell has already linked outer
    # reads. Its ordinary names use its own declarations.
    if isinstance(current, ir.Part) and isinstance(current.body, (ir.Block, ir.Clause)):
        scope = ()
    scope += tuple(
        item
        for item in declarations_of(current)
        if isinstance(item, (ir.ImportName, ir.ExportName))
    )
    for child in children(current):
        nested = _enclosing(child, target, scope)
        if nested is not None:
            return nested
    return None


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
    inherited = _enclosing(fragment.root, node)
    if inherited is None:
        raise ValueError("projection outside the fragment")
    if start is not None or stop is not None:
        if not isinstance(node, ir.Block):
            raise ValueError("only a statement block can be sliced")
        selected = node.statements[start:stop]
        inherited += tuple(
            item
            for item in node.statements
            if isinstance(item, (ir.ImportName, ir.ExportName)) and item not in selected
        )
        node = ir.Block(selected)
    if inherited:
        statements = node.statements if isinstance(node, ir.Block) else (node,)
        node = ir.Block((*inherited, *statements))
    return Fragment(replace(fragment.root, body=node))
