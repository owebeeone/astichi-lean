"""Functional composition over syntax trees, independent of the Lean backend."""

from __future__ import annotations

import ast
from collections.abc import Callable, Iterator
from dataclasses import dataclass, fields, replace
import json
import keyword

from . import declarations, ir
from .arguments import validate_keywords
from .lower import Lower

type Source = str | ast.Module | ast.Expression | ast.stmt | ast.expr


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


def scope_issues(
    node: ir.Node, bindings: dict[str, ir.Node], origin: str, path: tuple[str, ...] = ()
) -> Iterator[ir.Issue]:
    """Two independent renames of one import need the client's resolution."""
    if isinstance(node, ir.Unknown):
        yield replace(node.issue, path=path)
    if isinstance(node, ir.Part):
        origin = node.origin
        if node.via:
            path = (*path, node.via)
    elif isinstance(node, ir.Port):
        path = (*path, node.hole.name)
    elif isinstance(node, (ir.Block, ir.Arguments, ir.Function, ir.Class)):
        site = node.body if isinstance(node, (ir.Function, ir.Class)) else node
        entries = declarations_of(site)
        for entry in entries:
            if not isinstance(entry, ir.ImportName):
                continue
            name = entry.source
            ref = entry.name
            if isinstance(ref, ir.Part):
                ref = ref.body
            if isinstance(ref, str):
                ref = ir.BoundName(ref)
            if name in bindings and bindings[name] != ref:
                yield ir.Issue(
                    origin,
                    entry.line,
                    entry.column,
                    f"conflicting nested bindings for {name!r}, use the materialized tree",
                    path,
                )
            if (
                entry.carrier
                and isinstance(ref, ir.BoundName)
                and any(
                    k != name and (k == ref.name or v == ref)
                    for k, v in bindings.items()
                )
            ):
                yield ir.Issue(
                    origin,
                    entry.line,
                    entry.column,
                    f"ambiguous carrier binding for {name!r}, use the materialized tree",
                    path,
                )
            bindings = bindings | {name: ref}
    for child in children(node):
        yield from scope_issues(child, bindings, origin, path)


def declarations_of(owner: ir.Node | None) -> tuple[ir.Node, ...]:
    if isinstance(owner, ir.Block):
        return owner.statements
    if isinstance(owner, ir.Arguments):
        return owner.imports
    return ()


def supplies_of(owner: ir.Node | None) -> dict[str, ir.Node]:
    """Imports propagate through transparent parts. Exports are direct only."""
    supplies = {}
    for declaration in declarations_of(owner):
        if isinstance(declaration, ir.ImportName):
            ref = declaration.name
            supplies[declaration.source] = (
                ir.BoundName(ref) if isinstance(ref, str) else ref
            )

    return supplies


type Rename = Callable[[str], str | ir.Node]


def inline_names(node: ir.Node, ambient: Rename | None = None) -> ir.Node:
    """Apply late shell renames to inline syntax, including row binders.

    Statement and parameter contributions start fresh scopes. Expression
    and argument insertions join their containing shell. Only ordinary
    Name and arg spellings can change here. Explicit references already carry
    their own binding and must never be substituted twice.
    """

    def visit(current: ir.Node, rename: Rename | None) -> ir.Node:
        if isinstance(current, ir.Part):
            body = current.body
            if isinstance(body, ir.Clause):
                body = body.branch
            if isinstance(body, (ir.Block, ir.Parameters)):
                rename = None
            # Astichi resolves these carrier imports on the assembled
            # payload, even when the caller bound the carrier directly.
            names = {}
            for d in declarations_of(body):
                if not isinstance(d, ir.ImportName) or not d.shell:
                    continue
                if ambient and isinstance(d.name, ir.Port):
                    names[d.source] = ambient(d.source)
                elif d.carrier or d.forwarded or isinstance(d.name, ir.OuterName):
                    names[d.source] = d.name
            if names:
                inherited = rename

                def lookup(key: str) -> str | ir.Node:
                    if key in names:
                        return names[key]
                    return inherited(key) if inherited else key

                rename = lookup

        result = map_children(current, lambda child: visit(child, rename))
        if rename is not None:
            if isinstance(
                result, (ir.Local, ir.Collect, ir.Parameter, ir.Loop, ir.Delete)
            ) and isinstance(result.name, str):
                return replace(result, name=rename(result.name))
            if isinstance(result, (ir.Comprehension, ir.UnpackLoop)):
                return replace(
                    result,
                    names=tuple(
                        rename(n) if isinstance(n, str) else n for n in result.names
                    ),
                )
        return result

    return visit(node, ambient)


