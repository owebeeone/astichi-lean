"""Lower individual Python syntax nodes, retaining unsupported syntax and provenance."""

from __future__ import annotations
import ast
import re
from . import declarations, ir


def marker(expr: ast.AST, name: str) -> str | None:
    match expr:
        case ast.Call(
            func=ast.Name(id=callee), args=[ast.Name(id=key)], keywords=[]
        ) if (callee == name):
            return key
    return None


def key(node: ast.AST) -> ir.Node | None:
    if name := marker(node, "astichi_bind_external"):
        return ir.Port(ir.External(name))
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return ir.Literal(node.value)
    return None


def identifier(name: str) -> str | ir.Port:
    if name.endswith("__astichi_arg__"):
        return ir.Port(ir.Identifier(name.removesuffix("__astichi_arg__")))
    return name


def boundary(n: ast.AST, marker_name: str) -> tuple[str, str | ir.Node] | None:
    """Astichi can substitute a bound marker again at an enclosing insertion."""
    if name := marker(n, marker_name):
        return name, ir.Port(ir.ImportedName(name))
    match n:
        case ast.Call(
            func=ast.Name(id=fn),
            args=[ast.Name(id=name)],
            keywords=[ast.keyword(arg=kind, value=ast.Constant(value=True))],
        ) if fn == marker_name and kind in ("outer_bind", "bound"):
            ref = identifier(name)
            if isinstance(ref, str):
                return name, ir.OuterName(ref)
            return name, ref
    return None


def transparent(n: ast.expr) -> bool:
    match n:
        case ast.Call(
            func=ast.Attribute(attr="astichi_ref") | ast.Name(id="astichi_pass")
        ):
            return True
    return False


