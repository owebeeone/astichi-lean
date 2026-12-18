"""Functional composition over syntax trees, independent of the Lean backend."""

from __future__ import annotations

import ast
from dataclasses import dataclass, field, fields, replace
import json
import keyword

from . import declarations, ir
from .resolution import Resolution, resolve, resolve_planned
from .tree import Address, descend, walk as walk
from .lower import Lower

type Source = str | ast.Module | ast.Expression | ast.stmt | ast.expr


def transform(
    root: ir.Part,
    name: str,
    part: ir.Part | None,
    supplied: frozenset[Address],
) -> ir.Node:
    """Splice raw contributions only at free occurrences of the chosen port."""

    def visit(node: ir.Node, at: Address) -> ir.Node:
        if isinstance(node, ir.Port) and node.hole.name == name and at not in supplied:
            if part is None:
                if node.fallback is None or node.inserted:
                    raise ValueError(f"{name} has no available fallback")
                return node.fallback
            if not isinstance(node.hole, ir.VARIADIC):
                return replace(
                    part, via=name, via_import=isinstance(node.hole, ir.ImportedName)
                )
            items = sorted((*node.inserted, part), key=lambda c: c.order)
            return ir.Port(node.hole, inserted=tuple(items))
        return descend(node, at, visit)

    return visit(root, ())


@dataclass(frozen=True, slots=True)
class Fragment:
    root: ir.Part
    expression: bool = False
    _planned: bool = field(default=False, repr=False, kw_only=True)
    resolution: Resolution = field(init=False, compare=False, repr=False)

    def __post_init__(self) -> None:
        resolver = resolve_planned if self._planned else resolve
        object.__setattr__(self, "resolution", resolver(self.root, self.expression))

    @property
    def arguments(self) -> bool:
        return isinstance(self.root.body, ir.Arguments)

    @property
    def holes(self) -> tuple[ir.Hole, ...]:
        return tuple(
            dict.fromkeys(
                n.hole
                for n in self.resolution.inputs
                if isinstance(n, ir.Port) and not n.inserted
            )
        )

    @property
    def issues(self) -> tuple[ir.Issue, ...]:
        return self.resolution.issues

    @property
    def closed(self) -> bool:
        return not self.issues and not self.holes

    def _port(self, name: str) -> ir.Port:
        for n in self.resolution.inputs:
            if isinstance(n, ir.Port) and n.hole.name == name:
                return n
        raise ValueError(f"no hole named {name!r}")

    def _with(self, name: str, part: ir.Part | None) -> Fragment:
        root = transform(self.root, name, part, self.resolution.supplied)
        if not isinstance(root, ir.Part):
            raise TypeError("invalid root")
        # Keep authored spellings for both the ordinary and scoped terms.
        return replace(self, root=root)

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
        if self._planned != child._planned:
            raise ir.Unsupported("cannot mix producer slots and source-only fragments")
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
            isinstance(n, ir.Port) and n.hole.name == name
            for n in child.resolution.inputs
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
    return _compile_tree(source, origin, function)


def _compile_tree(
    source: ast.Module | ast.Expression,
    origin: str,
    function: str | None,
    slots: dict[ast.Name | ast.arg, str] | None = None,
) -> Fragment:
    lower = Lower.for_tree(origin, source, slots)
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
        _planned=slots is not None,
    )