def in_scope(
    part: ir.Part, owner: ir.Node | None, outer: dict[str, ir.Node]
) -> ir.Part:
    """Resolve both first-time and previously linked demands at this site."""
    visible = outer | supplies_of(owner)
    direct = (
        {item.name for item in owner.statements if isinstance(item, ir.ExportName)}
        if isinstance(owner, ir.Block)
        else set()
    )

    def link(node: ir.Node) -> ir.Node:
        # An explicit outer read in the contribution belongs to its enclosing
        # insertion site, even inside the contribution's own comprehension.
        if isinstance(node, ir.Part):
            # A nested insertion has its own boundary.
            return node
        if isinstance(node, ir.ImportName):
            # Preserve the distinction between a supplier already bound on
            # this host and a rename applied after its expressions were filled.
            forwarded = node.forwarded or (
                node.source in visible
                and isinstance(node.name, (ir.Port, ir.OuterName))
            )
            return replace(map_children(node, link), forwarded=forwarded)
        if isinstance(node, ir.OuterName):
            return visible.get(node.name, node)
        if isinstance(node, ir.Port) and isinstance(node.hole, ir.ImportedName):
            key = node.hole.name
            if key in visible:
                return visible[key]
            return ir.OuterName(key) if key in direct else node
        return map_children(node, link)

    body = link(part.body)

    def relink(node: ir.Node, site: ir.Node) -> ir.Node:
        if isinstance(node, ir.Part):
            return in_scope(node, site, visible)
        site = enclosing_scope(site, node)
        return map_children(node, lambda child: relink(child, site))

    return replace(part, body=relink(body, body))


def enclosing_scope(owner: ir.Node | None, node: ir.Node) -> ir.Node | None:
    """Use the same declaration site when filling and revisiting a filled part."""
    if isinstance(node, (ir.Function, ir.Class)):
        # Headers and bodies share the declaration's suppliers.
        node = node.body
    if (
        not isinstance(node, ir.Block)
        or node is owner
        or not any(
            isinstance(s, (ir.ExportName, ir.ImportName)) for s in node.statements
        )
    ):
        return owner
    if isinstance(owner, ir.Block):
        inherited = owner.statements
    elif isinstance(owner, ir.Arguments):
        inherited = owner.imports
    else:
        return node
    return ir.Block((*inherited, *node.statements))


def transform(
    node: ir.Node,
    name: str,
    part: ir.Part | None,
    owner: ir.Node | None = None,
    outer: dict[str, ir.Node] | None = None,
) -> ir.Node:
    if outer is None:
        outer = {}
    if isinstance(node, ir.Part):
        outer = outer | supplies_of(owner)
        owner = node.body
    else:
        owner = enclosing_scope(owner, node)
    if isinstance(node, ir.Port) and node.hole.name == name:
        if part is None:
            if node.fallback is None or node.inserted:
                raise ValueError(f"{name} has no available fallback")
            return node.fallback
        if not isinstance(node.hole, (ir.Identifier, ir.External)):
            part = in_scope(part, owner, outer)
        if not isinstance(node.hole, ir.VARIADIC):
            return replace(part, via=name)
        items = sorted((*node.inserted, part), key=lambda c: c.order)
        return ir.Port(node.hole, inserted=tuple(items))
    return map_children(node, lambda child: transform(child, name, part, owner, outer))