class Lower:
    def __init__(
        self,
        origin: str,
        class_inputs: dict[str, ast.Expr],
        outside: set[ast.AST],
        slots: dict[ast.Name | ast.arg, str],
    ):
        self.origin = origin
        self.class_inputs = class_inputs
        self.outside = outside
        self.slots = slots
        self.vararg = None

    @classmethod
    def for_tree(
        cls,
        origin: str,
        source: ast.AST,
        slots: dict[ast.Name | ast.arg, str] | None = None,
    ) -> Lower:
        if slots is not None:
            return cls(origin, {}, set(), slots)
        # A class import may rename ordinary occurrences across the entire
        # piece, even outside the selected function. The binding snapshot
        # has the actual choices. Do not emit the original spelling here.
        class_inputs = {
            entry[0]: stmt
            for node in ast.walk(source)
            if isinstance(node, ast.ClassDef)
            for stmt in node.body
            if isinstance(stmt, ast.Expr)
            and (entry := boundary(stmt.value, "astichi_import"))
        }
        # A direct definition import is substituted across the entire
        # Astichi piece. A sibling's body projection has no way to supply
        # that import. Retain this fact even when selecting just one body.
        inside: dict[str, set[ast.AST]] = {}
        for fn in ast.walk(source):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if fn.name in {"astichi_params", "astichi_elif"}:
                continue
            for stmt in fn.body:
                if isinstance(stmt, ast.Expr) and (
                    name := marker(stmt.value, "astichi_import")
                ):
                    inside.setdefault(name, set()).update(ast.walk(fn))
        outside = set()
        if inside:
            for node in ast.walk(source):
                if isinstance(node, (ast.Name, ast.arg)):
                    name = node.id if isinstance(node, ast.Name) else node.arg
                    if name in inside and node not in inside[name]:
                        outside.add(node)
        return cls(origin, class_inputs, outside, slots or {})

    def nested(self, name: str) -> Lower:
        return type(self)(
            self.origin + "." + name, self.class_inputs, self.outside, self.slots
        )

    def local(self, node: ast.Name | ast.arg) -> str | ir.Node:
        if node in self.slots:
            slot = self.slots[node]
            return ir.Port(ir.Identifier(slot))
        name = node.id if isinstance(node, ast.Name) else node.arg
        if node in self.outside:
            return self.unknown(
                node, f"sibling import {name!r} requires a binding snapshot"
            )
        if name in self.class_inputs:
            return self.unknown(
                self.class_inputs[name],
                f"class import {name!r} requires a binding snapshot",
            )
        return identifier(name)

    def fragment(
        self, nodes: list[ast.stmt], *, local_scope: bool = False, carrier: bool = False
    ) -> ir.Node:
        """An argument carrier is a fragment shape, never an executable call."""
        match nodes:
            case [
                ast.Expr(value=ast.Call(func=ast.Name(id="astichi_funcargs")) as call)
            ]:
                return self.payload(call)

        statements = []
        for node in nodes:
            if isinstance(node, ast.Expr) and (
                entry := boundary(node.value, "astichi_import")
            ):
                statements.append(
                    ir.ImportName(
                        *entry,
                        getattr(node, "lineno", 1),
                        getattr(node, "col_offset", 0) + 1,
                        shell=not local_scope,
                        carrier=carrier,
                    )
                )
            elif isinstance(node, ast.Expr) and (
                name := marker(node.value, "astichi_export")
            ):
                statements.append(ir.ExportName(name))
            else:
                statements.append(self.statement(node))
        return ir.Block(tuple(statements))

    def unknown(self, node: ast.AST, reason: str = "") -> ir.Unknown:
        return ir.Unknown(
            ir.Issue(
                self.origin,
                getattr(node, "lineno", 1),
                getattr(node, "col_offset", 0) + 1,
                reason or f"unsupported {type(node).__name__}",
            )
        )

    def block(self, nodes: list[ast.stmt]) -> ir.Block:
        return ir.Block(tuple(self.statement(n) for n in nodes))

    def target(self, n: ast.expr) -> ir.Node:
        if isinstance(n, (ast.Name, ast.Attribute, ast.Subscript)):
            result = self.expr(n)
            if isinstance(result, (ir.Local, ir.Access, ir.Index)):
                return result
        return self.unknown(n, "unsupported assignment target")

    def statement(self, n: ast.stmt) -> ir.Node:
        match n:
            case ast.Import() | ast.ImportFrom():
                return declarations.imports(self, n)
            case ast.FunctionDef() | ast.ClassDef():
                return declarations.declaration(self, n)
            case ast.Delete(targets=[ast.Name() as x]):
                return ir.Delete(self.local(x))
            case ast.Try(
                body=b,
                handlers=[
                    ast.ExceptHandler(
                        type=ast.Name(id="BaseException") as filter_name, name=x, body=h
                    )
                ],
                orelse=[],
                finalbody=[],
            ):
                if filter_name in self.outside or "BaseException" in self.class_inputs:
                    return self.unknown(
                        filter_name, "exception filter requires a binding snapshot"
                    )
                # ExceptHandler.name is a literal string. Astichi visits the
                # Name nodes in the handler, but never rewrites this alias.
                return ir.Handler(
                    self.block(b),
                    x,
                    self.block(h),
                    getattr(n, "lineno", 1),
                    getattr(n, "col_offset", 0) + 1,
                )
            case ast.With(
                items=[ast.withitem(context_expr=c, optional_vars=None)], body=b
            ):
                return ir.Context(self.expr(c), self.block(b))
            case ast.Pass():
                return ir.Block(())
            case ast.Break():
                return ir.Break()
            case ast.Continue():
                return ir.Continue()
            case ast.Expr(value=v):
                if (
                    isinstance(v, ast.Call)
                    and isinstance(v.func, ast.Name)
                    and v.func.id == "astichi_pyimport"
                ):
                    return declarations.imports(self, v)
                if h := marker(v, "astichi_hole"):
                    return ir.Port(ir.BlockHole(h))
                if boundary(v, "astichi_pass") or (
                    isinstance(v, ast.Attribute)
                    and v.attr in ("_", "astichi_v")
                    and boundary(v.value, "astichi_pass")
                ):
                    return self.unknown(v, "astichi_pass requires a value context")
                return ir.Discard(self.expr(v))
            case ast.With(
                items=[
                    ast.withitem(
                        context_expr=c, optional_vars=ast.Name(id="astichi_fallback")
                    )
                ],
                body=b,
            ):
                if h := marker(c, "astichi_hole"):
                    return ir.Port(ir.BlockHole(h), self.block(b))
            case ast.Assign(targets=[lhs], value=v):
                return ir.Assign(self.target(lhs), self.expr(v))
            case ast.AugAssign(target=ast.Name() as x, op=op, value=v) if isinstance(
                op, (ast.Add, ast.Sub, ast.Mult)
            ):
                return ir.Assign(
                    ir.Local(self.local(x)),
                    ir.Binary(
                        "I" + type(op).__name__, ir.Local(self.local(x)), self.expr(v)
                    ),
                )
            case ast.Return(value=v):
                return ir.Return(ir.Literal(None) if v is None else self.expr(v))
            case ast.Raise(exc=ast.expr() as v, cause=None):
                return ir.Raise(self.expr(v))
            case ast.If(test=t, body=y, orelse=z):
                if h := marker(t, "astichi_elif"):
                    if not all(isinstance(s, ast.Pass) for s in y):
                        return self.unknown(n, "non-empty clause target")
                    return ir.Alternatives(ir.Port(ir.ClauseHole(h)), self.block(z))
                return ir.Conditional(self.expr(t), self.block(y), self.block(z))
            case ast.For(
                target=ast.Tuple(elts=names), iter=source, body=b, orelse=e
            ) if all(isinstance(x, ast.Name) for x in names):
                return ir.UnpackLoop(
                    tuple(self.local(x) for x in names),
                    self.expr(source),
                    self.block(b),
                    self.block(e),
                )
            case ast.For(target=ast.Name() as x, iter=source, body=b, orelse=e):
                return ir.Loop(
                    self.local(x), self.expr(source), self.block(b), self.block(e)
                )
            case ast.While(test=t, body=b, orelse=e):
                return ir.While(self.expr(t), self.block(b), self.block(e))
        return self.unknown(n)

    def expr(self, n: ast.expr) -> ir.Node:
        match n:
            case ast.Slice(lower=a, upper=b, step=c):
                return ir.Slice(
                    *(
                        self.expr(x) if x is not None else ir.Literal(None)
                        for x in (a, b, c)
                    )
                )
            case ast.JoinedStr(values=items):
                return ir.Collection("text", tuple(map(self.expr, items)))
            case ast.FormattedValue(value=v, conversion=c, format_spec=None) if c in (
                -1,
                114,
                115,
            ):
                return ir.Format(self.expr(v), "" if c == -1 else chr(c))
            case ast.Lambda(args=args, body=b):
                inner = self.nested("<lambda>")
                return ir.Lambda(
                    declarations.parameters(self, args),
                    inner.expr(b),
                    declarations.scope_facts(n),
                )
            case ast.Tuple(elts=items) | ast.List(elts=items) if isinstance(
                n, ast.Tuple
            ) or any(isinstance(x, ast.Starred) for x in items):
                parts = []
                for x in items:
                    if isinstance(x, ast.Starred):
                        h = marker(x.value, "astichi_hole")
                        parts.append(
                            ir.Port(ir.ElementHole(h))
                            if h
                            else ir.Spread(self.expr(x.value))
                        )
                    else:
                        parts.append(self.expr(x))
                return ir.Collection(
                    "tuple" if isinstance(n, ast.Tuple) else "items", tuple(parts)
                )
            case ast.Dict(keys=ks, values=vs) if None not in ks:
                return ir.Collection(
                    "map",
                    tuple(ir.Pair(self.expr(k), self.expr(v)) for k, v in zip(ks, vs)),
                )
            case ast.Set(elts=items):
                return ir.Collection("set", tuple(map(self.expr, items)))
            case ast.DictComp() | ast.GeneratorExp():
                if len(n.generators) != 1 or n.generators[0].is_async:
                    return self.unknown(n, "complex comprehension")
                gen = n.generators[0]
                targets = (
                    gen.target.elts
                    if isinstance(gen.target, ast.Tuple)
                    else [gen.target]
                )
                if not all(
                    isinstance(x, ast.Name) and isinstance(identifier(x.id), str)
                    for x in targets
                ):
                    return self.unknown(n, "unsupported comprehension target")
                names = tuple(self.local(x) for x in targets)
                mapping = isinstance(n, ast.DictComp)
                value = (
                    ir.Pair(self.expr(n.key), self.expr(n.value))
                    if mapping
                    else self.expr(n.elt)
                )
                return ir.Comprehension(
                    "map" if mapping else "generator",
                    isinstance(gen.target, ast.Tuple),
                    names,
                    self.expr(gen.iter),
                    tuple(map(self.expr, gen.ifs)),
                    value,
                )
            case ast.Constant(value=v) if type(v) in (str, int, bool, type(None)):
                return ir.Literal(v)
            case ast.Name(id=name):
                return ir.Local(self.local(n))
            case ast.Attribute(value=obj, attr="_" | "astichi_v") if transparent(obj):
                return self.expr(obj)
            case ast.Attribute(value=obj, attr=name):
                return ir.Access(self.expr(obj), ir.Literal(name))
            case ast.Subscript(value=obj, slice=k):
                return ir.Index(self.expr(obj), self.expr(k))
            case ast.List(elts=items):
                return ir.Items(tuple(map(self.expr, items)))
            case ast.ListComp(
                elt=elt,
                generators=[
                    ast.comprehension(
                        target=ast.Name(id=name), iter=source, ifs=checks, is_async=0
                    )
                ],
            ):
                if not isinstance(identifier(name), str):
                    return self.unknown(n, "parameterized comprehension target")
                return ir.Collect(
                    self.local(n.generators[0].target),
                    self.expr(source),
                    tuple(map(self.expr, checks)),
                    self.expr(elt),
                )
            case ast.UnaryOp(op=ast.Not(), operand=v):
                return ir.Negate(self.expr(v))
            case ast.UnaryOp(op=ast.USub(), operand=ast.Constant(value=value)) if (
                type(value) is int
            ):
                return ir.Literal(-value)
            case ast.Compare(left=a, ops=[op], comparators=[b]) | ast.BinOp(
                left=a, op=op, right=b
            ):
                if isinstance(
                    op,
                    (
                        ast.Eq,
                        ast.NotEq,
                        ast.Lt,
                        ast.LtE,
                        ast.Gt,
                        ast.GtE,
                        ast.Is,
                        ast.IsNot,
                        ast.In,
                        ast.NotIn,
                        ast.Add,
                        ast.Sub,
                        ast.Mult,
                    ),
                ):
                    return ir.Binary(type(op).__name__, self.expr(a), self.expr(b))
            case ast.BoolOp(op=op, values=values):
                combine = ir.LogicalAnd if isinstance(op, ast.And) else ir.LogicalOr
                out = self.expr(values[-1])
                for v in reversed(values[:-1]):
                    out = combine(self.expr(v), out)
                return out
            case ast.IfExp(test=t, body=a, orelse=b):
                return ir.Conditional(self.expr(t), self.expr(a), self.expr(b))
            case ast.Call():
                return self.call(n)
        return self.unknown(n)

    def payload(self, call: ast.Call) -> ir.Node:
        imports = []
        # Directive keywords belong to the payload scope and must never
        # become arguments of the runtime call.
        for kw in call.keywords:
            if kw.arg == "_":
                return self.unknown(kw, "reserved payload keyword _")
            if not re.fullmatch(r"__astichi_ph_[0-9]+__", kw.arg or ""):
                continue
            entry = boundary(kw.value, "astichi_import")
            if entry is None:
                return self.unknown(kw, "unsupported payload directive")
            imports.append(
                ir.ImportName(
                    *entry,
                    getattr(kw, "lineno", 1),
                    getattr(kw, "col_offset", 0) + 1,
                    carrier=True,
                )
            )
        args = self.arguments(call, payload=True)
        return ir.Arguments(args.positional, args.keywords, tuple(imports))

    def arguments(self, n: ast.Call, *, payload: bool = False) -> ir.Arguments:
        positional = []
        keywords = []
        for arg in n.args:
            if isinstance(arg, ast.Starred):
                if name := marker(arg.value, "astichi_hole"):
                    positional.append(ir.Port(ir.PositionalHole(name)))
                elif isinstance(arg.value, ast.Name) and arg.value.id == self.vararg:
                    positional.append(ir.Spread(self.expr(arg.value)))
                else:
                    positional.append(
                        self.unknown(arg, "unsupported positional expansion")
                    )
            elif not payload and (name := marker(arg, "astichi_hole")):
                positional.append(ir.Port(ir.ArgumentsHole(name)))
            else:
                positional.append(self.expr(arg))
        for kw in n.keywords:
            if payload and re.fullmatch(r"__astichi_ph_[0-9]+__", kw.arg or ""):
                continue
            if kw.arg is None:
                if name := marker(kw.value, "astichi_hole"):
                    keywords.append(ir.Port(ir.KeywordHole(name)))
                else:
                    keywords.append(self.unknown(kw, "unsupported keyword expansion"))
            else:
                keywords.append(ir.Keyword(identifier(kw.arg), self.expr(kw.value)))
        return ir.Arguments(tuple(positional), tuple(keywords))

    def call(self, n: ast.Call) -> ir.Node:
        if h := marker(n, "astichi_hole"):
            return ir.Port(ir.ExpressionHole(h))
        if h := marker(n, "astichi_bind_external"):
            return ir.Port(ir.External(h))
        if entry := boundary(n, "astichi_pass"):
            return ir.Local(entry[1])
        match n:
            case ast.Call(
                func=ast.Attribute(value=obj, attr="astichi_ref"),
                args=[arg],
                keywords=[],
            ):
                if prop := key(arg):
                    return ir.Access(self.expr(obj), prop)
                return self.unknown(n, "unsupported attribute binding")
            case ast.Call(
                func=ast.Attribute(value=obj, attr="astichi_ref"),
                args=[],
                keywords=[ast.keyword(arg="external", value=ast.Name(id=x))],
            ):
                return ir.Access(self.expr(obj), ir.Port(ir.External(x)))
        if (
            isinstance(n.func, ast.Name)
            and n.func.id.startswith("astichi_")
            or isinstance(n.func, ast.Attribute)
            and n.func.attr.startswith("astichi_")
        ):
            return self.unknown(n, "unsupported Astichi marker")
        return ir.Invoke(
            self.expr(n.func),
            self.arguments(n),
            getattr(n, "lineno", 1),
            getattr(n, "col_offset", 0) + 1,
        )
