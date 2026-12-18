"""Select checked subtrees for local obligations, preserving the entire source snapshot."""

from __future__ import annotations

from dataclasses import replace
from . import ir
from .fragment import Fragment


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
    site = fragment.resolution.sites.get(id(node))
    if site is None:
        raise ValueError("projection outside the fragment")
    if start is not None or stop is not None:
        if not isinstance(node, ir.Block):
            raise ValueError("only a statement block can be sliced")
        selected = node.statements[start:stop]
        site = site.projection(selected)
        node = replace(node, statements=selected)
    else:
        site = site.projection((node,))
    if isinstance(node, ir.Block) and node.scope:
        # Projection already carries the checked suite, including names
        # bound by excluded statements. Do not restart it from the slice.
        node = replace(node, scope=None)
    if site.here:
        if isinstance(node, ir.Loop):
            node = ir.Block((node,))
        # Keep the original directive order even when a slice omits some.
        body = tuple(
            n
            for n in node.statements
            if not isinstance(n, (ir.ImportName, ir.ExportName))
        )
        node = replace(node, statements=(*site.here, *body))
    return Fragment(
        replace(
            fragment.root, body=node, enclosing=site.parents, inherited=site.checks
        ),
        _planned=fragment._planned,
    )
