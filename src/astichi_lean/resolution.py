"""Resolve a whole authored assembly before validation, projection or emission."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from types import MappingProxyType

from . import binders, declarations, ir
from .arguments import lane, validate_keywords
from .tree import Address, children, descend, map_children, walk

type Names = dict[str, ir.Node]
type Directives = tuple[ir.ImportName | ir.ExportName, ...]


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


def when_equal(left, right, yes: ir.Node, no: ir.Node) -> ir.Node:
    """Fold known comparisons. Open strings must be tested on application."""
    if left == right:
        return yes
    if isinstance(left, str) and isinstance(right, str):
        return no
    return ir.NameCase(left, right, yes, no)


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
    if not isinstance(callee, ir.Local):
        return node
    key = spelling(callee.name)
    if isinstance(key, str) and key != "sorted":
        return node

    def unsupported(reason):
        issue = ir.Issue(origin, node.line, node.column, reason, path)
        if issue not in issues:
            issues.append(issue)
        return node

    # Separate the authored key from residual positional and keyword
    # lanes. Empty payloads disappear at application, including when
    # plugging a precompiled argument list into the independent host.
    fixed = [n for n in args.keywords if isinstance(n, ir.Keyword)]
    if not fixed:
        if not any(
            isinstance(p, ir.Port)
            and type(p.hole) in (ir.KeywordHole, ir.ArgumentsHole)
            for p in (*args.positional, *args.keywords)
        ):
            return node
        # An argument list supplies computations, never the syntax of a
        # lambda. Fail closed for such a supplied sort key on both paths.
        if key == "sorted" and any(
            isinstance(n, ir.Keyword) and spelling(n.name) == "key"
            for n in lane(args, keywords=True)
        ):
            return unsupported("opaque sort key, use the materialized tree")
        return when_equal(key, "sorted", ir.OpaqueSort(node), node)
    if len(fixed) != 1:
        return node
    kw = fixed[0]
    label = spelling(kw.name)
    if isinstance(label, str) and label != "key":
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
        and isinstance(unwrap(body.receiver), ir.Local)
    ):
        return node
    receiver = spelling(unwrap(body.receiver).name)
    binder = spelling(param.name)
    if isinstance(receiver, str) and isinstance(binder, str) and receiver != binder:
        return node
    attr = unwrap(body.key)
    if isinstance(attr, ir.Literal) and isinstance(attr.value, str):
        attribute = attr.value
    elif isinstance(attr, ir.Port) and isinstance(attr.hole, ir.External):
        attribute = attr
    else:
        return unsupported("keyed sort requires a text attribute")
    if any(
        isinstance(site, ir.Part)
        for site in (node.callee, kw.value, fn.body, body.receiver)
    ):
        return unsupported(
            "keyed sort crosses a syntax hole, use the materialized tree"
        )

    extras = tuple(k for k in args.keywords if k is not kw)
    rows = replace(args, keywords=extras)
    if not extras and len(args.positional) == 1:
        item = args.positional[0]
        if not (
            isinstance(item, ir.Spread)
            or (isinstance(item, ir.Port) and isinstance(item.hole, ir.ArgumentsHole))
        ):
            rows = item
    selected = when_equal(receiver, binder, ir.Sorted(rows, attribute), node)
    selected = when_equal(label, "key", selected, node)
    return when_equal(key, "sorted", selected, node)


@dataclass(frozen=True, slots=True)
class Site:
    """Authored directives for replay when selecting a subtree."""

    parents: tuple[ir.Frame, ...] = ()
    here: Directives = ()
    checks: tuple[ir.ScopeFacts, ...] = ()
    suites: tuple[binders.Suite, ...] = ()

    def projection(self, selected: tuple[ir.Node, ...]) -> Site:
        if not self.suites:
            return self
        omit = frozenset(map(id, selected))
        enclosing = {id(s.complete): s for s in self.suites}

        def keep(checks, inserted):
            return tuple(
                (
                    enclosing[id(f)].project(omit, inserted=inserted)
                    if id(f) in enclosing
                    else f
                )
                for f in checks
            )

        return Site(
            tuple(replace(f, checks=keep(f.checks, True)) for f in self.parents),
            self.here,
            keep(self.checks, False),
        )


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

    def declare(
        self,
        entries: Directives,
        issues: list[ir.Issue] | None = None,
        origin: str = "",
        path: tuple[str, ...] = (),
    ) -> _Scope:
        if not entries:
            return self
        visible = self.visible.copy()
        ordinary = self.ordinary.copy()
        late = self.late.copy()
        exports = set(self.exports)
        seen = set()
        for d in entries:
            if isinstance(d, ir.ExportName):
                exports.add(d.name)
                continue
            name = d.source
            ref = (
                ir.BoundName(d.name)
                if isinstance(d.name, str)
                else self.reference(d.name)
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
            if reason and issues is not None:
                issues.append(ir.Issue(origin, d.line, d.column, reason, path))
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
            elif not isinstance(d.name, ir.OuterName):
                # Direct function imports rewrite the function's authored
                # occurrences. An inherited outer_bind only supplies a name.
                ordinary[name] = ref
        if issues is not None:
            for key in sorted(exports & seen):
                issues.append(
                    ir.Issue(origin, 1, 1, f"conflicting import and export {key}", path)
                )
        return replace(
            self,
            visible=visible,
            exports=frozenset(exports),
            ordinary=ordinary,
            late=late,
            site=replace(self.site, here=self.site.here + entries),
        )

    def child(
        self,
        body: ir.Node,
        issues: list[ir.Issue] | None = None,
        origin: str = "",
        path: tuple[str, ...] = (),
    ) -> _Scope:
        """Enter an insertion with exactly the rules used by emission.

        Collecting live accesses only needs the environment. The main
        traversal reports diagnostics with the actual origin and path.
        """
        inline = not isinstance(body, (ir.Block, ir.Clause, ir.Parameters))
        child = self.enter(inline)
        entries = binders.directives(body)
        if not entries:
            return child
        return child.declare(entries, issues, origin, path)

    def binding(self, owner: tuple[str, ...], key: str) -> ir.Binding:
        target = self.lexical(key)
        if isinstance(target, _Choice):
            target = target.plain
        supplier = any(
            isinstance(d, ir.ImportName) and d.shell and d.source == key
            for d in self.site.here
        )
        # A substitution can reach through an undeclared wrapper. Sharing
        # lexical storage requires an import at *each* intervening part.
        # Keep the path down to the outermost contiguous import.
        if supplier and len(owner) > 1:
            for frame in reversed(self.site.parents):
                if len(owner) == 1 or not any(
                    isinstance(d, ir.ImportName) and d.shell and d.source == key
                    for d in frame.declarations
                ):
                    break
                owner = owner[:-1]
        return ir.Binding(owner, target, key if supplier else None)

    def conflict(self, facts: ir.ScopeFacts) -> str | None:
        """Compare identities before testing for a shared storage key."""

        def standalone(name):
            value = spelling(name)
            return value.name if isinstance(value, ir.OuterName) else value

        signature = {standalone(n) for n in facts.names}
        parameters = signature | {standalone(n) for n in facts.parameters}
        own = signature | {standalone(w.name) for w in facts.writes if not w.owner}
        private = [w for w in facts.writes if w.owner and w.supplier is None]
        inserted = parameters | {standalone(w.name) for w in private}
        for d in self.site.here:
            if not isinstance(d, ir.ImportName):
                continue
            # Definition parameters and unlinked targets can shadow the host.
            # An explicit import is a write through the supplier itself.
            if d.shell:
                target = standalone(self.visible[d.source])
                if d.source in own or target in own or target in inserted:
                    return "shadowed boundary name"
            elif d.source in inserted:
                return "shadowed boundary name"

        # The first import shares its immediate parent's binding.
        # Passes that use an explicit definition import reserve its owner.
        owners = {}
        for access in (*facts.reads, *facts.writes):
            owner = access.owner[:-1] if access.supplier else access.owner
            owners.setdefault(standalone(access.name), set()).add(owner)
        for parameter in parameters:
            owners.setdefault(parameter, set()).add(())
        for target, origins in owners.items():
            if len(origins) > 1:
                return f"private binding {target!r} collides with another scope, use the materialized tree"
        return None

    def enter(self, inline: bool) -> _Scope:
        parents = self.site.parents
        if self.site.here or self.site.checks or parents:
            parents = (*parents, ir.Frame(self.site.here, self.site.checks))
        names = self.late if inline else {}
        return _Scope(
            self.visible,
            self.exports,
            self.visible,
            ordinary=names,
            late=names,
            ambient=inline and self.ambient,
            site=Site(parents, suites=self.site.suites),
        )


class _Resolver:
    def __init__(self):
        self.issues: list[ir.Issue] = []
        self.supplied: set[Address] = set()
        self.sites: dict[int, Site] = {}

    def check(
        self,
        scope: _Scope,
        facts: ir.ScopeFacts,
        origin: str,
        path: tuple[str, ...],
        body: ir.Node | None = None,
        selected: _Scope | None = None,
    ) -> _Scope:
        # A projection can be bound *after* selection. Preserve these
        # constraints and replay them at the same shell, including binders
        # whose identifiers are still ports.
        suites = scope.site.suites
        if body is not None:
            selected = selected or scope
            complete = binders.with_body(facts, body, selected)
            suites = (*suites, binders.Suite(facts, body, complete, selected))
            facts = complete

        reason = scope.conflict(facts)
        if reason:
            self.issues.append(ir.Issue(origin, facts.line, facts.column, reason, path))
        if set(facts.captures).intersection(scope.ordinary):
            self.issues.append(
                ir.Issue(
                    origin, facts.line, facts.column, "renamed nonlocal capture", path
                )
            )
        return replace(
            scope,
            site=replace(scope.site, checks=(*scope.site.checks, facts), suites=suites),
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
            if (
                node.via_import
                and isinstance(node.body, ir.BoundName)
                and node.body.name in scope.incoming
            ):
                self.issues.append(
                    ir.Issue(
                        origin,
                        1,
                        1,
                        "forwarded identifier requires the composition observer",
                        path,
                    )
                )
            origin = node.origin
            if node.via:
                path = (*path, node.via)
            # A projection replays the same boundaries as its source. The body
            # is child zero and any inherited frames follow in structural order.
            frames = []
            pending = []
            for i, frame in enumerate(node.enclosing, 1):
                scope = scope.enter(False)
                frames.append(visit(frame, (*at, i)))
                scope = scope.declare(frame.declarations, self.issues, origin, path)
                checks = frames[-1].checks
                if checks:
                    # Defer collection until the selected body's environment
                    # exists. Conflict rules still belong to the outer frame.
                    pending.append((len(scope.site.parents), scope, checks))
                    scope = replace(scope, site=replace(scope.site, checks=checks))
            scope = scope.child(node.body, self.issues, origin, path)
            if pending:
                parents = list(scope.site.parents)
                suites = scope.site.suites
                for index, enclosing, checks in pending:
                    enclosing = replace(
                        enclosing, site=replace(enclosing.site, suites=suites)
                    )
                    for facts in checks:
                        enclosing = self.check(
                            enclosing,
                            facts,
                            origin,
                            path,
                            node.body if facts.scan else None,
                            scope,
                        )
                    parents[index] = replace(
                        parents[index], checks=enclosing.site.checks
                    )
                    suites = enclosing.site.suites
                scope = replace(
                    scope,
                    site=replace(scope.site, parents=tuple(parents), suites=suites),
                )
            inherited = []
            for index, facts in enumerate(node.inherited, len(frames) + 1):
                facts = visit(facts, (*at, index))
                inherited.append(facts)
                scope = self.check(
                    scope, facts, origin, path, node.body if facts.scan else None
                )
            return replace(
                node,
                body=visit(node.body, (*at, 0)),
                enclosing=tuple(frames),
                inherited=tuple(inherited),
            )

        if isinstance(node, ir.Unknown):
            self.issues.append(replace(node.issue, path=path))
        if isinstance(node, (ir.Port, ir.OuterName)):
            ref = scope.reference(node)
            if ref is not node:
                self.supplied.add(at)
                return ref
            if isinstance(node, ir.Port):
                path = (*path, node.hole.name)

        if isinstance(node, ir.Function):
            # A nested function starts a new collision domain. A class
            # still participates in the outer definition's hygiene.
            scope = replace(scope, site=replace(scope.site, suites=()))
        if isinstance(node, (ir.Function, ir.Class)):
            # Include the definition's local imports in its binder check.
            scope = scope.declare(
                binders.directives(node.body), self.issues, origin, path
            )
        if (
            isinstance(node, (ir.Block, ir.Function, ir.Class, ir.Lambda))
            and node.scope
        ):
            facts = node.scope
            # A signature contributes its binders before local directives,
            # even when the parameter was authored directly. A named
            # function-body projection retains those same signature facts.
            supplied = ()
            if isinstance(node, (ir.Function, ir.Lambda)):
                supplied = tuple(
                    p.name
                    for slot in node.parameters.entries
                    if isinstance(slot, ir.Port)
                    for part in slot.inserted
                    for p in declarations._entries(part.body)
                )
            facts = replace(facts, parameters=supplied)
            body = node if isinstance(node, ir.Block) else node.body
            scope = self.check(scope, facts, origin, path, body)
        if isinstance(node, (ir.Block, ir.Loop)):
            # Named function bodies are blocks with their own suite.
            # Projection must see the checked site, including exclusions.
            self.sites[id(node)] = scope.site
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


def _refuse_pass_forwarding(root: ir.Part, issues: list[ir.Issue]) -> None:
    """A piece's bound pass redirects the same key in everything it holds.

    Astichi forwards a child's explicit read through each owner around it,
    whether that owner declared the key with an import or a pass. Source
    alone records no such step, so the model must not be published.
    """
    pieces: list[tuple[ir.Part, frozenset[str], tuple[str, ...]]] = [(root, frozenset(), ())]
    while pieces:
        piece, around, path = pieces.pop()
        own: set[str] = set()
        reads: list[tuple[ir.Part, tuple[str, ...]]] = []
        held: list[tuple[ir.Part, tuple[str, ...]]] = []
        nodes = [(child, path) for child in children(piece)]
        while nodes:
            node, here = nodes.pop()
            if isinstance(node, ir.Part) and not node.via_import:
                # An inserted contribution is a piece of its own.
                held.append((node, (*here, node.via) if node.via else here))
                continue
            if isinstance(node, ir.Part) and isinstance(node.body, ir.BoundName):
                reads.append((node, here))
                if node.via and node.via != node.body.name:
                    own.add(node.via)
            if isinstance(node, ir.Port):
                here = (*here, node.hole.name)
            nodes.extend((child, here) for child in children(node))
        for node, here in reads:
            if node.body.name in around:
                issue = ir.Issue(
                    piece.origin, 1, 1, "forwarded identifier requires the composition observer", here
                )
                if issue not in issues:
                    issues.append(issue)
        pieces.extend((part, around | own, here) for part, here in held)


def resolve(root: ir.Part, expression: bool) -> Resolution:
    """Compute names and all consumers' inputs from one immutable assembly."""
    primary = _Resolver()
    names = primary.run(root)
    _refuse_pass_forwarding(root, primary.issues)
    return _finish(
        view(names, scoped=False),
        expression,
        root.origin,
        primary.issues,
        primary.sites,
        frozenset(primary.supplied),
        symbolic=names,
    )


