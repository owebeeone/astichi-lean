"""Track lexical binding identity in a live suite and its projections."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .resolution import _Scope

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
    scope: _Scope

    def enter(self, key: str, body: ir.Node) -> _Part:
        return _Part((*self.owner, key), self.scope.child(body))

    def occurrence(self, name: str | ir.Node, *, lexical: bool = True) -> ir.Binding:
        # A late substitution can change the destination without changing
        # the author. Only a declaration here links ownership to a supplier.
        if lexical and isinstance(name, str):
            return self.scope.binding(self.owner, name)
        return ir.Binding(self.owner, name)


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
    facts: ir.ScopeFacts,
    body: ir.Node,
    scope: _Scope,
    omit: frozenset[int] = frozenset(),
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
                    key = f"{node.hole.name}[{index}]"
                    collect(child.body, part.enter(key, child.body))
                if not parts and default is not None:
                    collect(default, part)
                return
            case ir.Part(body=child):
                # Sharing the caller's substitution map does not make two
                # separately authored expressions the same lexical owner.
                if node.via:
                    part = part.enter(node.via, child)
                collect(child, part)
                return
            case ir.Class(name):
                # Astichi allocates names across the class header and body.
                # Nested method bodies form separate function scopes.
                writes.append(part.occurrence(name, lexical=False))
                local = replace(part, scope=part.scope.declare(directives(node.body)))
                for child in (*node.decorators, *node.bases, node.body):
                    collect(child, local)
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
                elif isinstance(name, ir.Part) and not part.owner:
                    # A host pass is a read even without an import declaration.
                    reads.append(ir.Binding((), name))
                elif isinstance(name, (ir.Port, ir.OuterName)) and any(
                    isinstance(d, ir.ImportName)
                    and not d.shell
                    and not isinstance(d.name, ir.OuterName)
                    and d.source
                    == (name.hole.name if isinstance(name, ir.Port) else name.name)
                    for d in scope.site.here
                ):
                    # A pass to this function's explicit import protects
                    # the destination even without an ordinary host read.
                    key = name.hole.name if isinstance(name, ir.Port) else name.name
                    reads.append(ir.Binding((), scope.visible[key]))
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

    collect(body, _Part(facts.owner, scope))
    return replace(
        facts,
        reads=tuple(dict.fromkeys(reads)),
        writes=tuple(dict.fromkeys(writes)),
        scan=False,
        owner=selected_owner,
    )


@dataclass(frozen=True, slots=True)
class Suite:
    """Transient provenance for one enclosing definition at a site."""

    signature: ir.ScopeFacts
    body: ir.Node
    complete: ir.ScopeFacts
    scope: _Scope

    def project(self, omit: frozenset[int], *, inserted: bool) -> ir.ScopeFacts:
        # Recompute only the selected operations when a projection is filled.
        outer = with_body(self.signature, self.body, self.scope, omit)
        if inserted and not outer.owner:
            # A zero-length slice has no selected node to supply an owner.
            outer = replace(outer, owner=("<inserted>",))
        return replace(outer, scan=True)
