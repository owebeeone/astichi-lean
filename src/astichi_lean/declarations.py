"""Statement scopes, signatures, and declaration-shaped Astichi contributions."""

from __future__ import annotations

import ast
from typing import TYPE_CHECKING

from . import ir

if TYPE_CHECKING:
    from .lower import Lower


class LocalNames(ast.NodeVisitor):
    """Bindings belonging to this definition, excluding child scopes."""

    def __init__(self):
        self.names = set()

    def visit_Name(self, node):
        if isinstance(node.ctx, (ast.Store, ast.Del)):
            self.names.add(node.id)

    def visit_arg(self, node):
        self.names.add(node.arg)

    def visit_alias(self, node):
        self.names.add(node.asname or node.name.split(".")[0])

    def visit_ExceptHandler(self, node):
        if node.name:
            self.names.add(node.name)
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        self.names.add(node.name)

    visit_ClassDef = visit_FunctionDef

    def visit_Lambda(self, node):
        pass

    visit_DictComp = visit_ListComp = visit_GeneratorExp = visit_SetComp = visit_Lambda


def child_scope(
    lower: Lower, name: str, args: ast.arguments | None, body: list[ast.stmt]
):
    from .lower import boundary

    child = type(lower)(lower.origin + "." + name)
    if lower.imports:
        bound = LocalNames()
        if args is not None:
            bound.visit(args)
        for line in body:
            bound.visit(line)
            if isinstance(line, ast.Expr) and (
                entry := boundary(line.value, "astichi_import")
            ):
                bound.names.add(entry[0])
        # Only free references are safe to forward from a source snapshot.
        # Collision handling needs the client's final hygienic names.
        if bound.names.intersection(lower.imports):
            return None
        child.imports = lower.imports.copy()
        child.carrier = lower.carrier
    return child


def project_body(lower: Lower, nodes: list[ast.stmt], fn: ast.FunctionDef) -> ir.Node:
    """Keep shell declarations when selecting a single function body."""
    from .lower import boundary, marker

    if fn.name == "astichi_elif":
        return lower.fragment(fn.body, carrier=True)
    shell = lower.fragment(
        [
            n
            for n in nodes
            if isinstance(n, ast.Expr)
            and (
                boundary(n.value, "astichi_import") or marker(n.value, "astichi_export")
            )
        ]
    )
    if not isinstance(shell, ir.Block):
        return shell
    inner = child_scope(lower, fn.name, fn.args, fn.body)
    if inner is None:
        return lower.unknown(fn, "shadowed boundary name")
    body = inner.fragment(fn.body, local_scope=True)
    if isinstance(body, ir.Block):
        return ir.Block((*shell.statements, *body.statements))
    return body


def parameters(
    lower: Lower, args: ast.arguments, *, scope: Lower | None = None
) -> ir.Parameters:
    entries = []
    positional = [*args.posonlyargs, *args.args]
    defaults = [None] * (len(positional) - len(args.defaults)) + args.defaults

    def add(a: ast.arg, kind: str, default: ast.expr | None = None):
        suffix = "__astichi_param_hole__"
        if a.annotation or a.type_comment:
            entries.append(lower.unknown(a, "parameter annotation"))
        elif a.arg.endswith(suffix):
            if kind != "positional" or default is not None:
                entries.append(lower.unknown(a, "invalid parameter hole"))
            else:
                entries.append(ir.Port(ir.ParameterHole(a.arg.removesuffix(suffix))))
        else:
            entries.append(
                ir.Parameter(
                    kind,
                    (scope or lower).local(a.arg),
                    lower.expr(default) if default is not None else None,
                )
            )

    for i, (a, d) in enumerate(zip(positional, defaults)):
        add(a, "only" if i < len(args.posonlyargs) else "positional", d)
    if args.vararg:
        add(args.vararg, "varargs")
    for a, d in zip(args.kwonlyargs, args.kw_defaults):
        add(a, "keyword", d)
    if args.kwarg:
        add(args.kwarg, "kwargs")
    return ir.Parameters(tuple(entries))


