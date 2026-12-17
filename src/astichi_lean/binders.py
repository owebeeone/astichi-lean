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
        # Only ordinary lexical occurrences can alias a shell import.
        supplier = name if lexical and name in self.imports else None
        return ir.Binding(self.owner, name, supplier)


def _explicit_read(name: str | ir.Node) -> bool:
    """A pass requests an exact supplier. It creates no lexical name."""
    return (
        isinstance(name, ir.OuterName)
        or isinstance(name, ir.Port)
        and isinstance(name.hole, ir.ImportedName)
        or isinstance(name, ir.Part)
        and name.via_import
    )


def with_body(
    facts: ir.ScopeFacts, body: ir.Node, omit: frozenset[int] = frozenset()
) -> ir.ScopeFacts:
    """Collect live occurrences. Excluded statements still constrain a slice."""
    reads = list(facts.reads)
    writes = list(facts.writes)
    selected_owner = facts.owner

    def collect(node, part):
        nonlocal selected_owner
        if id(node) in omit:
            selected_owner = part.owner
            return
        match node:
            case ir.Port(inserted=parts, fallback=default):
                for index, child in enumerate(parts):
                    owner = (*part.owner, f"{node.hole.name}[{index}]")
                    collect(child.body, _Part.at(owner, child.body))
                if not parts and default is not None:
                    collect(default, part)
                return
            case ir.Part(body=child):
                # Sharing the caller's substitution map does not make two
                # separately authored expressions the same lexical owner.
                if node.via:
                    part = _Part.at((*part.owner, node.via), child)
                collect(child, part)
                return
            case ir.Class(name):
                # Astichi allocates names across the class header and body.
                # Nested method bodies form separate function scopes.
                writes.append(part.occurrence(name, lexical=False))
                for child in (*node.decorators, *node.bases, node.body):
                    collect(child, part)
                return
            case ir.Function(name):
                writes.append(part.occurrence(name, lexical=False))
                return
            case ir.Lambda(parameters=params, body=expr):
                # Unlike a nested def, a lambda can share the enclosing
                # collision domain. Include defaults and free reads.
                collect(params, part)
                collect(expr, part)
                return
            case ir.Parameter(name=name):
                # A lambda binder can be renamed even when unused.
                reads.append(part.occurrence(name))
            case ir.ScopeFacts() | ir.Frame():
                return
            case ir.Assign(ir.Local(name), value):
                writes.append(part.occurrence(name))
                collect(value, part)
                return
            case ir.Local(name):
                if not _explicit_read(name):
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
                # A row target can be freshened in the presence of another
                # part. It participates in hygiene but never writes the suite.
                targets = (node.name,) if isinstance(node, ir.Collect) else node.names
                reads.extend(part.occurrence(n) for n in targets)
        for child in children(node):
            collect(child, part)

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
