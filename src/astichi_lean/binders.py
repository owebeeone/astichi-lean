"""Binding sites in a live suite, including contributions and selected defaults."""

from __future__ import annotations

from dataclasses import dataclass, replace

from . import ir
from .tree import children


def with_body(
    facts: ir.ScopeFacts, body: ir.Node, omit: frozenset[int] = frozenset()
) -> ir.ScopeFacts:
    """Collect the current suite's locals without entering another definition."""
    own = list(facts.names)
    contributed = list(facts.contributed)

    def collect(node, inserted):
        if id(node) in omit:
            return
        dest = contributed if inserted else own
        match node:
            case ir.Part(body=part):
                collect(part, True)
                return
            case ir.Port(inserted=parts, fallback=default):
                if parts:
                    for part in parts:
                        collect(part, True)
                elif default is not None:
                    collect(default, inserted)
                return
            case ir.Function(name) | ir.Class(name):
                dest.append(name)
                return
            case ir.Lambda() | ir.ScopeFacts() | ir.Parameters() | ir.Arguments():
                return
            case ir.Assign(ir.Local(name)) | ir.Delete(name) | ir.Loop(name):
                dest.append(name)
            case ir.UnpackLoop(names):
                dest.extend(names)
            case ir.Handler(name=str() as alias) | ir.Import(alias=alias):
                dest.append(alias)
            case ir.ImportName(source=source, shell=False):
                dest.append(source)
        for child in children(node):
            collect(child, inserted)

    collect(body, facts.inserted)
    return replace(
        facts,
        names=tuple(dict.fromkeys(own)),
        contributed=tuple(dict.fromkeys(contributed)),
        scan=False,
    )


@dataclass(frozen=True, slots=True)
class Suite:
    """Transient provenance for the innermost Python definition at a site."""

    signature: ir.ScopeFacts
    body: ir.Node
    complete: ir.ScopeFacts

    def project(self, omit: frozenset[int], *, inserted: bool) -> ir.ScopeFacts:
        # Retain constraints from outside the selection. Its own binders
        # will be collected again after any further splices.
        outer = with_body(self.signature, self.body, omit)
        return replace(outer, scan=True, inserted=inserted or self.signature.inserted)