def declaration(lower: Lower, n: ast.FunctionDef | ast.ClassDef) -> ir.Node:
    from .lower import identifier

    # Definition names support explicit identifier slots. Unlike Name
    # nodes they are strings and are untouched by shell import renames.
    name = identifier(n.name)
    if n.type_params:
        return lower.unknown(n, "type parameters")
    decorators = tuple(map(lower.expr, n.decorator_list))
    inner = child_scope(
        lower, n.name, n.args if isinstance(n, ast.FunctionDef) else None, n.body
    )
    if inner is None:
        return lower.unknown(n, "shadowed boundary name")
    if isinstance(n, ast.ClassDef):
        if n.keywords:
            return lower.unknown(n, "class keywords")
        return ir.Class(
            name,
            tuple(map(lower.expr, n.bases)),
            inner.fragment(n.body, local_scope=True),
            decorators,
        )
    if n.returns or n.type_comment:
        return lower.unknown(n, "function annotation")
    params = parameters(lower, n.args, scope=inner)
    captures = tuple(
        x for line in n.body if isinstance(line, ast.Nonlocal) for x in line.names
    )
    if set(captures).intersection(inner.imports):
        return lower.unknown(n, "renamed nonlocal capture")
    if n.args.vararg:
        inner.vararg = n.args.vararg.arg
    body = inner.fragment(
        [line for line in n.body if not isinstance(line, ast.Nonlocal)],
        local_scope=True,
    )
    if not isinstance(body, ir.Block):
        return lower.unknown(n, "expected a function block")
    return ir.Function(name, params, body, captures, decorators)


def contribution(lower: Lower, n: ast.FunctionDef) -> ir.Node:
    if n.decorator_list or n.returns or n.type_params:
        return lower.unknown(n, "decorated contribution")
    if n.name == "astichi_params":
        if not all(isinstance(s, ast.Pass) for s in n.body):
            return lower.unknown(n, "expected parameter-only contribution")
        return parameters(lower, n.args)
    if ast.unparse(n.args):
        return lower.unknown(n, "clause with parameters")
    body = lower.fragment(n.body, carrier=True)
    if isinstance(body, ir.Block) and body.statements:
        *prefix, last = body.statements
        if (
            all(isinstance(i, (ir.ImportName, ir.ExportName)) for i in prefix)
            and isinstance(last, ir.Conditional)
            and last.no == ir.Block(())
        ):
            return ir.Clause(body)
    return lower.unknown(n, "expected a single if branch")


def imports(lower: Lower, n: ast.Import | ast.ImportFrom | ast.Call) -> ir.Node:
    if isinstance(n, ast.Call):
        match n:
            case ast.Call(
                args=[],
                keywords=[
                    ast.keyword(arg="module", value=m),
                    ast.keyword(arg="names", value=ast.Tuple(elts=names)),
                ],
            ):
                path = ast.unparse(m)
                if all(s.isidentifier() for s in path.split(".")) and all(
                    isinstance(x, ast.Name) for x in names
                ):
                    return ir.Block(tuple(ir.Import(path, x.id, x.id) for x in names))
        return lower.unknown(n, "unsupported import marker")
    if isinstance(n, ast.ImportFrom):
        if n.level or any(a.name == "*" for a in n.names):
            return lower.unknown(n, "relative or wildcard import")
        if n.module == "__future__" and [a.name for a in n.names] == ["annotations"]:
            return ir.Block(())  # annotated declarations are outside the subset
        if not n.module or n.module == "__future__":
            return lower.unknown(n, "unsupported import")
        return ir.Block(
            tuple(ir.Import(n.module, a.name, a.asname or a.name) for a in n.names)
        )
    if any("." in a.name and not a.asname for a in n.names):
        return lower.unknown(n, "dotted module without an alias")
    return ir.Block(tuple(ir.Import(a.name, "", a.asname or a.name) for a in n.names))


def _entries(params: ir.Parameters):
    for entry in params.entries:
        if isinstance(entry, ir.Parameter):
            yield entry
        elif isinstance(entry, ir.Port):
            for part in entry.inserted:
                yield from _entries(part.body)


def validate_signature(params: ir.Parameters) -> None:
    """Recheck concrete names and parameter order after each binding or splice."""
    order = {"only": 0, "positional": 1, "varargs": 2, "keyword": 3, "kwargs": 4}
    previous = -1
    defaulted = False
    names = set()
    for p in _entries(params):
        key = p.name
        if isinstance(key, ir.Part):
            key = key.body
        if isinstance(key, (ir.BoundName, ir.OuterName)):
            key = key.name
        if key in names:
            raise ValueError(f"duplicate parameter {key!r}")
        names.add(key)
        rank = order[p.kind]
        if rank < previous or rank == previous and p.kind in ("varargs", "kwargs"):
            raise ValueError("invalid parameter order")
        previous = rank
        if rank <= 1:
            if defaulted and p.default is None:
                raise ValueError("required parameter after default")
            defaulted = p.default is not None
