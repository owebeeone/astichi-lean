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


def row_names(row: ir.Collect | ir.Comprehension):
    return (row.name,) if isinstance(row, ir.Collect) else row.names


def supplies_of(owner: ir.Node | None) -> dict[str, ir.Node]:
    if isinstance(owner, ir.Block):
        declarations = owner.statements
    elif isinstance(owner, ir.Arguments):
        declarations = owner.imports
    else:
        return {}
    supplies = {}
    for declaration in declarations:
        if isinstance(declaration, ir.ExportName):
            supplies[declaration.name] = ir.BoundName(declaration.name)
        elif isinstance(declaration, ir.ImportName):
            ref = declaration.name
            supplies[declaration.source] = (
                ir.BoundName(ref) if isinstance(ref, str) else ref
            )

    return supplies


def in_scope(
    part: ir.Part, owner: ir.Node | None, outer: dict[str, ir.Node]
) -> ir.Part:
    """Explicit outer reads see ancestors. Imports still need a direct supplier."""
    supplies = supplies_of(owner)
    visible = outer | supplies

    def link(node: ir.Node) -> ir.Node:
        # An explicit outer read in the contribution belongs to its enclosing
        # insertion site, even inside the contribution's own comprehension.
        if isinstance(node, ir.Part):
            # A nested insertion has its own boundary.
            return node
        if isinstance(node, ir.OuterName):
            return visible.get(node.name, node)
        if isinstance(node, ir.Port) and isinstance(node.hole, ir.ImportedName):
            return supplies.get(node.hole.name, node)
        return map_children(node, link)

    body = link(part.body)

    def relink(node: ir.Node) -> ir.Node:
        if isinstance(node, ir.Part):
            return in_scope(node, body, visible)
        return map_children(node, relink)

    return replace(part, body=relink(body))


def enclosing_scope(owner: ir.Node | None, body: ir.Node) -> ir.Node:
    """Intermediate insertions inherit visible supplies, with local precedence."""
    if not isinstance(owner, (ir.Block, ir.Arguments)) or owner is body:
        return body
    inherited = owner.statements if isinstance(owner, ir.Block) else owner.imports
    local = (
        body.statements
        if isinstance(body, ir.Block)
        else body.imports if isinstance(body, ir.Arguments) else ()
    )
    return ir.Block((*inherited, *local))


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
    elif isinstance(node, ir.Block) and any(
        isinstance(s, (ir.ExportName, ir.ImportName)) for s in node.statements
    ):
        owner = enclosing_scope(owner, node)
    if isinstance(node, (ir.Collect, ir.Comprehension)):
        # Astichi renames a row target together with a declaration in this
        # part. Only those declarations need masking. A row alone must not
        # fix a free outer read that a later enclosing insertion may rename.
        local = supplies_of(owner)
        masks = tuple(ir.ExportName(k) for k in row_names(node) if k in local)
        row = enclosing_scope(owner, ir.Block(masks)) if masks else owner
        return replace(
            node,
            source=transform(node.source, name, part, owner, outer),
            filters=tuple(transform(t, name, part, row, outer) for t in node.filters),
            value=transform(node.value, name, part, row, outer),
        )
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
        for node, _ in walk(self.root):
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
        return tuple(
            replace(node.issue, path=path)
            for node, path in walk(self.root)
            if isinstance(node, ir.Unknown)
        )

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
        body = lower.fragment(matches[0].body)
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
