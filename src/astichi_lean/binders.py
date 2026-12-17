"""Track lexical binding identity in a live suite and its projections."""

from __future__ import annotations

from dataclasses import dataclass, replace

from . import ir
from .tree import children


def directives(node: ir.Node) -> tuple[ir.ImportName | ir.ExportName, ...]:
    if isinstance(node, ir.Clause):
        node = node.branch
    if isinstance(node, ir.Block):
        return tuple(
            n for n in node.statements if isinstance(n, (ir.ImportName, ir.ExportName))
        )
    return node.imports if isinstance(node, ir.Arguments) else ()


@dataclass(frozen=True, slots=True)
class _Part:
    owner: tuple[str, ...]
    imports: frozenset[str]

    @classmethod
    def at(cls, owner, body):
        return cls(
            owner,
            frozenset(
                d.source
                for d in directives(body)
                if isinstance(d, ir.ImportName) and d.shell
            ),
        )

    def occurrence(self, name: str | ir.Node, *, lexical: bool = True) -> ir.Binding:
        # String-valued aliases and definition names cannot be substituted
        # by a shell import. Explicit references always use a supplier.
        if lexical:
            if isinstance(name, ir.OuterName):
                return ir.Binding(self.owner, name.name, name.name)
            if isinstance(name, ir.Port) and isinstance(name.hole, ir.ImportedName):
                return ir.Binding(self.owner, name.hole.name, name.hole.name)
            if isinstance(name, str) and name in self.imports:
                return ir.Binding(self.owner, name, name)
        return ir.Binding(self.owner, name)


def with_body(
    facts: ir.ScopeFacts, body: ir.Node, omit: frozenset[int] = frozenset()
) -> ir.ScopeFacts:
    """Collect live occurrences. Excluded statements still constrain a slice."""
    reads = list(facts.reads)
    writes = list(facts.writes)
    selected_owner = facts.owner

    def collect(node, part, rows=frozenset()):
        nonlocal selected_owner
        if id(node) in omit:
            selected_owner = part.owner
            return
        match node:
            case ir.Port(inserted=parts, fallback=default):
                for index, child in enumerate(parts):
                    owner = (*part.owner, f"{node.hole.name}[{index}]")
                    collect(child.body, _Part.at(owner, child.body), rows)
                if not parts and default is not None:
                    collect(default, part, rows)
                return
            case ir.Part(body=child):
                # Inline expressions occupy their caller's lexical context.
                collect(child, part, rows)
                return
            case ir.Function(name) | ir.Class(name):
                writes.append(part.occurrence(name, lexical=False))
                return
            case ir.Lambda(parameters=params, body=expr):
                # Unlike a nested def, a lambda can share the enclosing
                # collision domain. Include defaults and free reads.
                collect(params, part, rows)
                collect(expr, part, rows)
                return
            case ir.ScopeFacts() | ir.Frame():
                return
            case ir.Assign(ir.Local(name), value):
                writes.append(part.occurrence(name))
                collect(value, part, rows)
                return
            case ir.Local(name):
                if name not in rows:
                    reads.append(part.occurrence(name))
                return
            case ir.Delete(name) | ir.Loop(name):
                writes.append(part.occurrence(name))
            case ir.UnpackLoop(names):
                writes.extend(part.occurrence(n) for n in names)
            case ir.Handler(name=str() as alias) | ir.Import(alias=alias):
                writes.append(part.occurrence(alias, lexical=False))
            case ir.ImportName() | ir.ExportName():
                return
            case ir.Collect() | ir.Comprehension():
                collect(node.source, part, rows)
                targets = (node.name,) if isinstance(node, ir.Collect) else node.names
                for expression in (*node.filters, node.value):
                    collect(expression, part, rows.union(targets))
                return
        for child in children(node):
            collect(child, part, rows)

    collect(body, _Part.at(facts.owner, body))
    return replace(
        facts,
        reads=tuple(dict.fromkeys(reads)),
        writes=tuple(dict.fromkeys(writes)),
        scan=False,
        owner=selected_owner,
    )


@dataclass(frozen=True, slots=True)
class Suite:
    """Transient provenance for the innermost Python definition at a site."""

    signature: ir.ScopeFacts
    body: ir.Node
    complete: ir.ScopeFacts

    def project(self, omit: frozenset[int], *, inserted: bool) -> ir.ScopeFacts:
        # Recompute only the selected operations when a projection is filled.
        outer = with_body(self.signature, self.body, omit)
        if inserted and not outer.owner:
            # A zero-length slice has no selected node to supply an owner.
            outer = replace(outer, owner=("<inserted>",))
        return replace(outer, scan=True)