@dataclass(frozen=True, slots=True)
class Fragment:
    root: ir.Part
    expression: bool = False

    def __post_init__(self) -> None:
        seen: dict[str, ir.Hole] = {}
        # Renaming inline parameters can create collisions after a splice.
        for node, _ in walk(inline_names(self.root)):
            if isinstance(node, ir.Arguments):
                validate_keywords(node)
            if isinstance(node, ir.Sorted) and isinstance(node.rows, ir.Arguments):
                validate_keywords(node.rows, reserved=("key",))
            if isinstance(node, ir.Parameters):
                declarations.validate_signature(node)
            if isinstance(node, ir.Port):
                if node.hole.name in seen:
                    existing = seen[node.hole.name]
                    if node.hole != existing or isinstance(node.hole, ir.VARIADIC):
                        raise ValueError(
                            f"ambiguous or recursive hole {node.hole.name!r}"
                        )
                seen[node.hole.name] = node.hole

    @property
    def arguments(self) -> bool:
        return isinstance(self.root.body, ir.Arguments)

    @property
    def holes(self) -> tuple[ir.Hole, ...]:
        return tuple(
            dict.fromkeys(
                n.hole
                for n, _ in walk(self.root)
                if isinstance(n, ir.Port) and not n.inserted
            )
        )

    @property
    def issues(self) -> tuple[ir.Issue, ...]:
        return tuple(scope_issues(self.root, {}, self.root.origin))

    @property
    def closed(self) -> bool:
        return not self.issues and not self.holes

    def _port(self, name: str) -> ir.Port:
        for n, _ in walk(self.root):
            if isinstance(n, ir.Port) and n.hole.name == name:
                return n
        raise ValueError(f"no hole named {name!r}")

    def _with(self, name: str, part: ir.Part | None) -> Fragment:
        root = transform(self.root, name, part)
        if not isinstance(root, ir.Part):
            raise TypeError("invalid root")
        # Keep authored spellings for both the ordinary and scoped terms.
        return Fragment(root, self.expression)

    def fill(self, name: str, child: Fragment | Source, *, order: int = 0) -> Fragment:
        port = self._port(name)
        if isinstance(port.hole, ir.External):
            raise ValueError(f"use bind for external {name!r}")
        if isinstance(port.hole, ir.Identifier):
            raise ValueError(f"use bind_identifier for identifier {name!r}")
        expr = isinstance(port.hole, (ir.ExpressionHole, ir.ElementHole))
        if type(order) is not int or (
            isinstance(port.hole, ir.ExpressionHole) and order != 0
        ):
            raise ValueError("only variadic insertions accept integer ordering")
        if isinstance(child, str) and expr:
            try:
                child = ast.parse(child, mode="eval")
            except SyntaxError as e:
                raise ValueError("expected an expression") from e
        if not isinstance(child, Fragment):
            child = compile_fragment(child, origin=name)
        payload = child.root.body
        if (
            isinstance(port.hole, ir.ElementHole)
            and isinstance(payload, ir.Block)
            and len(payload.statements) == 1
            and isinstance(payload.statements[0], ir.Discard)
        ):
            child = Fragment(
                replace(child.root, body=payload.statements[0].expression), True
            )
            payload = child.root.body
        if child.expression != expr or any(
            isinstance(payload, kind) != isinstance(port.hole, hole)
            for kind, hole in (
                (ir.Arguments, ir.ArgumentsHole),
                (ir.Parameters, ir.ParameterHole),
                (ir.Clause, ir.ClauseHole),
            )
        ):
            raise ValueError(f"wrong fragment shape for {name}")
        if isinstance(payload, ir.Arguments):
            if isinstance(port.hole, ir.PositionalHole) and payload.keywords:
                raise ValueError(f"{name} accepts only positional arguments")
            if isinstance(port.hole, ir.KeywordHole) and payload.positional:
                raise ValueError(f"{name} accepts only keyword arguments")
        if any(
            isinstance(n, ir.Port) and n.hole.name == name for n, _ in walk(child.root)
        ):
            raise ValueError(f"recursive hole {name}")
        return self._with(name, replace(child.root, order=order))

    def fallback(self, name: str) -> Fragment:
        self._port(name)
        return self._with(name, None)

    def bind_identifier(self, /, **names: str) -> Fragment:
        """Supply Python identifiers. This also resolves explicit import ports."""
        result = self
        for name, value in names.items():
            if not isinstance(result._port(name).hole, ir.Identifier):
                raise ValueError(f"{name} is not an identifier")
            if (
                not isinstance(value, str)
                or not value.isidentifier()
                or keyword.iskeyword(value)
            ):
                raise ValueError(f"invalid Python identifier {value!r}")
            result = result._with(name, ir.Part(name, repr(value), ir.BoundName(value)))
        return result

    def bind(self, /, **values: int | bool | str | None) -> Fragment:
        result = self
        for name, value in values.items():
            if not isinstance(result._port(name).hole, ir.External):
                raise ValueError(f"{name} is not an external")
            if type(value) not in (str, int, bool, type(None)):
                raise TypeError("only scalar bindings are supported")
            result = result._with(name, ir.Part(name, repr(value), ir.Literal(value)))
        return result

    def structure(self) -> str:
        """Preserve syntax and assembly provenance even for unsupported fragments."""

        def encode(value: object) -> dict[str, object]:
            return {
                "kind": type(value).__name__,
                **{f.name: getattr(value, f.name) for f in fields(value)},
            }

        return json.dumps(self.root, default=encode, ensure_ascii=True)

    def definition(self, name: str = "program") -> str:
        from .lean import definition

        return definition(self, name)

    def lean(self, name: str = "program") -> str:
        from .lean import prelude

        return prelude() + "\n\n" + self.definition(name) + "\n"


def compile_fragment(
    source: Source, *, origin: str = "<fragment>", function: str | None = None
) -> Fragment:
    """Snapshot a standard Python AST. A function projection models only its body."""
    if isinstance(source, str):
        source = ast.parse(source, filename=origin)
    if isinstance(source, ast.expr):
        source = ast.Expression(body=source)
    if isinstance(source, ast.stmt):
        source = ast.Module(body=[source], type_ignores=[])
    if not isinstance(source, (ast.Module, ast.Expression)):
        raise TypeError(
            "expected Python source or a standard statement or expression tree"
        )
    lower = Lower(origin)
    if function is not None:
        matches = (
            [
                n
                for n in source.body
                if isinstance(n, ast.FunctionDef) and n.name == function
            ]
            if isinstance(source, ast.Module)
            else []
        )
        if len(matches) != 1:
            raise ValueError(f"expected exactly one definition of {function!r}")
        body = declarations.project_body(lower, source.body, matches[0])
        origin += f".{function}"
    elif isinstance(source, ast.Expression):
        body = lower.expr(source.body)
    elif (
        len(source.body) == 1
        and isinstance(source.body[0], ast.FunctionDef)
        and source.body[0].name in {"astichi_params", "astichi_elif"}
    ):
        body = declarations.contribution(lower, source.body[0])
    else:
        body = lower.fragment(source.body)
    return Fragment(
        ir.Part(origin, ast.dump(source, include_attributes=True), body),
        isinstance(source, ast.Expression),
    )