def resolve_planned(root: ir.Part, expression: bool) -> Resolution:
    """Each input is a distinct producer slot. Never infer a supplier from text."""
    sites = {}
    issues = []
    for node, path in walk(root):
        if isinstance(node, (ir.OuterName, ir.ImportName, ir.ExportName)):
            raise ir.Unsupported("unresolved boundary in a producer plan")
        if isinstance(node, ir.Unknown):
            issues.append(replace(node.issue, path=path))
        if isinstance(node, (ir.Block, ir.Loop)):
            sites[id(node)] = Site()
    return _finish(root, expression, root.origin, issues, sites, frozenset())


def _finish(
    linked: ir.Part,
    expression: bool,
    origin: str,
    issues: list[ir.Issue],
    sites: dict[int, Site],
    supplied: frozenset[Address],
    *,
    symbolic: ir.Part | None = None,
) -> Resolution:
    inputs = []
    seen = {}
    companion = expression or isinstance(linked.body, (ir.Arguments, ir.Parameters))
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
    ordinary = dispatch(linked, issues, origin)
    scoped = (
        dispatch(view(symbolic, scoped=True), issues, origin)
        if companion and symbolic is not None
        else None
    )
    return Resolution(
        ordinary,
        scoped,
        tuple(inputs),
        tuple(issues),
        supplied,
        MappingProxyType(sites),
    )
