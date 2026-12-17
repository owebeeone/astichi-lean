"""Resolve a whole authored assembly before validation, projection or emission."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from types import MappingProxyType

from . import declarations, ir
from .arguments import validate_keywords
from .tree import Address, descend, map_children, walk

type Names = dict[str, ir.Node]
type Directives = tuple[ir.ImportName | ir.ExportName, ...]


def directives(node: ir.Node) -> Directives:
    if isinstance(node, ir.Clause):
        node = node.branch
    if isinstance(node, ir.Block):
        return tuple(
            n for n in node.statements if isinstance(n, (ir.ImportName, ir.ExportName))
        )
    return node.imports if isinstance(node, ir.Arguments) else ()


def unwrap(node):
    while isinstance(node, ir.Part):
        node = node.body
    return node


def spelling(name: str | ir.Node) -> str | ir.Node:
    value = unwrap(name)
    return value.name if isinstance(value, ir.BoundName) else value


@dataclass(frozen=True, slots=True)
class _Choice(ir.Node):
    """Both readings of one ordinary name resolved at the same binding site."""

    plain: str | ir.Node
    scoped: ir.ShellName


def view(node, *, scoped: bool):
    if isinstance(node, _Choice):
        return node.scoped if scoped else node.plain
    return map_children(node, lambda child: view(child, scoped=scoped))


def dispatch(
    node: ir.Node, issues: list[ir.Issue], origin: str, path: tuple[str, ...] = ()
) -> ir.Node:
    """Recognize keyed sorts only on resolved, validated ordinary call IR."""
    if isinstance(node, ir.Part):
        origin = node.origin
        if node.via:
            path = (*path, node.via)
    elif isinstance(node, ir.Port):
        path = (*path, node.hole.name)
    node = map_children(node, lambda child: dispatch(child, issues, origin, path))
    if not isinstance(node, ir.Invoke):
        return node
    callee, args = unwrap(node.callee), node.arguments
    if (
        not isinstance(callee, ir.Local)
        or len(args.positional) != 1
        or len(args.keywords) != 1
    ):
        return node
    kw = args.keywords[0]
    if not isinstance(kw, ir.Keyword) or spelling(kw.name) != "key":
        return node
    fn = unwrap(kw.value)
    if not isinstance(fn, ir.Lambda) or len(fn.parameters.entries) != 1:
        return node
    param = fn.parameters.entries[0]
    body = unwrap(fn.body)
    if not (
        isinstance(param, ir.Parameter)
        and param.kind == "positional"
        and param.default is None
        and isinstance(body, ir.Access)
        and isinstance(body.key, ir.Literal)
        and isinstance(body.key.value, str)
        and isinstance(body.receiver, ir.Local)
        and spelling(body.receiver.name) == spelling(param.name)
    ):
        return node
    key = spelling(callee.name)
    if isinstance(key, str) and key != "sorted":
        return node
    # An Operand describes how to run its value and test. It does not
    # communicate syntax to an independent caller. Never optimize across
    # those seams. A name inside a Local is different: it is a String
    # argument, so both the open and closed caller can inspect it.
    if any(
        isinstance(site, ir.Part) for site in (node.callee, kw.name, kw.value, fn.body)
    ):
        issue = ir.Issue(
            origin,
            node.line,
            node.column,
            "keyed sort crosses a syntax hole, use the materialized tree",
            path,
        )
        if issue not in issues:
            issues.append(issue)
        return node
    (rows,) = args.positional
    if isinstance(rows, ir.Spread) or (
        isinstance(rows, ir.Port) and isinstance(rows.hole, ir.ArgumentsHole)
    ):
        rows = replace(args, keywords=())
    builtin = ir.Sorted(rows, body.key.value)
    if isinstance(key, str):
        return builtin
    # A still-open name is a parameter of the theorem. Keep both paths.
    return ir.NameCase(key, "sorted", builtin, node)


@dataclass(frozen=True, slots=True)
class Site:
    """Authored directives for replay when selecting a subtree."""

    parents: tuple[ir.Frame, ...] = ()
    here: Directives = ()


@dataclass(frozen=True, slots=True)
class Resolution:
    ordinary: ir.Part
    scoped: ir.Part | None
    inputs: tuple[ir.Port | ir.OuterName, ...]
    issues: tuple[ir.Issue, ...]
    supplied: frozenset[Address]
    sites: Mapping[int, Site]


@dataclass(frozen=True, slots=True)
class _Scope:
    # Explicit marker reads use the insertion site's suppliers. Ordinary
    # Python names use the shell's own bindings. Only late substitutions
    # flow into inline children. A fresh block always resets that channel.
    incoming: Names = field(default_factory=dict)
    direct: frozenset[str] = frozenset()
    visible: Names = field(default_factory=dict)
    exports: frozenset[str] = frozenset()
    ordinary: Names = field(default_factory=dict)
    late: Names = field(default_factory=dict)
    ambient: bool = False
    site: Site = Site()

    def reference(self, n: ir.Node) -> ir.Node:
        if isinstance(n, ir.OuterName):
            return self.incoming.get(n.name, n)
        if isinstance(n, ir.Port) and isinstance(n.hole, ir.ImportedName):
            key = n.hole.name
            if key in self.incoming:
                return self.incoming[key]
            if key in self.direct:
                return ir.OuterName(key)
        return n

    def lexical(self, key: str | ir.Node) -> str | ir.Node:
        if not isinstance(key, str):
            return key
        if key in self.ordinary:
            return self.ordinary[key]
        return _Choice(key, ir.ShellName(key)) if self.ambient else key

    def enter(self, inline: bool) -> _Scope:
        parents = self.site.parents
        if self.site.here or parents:
            parents = (*parents, ir.Frame(self.site.here))
        names = self.late if inline else {}
        return _Scope(
            self.visible,
            self.exports,
            self.visible,
            ordinary=names,
            late=names,
            ambient=inline and self.ambient,
            site=Site(parents),
        )


class _Resolver:
    def __init__(self):
        self.issues: list[ir.Issue] = []
        self.supplied: set[Address] = set()
        self.sites: dict[int, Site] = {}

    def declare(
        self, scope: _Scope, entries: Directives, origin: str, path: tuple[str, ...]
    ) -> _Scope:
        if not entries:
            return scope
        visible = scope.visible.copy()
        ordinary = scope.ordinary.copy()
        late = scope.late.copy()
        exports = set(scope.exports)
        seen = set()
        for d in entries:
            if isinstance(d, ir.ExportName):
                exports.add(d.name)
                continue
            name = d.source
            ref = (
                ir.BoundName(d.name)
                if isinstance(d.name, str)
                else scope.reference(d.name)
            )
            value = unwrap(ref)
            reason = None
            if name in seen:
                reason = f"duplicate import {name}"
            elif name in visible and unwrap(visible[name]) != value:
                reason = f"conflicting nested bindings for {name!r}, use the materialized tree"
            elif (
                d.carrier
                and isinstance(value, ir.BoundName)
                and any(
                    k != name and (k == value.name or unwrap(v) == value)
                    for k, v in visible.items()
                )
            ):
                reason = (
                    f"ambiguous carrier binding for {name!r}, use the materialized tree"
                )
            if reason:
                self.issues.append(ir.Issue(origin, d.line, d.column, reason, path))
            seen.add(name)
            visible[name] = ref
            if d.shell:
                forwarded = isinstance(ref, ir.OuterName) or ref is not d.name
                if d.carrier or forwarded:
                    late[name] = ref
                if isinstance(ref, ir.Port):
                    # A directly supplied block renames its own reads. An
                    # enclosing substitution can also rename inline children.
                    late[name] = _Choice(late.get(name, name), ir.ShellName(name))
                ordinary[name] = late[name] if d.carrier else ref
        for key in sorted(exports & seen):
            self.issues.append(
                ir.Issue(origin, 1, 1, f"conflicting import and export {key}", path)
            )
        return replace(
            scope,
            visible=visible,
            exports=frozenset(exports),
            ordinary=ordinary,
            late=late,
            site=Site(scope.site.parents, scope.site.here + entries),
        )

    def visit(
        self,
        node: ir.Node,
        scope: _Scope,
        at: Address,
        origin: str,
        path: tuple[str, ...],
    ) -> ir.Node:
        def visit(child, loc):
            return self.visit(child, scope, loc, origin, path)

        if isinstance(node, ir.Part):
            origin = node.origin
            if node.via:
                path = (*path, node.via)
            # A projection replays the same boundaries as its source. The body
            # is child zero and any inherited frames follow in structural order.
            frames = []
            for i, frame in enumerate(node.enclosing, 1):
                scope = scope.enter(False)
                frames.append(visit(frame, (*at, i)))
                scope = self.declare(scope, frame.declarations, origin, path)
            inline = not isinstance(node.body, (ir.Block, ir.Clause, ir.Parameters))
            scope = self.declare(
                scope.enter(inline), directives(node.body), origin, path
            )
            return replace(
                node, body=visit(node.body, (*at, 0)), enclosing=tuple(frames)
            )

        if isinstance(node, (ir.Block, ir.Loop)):
            self.sites[id(node)] = scope.site
        if isinstance(node, ir.Unknown):
            self.issues.append(replace(node.issue, path=path))
        if isinstance(node, (ir.Port, ir.OuterName)):
            ref = scope.reference(node)
            if ref is not node:
                self.supplied.add(at)
                return ref
            if isinstance(node, ir.Port):
                path = (*path, node.hole.name)

        if (
            isinstance(node, (ir.Block, ir.Function, ir.Class, ir.Lambda))
            and node.scope
        ):
            facts = node.scope
            if any(
                d.shell
                and (
                    d.source in facts.names
                    or spelling(scope.visible[d.source]) in facts.names
                )
                for d in scope.site.here
                if isinstance(d, ir.ImportName)
            ):
                self.issues.append(
                    ir.Issue(
                        origin, facts.line, facts.column, "shadowed boundary name", path
                    )
                )
        if isinstance(node, ir.Function) and set(node.captures).intersection(
            scope.ordinary
        ):
            self.issues.append(ir.Issue(origin, 1, 1, "renamed nonlocal capture", path))
        if isinstance(node, (ir.Function, ir.Class)):
            # Signature, bases, decorators and body use one insertion site.
            scope = self.declare(scope, directives(node.body), origin, path)
        if isinstance(node, ir.Handler) and "BaseException" in scope.ordinary:
            self.issues.append(
                ir.Issue(
                    origin, node.line, node.column, "renamable exception filter", path
                )
            )

        value = descend(node, at, visit)
        if isinstance(value, (ir.Local, ir.Collect, ir.Parameter, ir.Loop, ir.Delete)):
            return replace(value, name=scope.lexical(value.name))
        if isinstance(value, (ir.Comprehension, ir.UnpackLoop)):
            return replace(value, names=tuple(map(scope.lexical, value.names)))
        return value

    def run(self, root: ir.Part) -> ir.Part:
        return self.visit(root, _Scope(ambient=True), (), root.origin, ())


def resolve(root: ir.Part, expression: bool) -> Resolution:
    """Compute names and all consumers' inputs from one immutable assembly."""
    primary = _Resolver()
    names = primary.run(root)
    linked = view(names, scoped=False)
    inputs = []
    seen = {}
    companion = expression or isinstance(root.body, (ir.Arguments, ir.Parameters))
    for node, _ in walk(linked):
        if isinstance(node, ir.Parameters):
            declarations.validate_signature(node)
        if isinstance(node, ir.Arguments):
            validate_keywords(node)
        if (
            isinstance(node, ir.ImportName)
            and node.shell
            and isinstance(node.name, ir.Port)
        ):
            companion = True
        if isinstance(node, ir.OuterName):
            inputs.append(node)
        if isinstance(node, ir.Port):
            h = node.hole
            if h.name in seen and (seen[h.name] != h or isinstance(h, ir.VARIADIC)):
                raise ValueError(f"ambiguous or recursive hole {h.name!r}")
            seen[h.name] = h
            inputs.append(node)
    ordinary = dispatch(linked, primary.issues, root.origin)
    scoped = (
        dispatch(view(names, scoped=True), primary.issues, root.origin)
        if companion
        else None
    )
    return Resolution(
        ordinary,
        scoped,
        tuple(inputs),
        tuple(primary.issues),
        frozenset(primary.supplied),
        MappingProxyType(primary.sites),
    )
