"""Lean backend for the operation tree. Only named definitions are emitted."""

from __future__ import annotations

from dataclasses import dataclass
from importlib.resources import files
import re
from . import ir
from .arguments import lane
from .fragment import Fragment, inline_names, map_children, walk


def prelude() -> str:
    return (
        files(__package__)
        .joinpath("Semantics.lean")
        .read_text(encoding="utf-8")
        .rstrip()
    )


def quote(s: str) -> str:
    def escape(c: str) -> str:
        if c in '"\\':
            return "\\" + c
        if ord(c) < 32 or ord(c) == 127:
            return f"\\x{ord(c):02x}"
        if 0xD800 <= ord(c) <= 0xDFFF:
            raise ir.Unsupported("surrogate code point outside Lean strings")
        return c

    return '"' + "".join(map(escape, s)) + '"'


def port_name(h: ir.Hole) -> str:
    if not h.name.isascii() or not h.name.isidentifier():
        raise ir.Unsupported(f"invalid Lean parameter name {h.name!r}")
    return "port_" + h.name


class RowPort(ir.Port):
    """Emitter-only marker for a computation abstracted over its row machine."""

    __slots__ = ()


@dataclass(frozen=True, slots=True)
class ShellName(ir.Node):
    """An authored name in an independently emitted inline contribution."""

    name: str


def port_value(port: ir.Port) -> str:
    name = port_name(port.hole)
    return f"({name} _m)" if isinstance(port, RowPort) else name


def row_holes(fragment: Fragment) -> set[ir.Hole]:
    return {
        port.hole
        for row, _ in walk(fragment.root)
        if isinstance(row, (ir.Collect, ir.Comprehension))
        for item in (*row.filters, row.value)
        for port, _ in walk(item)
        if isinstance(port, ir.Port)
        and not port.inserted
        and isinstance(port.hole, (ir.ExpressionHole, ir.ElementHole, ir.ArgumentsHole))
    }


def items(entries: tuple[ir.Node, ...]) -> str:
    return "[" + ", ".join(map(term, entries)) + "]"


def name_term(name: str | ir.Node) -> str:
    return quote(name) if isinstance(name, str) else term(name)


def argument_list(args: ir.Arguments, *, keywords: bool) -> str:
    chunks = []
    fixed = []
    for node in lane(args, keywords=keywords):
        if isinstance(node, ir.Port) and isinstance(node.hole, ir.ArgumentsHole):
            if fixed:
                chunks.append(items(tuple(fixed)))
                fixed.clear()
            port = port_value(node)
            if type(node.hole) is ir.ArgumentsHole:
                port += ".keywords" if keywords else ".positional"
            chunks.append(port)
        else:
            fixed.append(node)
    if fixed:
        chunks.append(items(tuple(fixed)))
    return "(" + " ++ ".join(chunks) + ")" if chunks else "[]"


def sequence(entries: tuple[ir.Node, ...]) -> str:
    if not entries:
        return "AstichiLean.skip"
    result = term(entries[-1])
    for statement in reversed(entries[:-1]):
        result = f"(AstichiLean.seq {term(statement)} {result})"
    return result


def literal(v: object) -> str:
    match v:
        case None:
            return "Value.nil"
        case bool():
            return f"(Value.bool {str(v).lower()})"
        case int():
            return f"(Value.int ({v}))"
        case str():
            return f"(Value.text {quote(v)})"
    raise ir.Unsupported("invalid literal")


def strings(names: tuple[str | ir.Node, ...]) -> str:
    return "[" + ", ".join(map(name_term, names)) + "]"


def expanded(entries: tuple[ir.Node, ...]) -> str:
    parts = []
    for entry in entries:
        if isinstance(entry, ir.Spread):
            parts.append(f"(bindE {term(entry.value)} _m.asList)")
        elif isinstance(entry, ir.Port) and type(entry.hole) is ir.ArgumentsHole:
            parts.append(f"(evalAll {port_value(entry)}.positional)")
        elif isinstance(entry, ir.Port) and isinstance(
            entry.hole, (ir.ElementHole, ir.PositionalHole)
        ):
            values = items(entry.inserted) if entry.inserted else port_value(entry)
            parts.append(f"(evalAll {values})")
        else:
            parts.append(f"(bindE {term(entry)} (fun x => pureE [x]))")
    return "(sequenceParts [" + ", ".join(parts) + "])"


def parameter_list(params: ir.Parameters) -> str:
    chunks = []
    for entry in params.entries:
        if isinstance(entry, ir.Port):
            if entry.inserted:
                chunks.extend(map(term, entry.inserted))
            else:
                chunks.append(port_name(entry.hole))
        else:
            chunks.append(f"[{term(entry)}]")
    return "(" + " ++ ".join(chunks) + ")" if chunks else "[]"


def predicate(test: ir.Node) -> str:
    """Evaluate a conditional jump once, independently of operand-returning evaluation."""
    match test:
        case ir.Part(body=b):
            return predicate(b)
        case ir.Port(ir.ExpressionHole()):
            return f"{port_value(test)}.test"
        case ir.LogicalOr(a, b):
            return f"(choose {predicate(a)} (pureE true) {predicate(b)})"
        case ir.LogicalAnd(a, b):
            return f"(choose {predicate(a)} {predicate(b)} (pureE false))"
        case ir.Negate(v):
            return f"(choose {predicate(v)} (pureE false) (pureE true))"
        case ir.Conditional(t, a, b):
            return condition(t, predicate(a), predicate(b))
        case _:
            return f"(bindE {term(test)} _m.truth)"


def condition(test: ir.Node, yes: str, no: str) -> str:
    return f"(choose {predicate(test)} {yes} {no})"


def term(n: ir.Node) -> str:
    match n:
        case ir.Part(body=b):
            return term(b)
        case ir.Block(stmts):
            return sequence(stmts)
        case ir.Port(h, fallback, inserted):
            if inserted:
                return sequence(inserted)
            p = port_value(n)
            if fallback is not None:
                return f"({p}.getD {term(fallback)})"
            if isinstance(h, ir.ExpressionHole):
                return p + ".value"
            if isinstance(h, ir.External):
                return f"(pureE {p})"
            return p
        case ir.Parameters():
            return parameter_list(n)
        case ir.Parameter(kind, k, default):
            d = f"(some {term(default)})" if default is not None else "none"
            return f"(Param.mk {quote(kind)} {name_term(k)} {d})"
        case ir.Function(k, params, b, captures, decorators):
            fn = f"(makeFunction _m {name_term(k)} {term(params)} {strings(captures)} {term(b)})"
            return f"(define _m {name_term(k)} {items(decorators)} {fn})"
        case ir.Lambda(params, b):
            return (
                f'(makeFunction _m "<lambda>" {term(params)} [] {term(ir.Return(b))})'
            )
        case ir.Class(k, bases, b, decorators):
            make = f"(bindE (evalAll {items(bases)}) (fun bs => _m.buildClass {name_term(k)} bs {term(b)}))"
            return f"(define _m {name_term(k)} {items(decorators)} {make})"
        case ir.Import(module, member, k):
            return f"(bindE (_m.loadImport {quote(module)} {quote(member)}) (_m.writeVar {quote(k)}))"
        case ir.Clause(branch):
            guard = branch.statements[-1]
            return f"(fun rest => {condition(guard.condition,term(guard.yes),'rest')})"
        case ir.Alternatives(clauses, otherwise):
            result = term(otherwise)
            if not clauses.inserted:
                return f"({port_name(clauses.hole)} {result})"
            for clause in reversed(clauses.inserted):
                result = f"({term(clause)} {result})"
            return result
        case ir.Delete(k):
            return f"(_m.deleteVar {name_term(k)})"
        case ir.Handler(b, k, h):
            alias = f"(some {name_term(k)})" if k is not None else "none"
            return f"(handleRaised _m {term(b)} {alias} {term(h)})"
        case ir.Context(manager, b):
            return f"(bindE {term(manager)} (fun mgr => _m.context mgr {term(b)}))"
        case ir.UnpackLoop(names, source, b, e):
            return f"(bindE {term(source)} (fun rows => bindE (_m.asList rows) (loopPairs _m {strings(names)} {term(b)} {term(e)})))"
        case ir.Slice(a, b, c):
            return f"(sliceValue _m {term(a)} {term(b)} {term(c)})"
        case ir.Format(v, c):
            return f"(bindE {term(v)} (_m.formatValue {quote(c)}))"
        case ir.Pair(k, v):
            return f"(both (fun a b => pureE (a,b)) {term(k)} {term(v)})"
        case ir.Collection(kind, entries):
            if kind in ("items", "tuple"):
                return f"(bindE {expanded(entries)} (fun xs => pureE (.{kind} xs)))"
            make = {"set": "_m.makeSet", "text": "joinText", "map": "_m.mapping"}[kind]
            return f"(bindE (evalAll {items(entries)}) {make})"
        case ir.Comprehension(kind, unpack, names, source, checks, value):
            projection = f"(bindE {term(value)} (fun v => pureE [v]))"
            for check in reversed(checks):
                projection = condition(check, projection, "(pureE [])")
            if kind == "map":
                return f"(mapComp _m {str(unpack).lower()} {strings(names)} {term(source)} (fun _m => {projection}))"
            return f"(bindE {term(source)} (fun src => _m.generator src (bindRow _m {str(unpack).lower()} {strings(names)} (fun _m => {projection}))))"
        case ir.Literal(v):
            return f"(pureE {literal(v)})"
        case ir.OuterName(k):
            return "_outer_" + k
        case ShellName(k):
            return f"(_names {quote(k)})"
        case ir.BoundName(k):
            return quote(k)
        case ir.ImportName() | ir.ExportName():
            return "AstichiLean.skip"
        case ir.Local(k):
            return f"(_m.readVar {name_term(k)})"
        case ir.Access(a, k):
            return f"(both _m.attr {term(a)} {term(k)})"
        case ir.Index(a, k):
            return f"(both _m.index {term(a)} {term(k)})"
        case ir.Invoke(f, args):
            if any(isinstance(v, ir.Spread) for v in args.positional):
                kw = argument_list(args, keywords=True)
                parts = expanded(tuple(lane(args, keywords=False)))
                return f"(bindE {term(f)} (fun fn => bindE {parts} (fun vs => callArgs _m (pureE fn) (Arguments.mk (vs.map pureE) {kw}))))"
            # Keep positional calls in the original normal form so existing
            # proofs can unfold 'call' without knowing about named arguments.
            if not any(lane(args, keywords=True)):
                return f"(call _m {term(f)} {argument_list(args, keywords=False)})"
            return f"(callArgs _m {term(f)} {term(args)})"
        case ir.Arguments():
            pos = argument_list(n, keywords=False)
            kw = argument_list(n, keywords=True)
            return f"(Arguments.mk {pos} {kw})"
        case ir.Keyword(k, v):
            return f"({name_term(k)}, {term(v)})"
        case ir.Sorted(rows, key, callee, variable) if callee.name != "sorted":
            # A late rename can replace the builtin with an arbitrary callable.
            # Preserve normal evaluation of the callee, arguments and lambda.
            args = rows if isinstance(rows, ir.Arguments) else ir.Arguments((rows,), ())
            params = ir.Parameters((ir.Parameter("positional", variable.name, None),))
            function = ir.Lambda(params, ir.Access(variable, ir.Literal(key)))
            call = ir.Invoke(
                callee,
                ir.Arguments(
                    args.positional,
                    (*args.keywords, ir.Keyword("key", function)),
                    args.imports,
                ),
            )
            if isinstance(callee.name, str):
                return term(call)
            builtin = ir.Sorted(rows, key, ir.Local("sorted"), variable)
            return f'(if {name_term(callee.name)} = "sorted" then {term(builtin)} else {term(call)})'
        case ir.Sorted(ir.Arguments() as args, key) if any(
            isinstance(v, ir.Spread) for v in args.positional
        ):
            parts = expanded(tuple(lane(args, keywords=False)))
            kw = argument_list(args, keywords=True)
            return f"(bindE {parts} (fun vs => sortArguments _m (Arguments.mk (vs.map pureE) {kw}) {quote(key)}))"
        case ir.Sorted(ir.Arguments() as args, key):
            return f"(sortArguments _m {term(args)} {quote(key)})"
        case ir.Sorted(x, key):
            return f"(sortedBy _m {term(x)} {quote(key)})"
        case ir.Items(xs):
            return f"(bindE (evalAll {items(xs)}) (fun vs => pureE (.items vs)))"
        case ir.Binary(op, a, b):
            return f"(both (_m.binary {quote(op)}) {term(a)} {term(b)})"
        case ir.Negate(x):
            return f"(branch _m {term(x)} (pureE (.bool false)) (pureE (.bool true)))"
        case ir.LogicalAnd(a, b):
            return f"(short _m true {term(a)} {term(b)})"
        case ir.LogicalOr(a, b):
            return f"(short _m false {term(a)} {term(b)})"
        case ir.Conditional(test, yes, no):
            return condition(test, term(yes), term(no))
        case ir.Assign(ir.Local(k), rhs):
            return f"(bindE {term(rhs)} (_m.writeVar {name_term(k)}))"
        case ir.Assign(ir.Access(a, k), rhs):
            return f"(assign _m.putAttr {term(a)} {term(k)} {term(rhs)})"
        case ir.Assign(ir.Index(a, k), rhs):
            return f"(assign _m.putIndex {term(a)} {term(k)} {term(rhs)})"
        case ir.Discard(v):
            return f"(bindE {term(v)} (fun _ => AstichiLean.skip))"
        case ir.Return(v):
            return f"(bindE {term(v)} (fun x => stop (.returned x)))"
        case ir.Raise(v):
            return f"(bindE {term(v)} (fun x => stop (.raised x)))"
        case ir.Loop(k, x, b, e):
            return f"(loop _m {name_term(k)} {term(x)} {term(b)} {term(e)})"
        case ir.While(t, b, e):
            return f"(whileLoop {predicate(t)} {term(b)} {term(e)} _m.fuel)"
        case ir.Collect(k, source, checks, value):
            projection = f"(bindE {term(value)} (fun v => pureE [v]))"
            for check in reversed(checks):
                projection = condition(check, projection, "(pureE [])")
            return (
                f"(collect _m {name_term(k)} {term(source)} (fun _m => {projection}))"
            )
        case ir.Break():
            return "(stop .broke)"
        case ir.Continue():
            return "(stop .continued)"
    raise ir.Unsupported(f"no interpretation for {type(n).__name__}")


def definition(fragment: Fragment, name: str) -> str:
    if not re.fullmatch("[a-zA-Z][a-zA-Z0-9_]*", name):
        raise ValueError(f"invalid definition name {name!r}")
    if fragment.issues:
        raise ir.Unsupported("\n".join(map(str, fragment.issues)))
    scoped = row_holes(fragment)

    def row_context(node):
        if isinstance(node, ir.Port) and node.hole in scoped:
            return RowPort(node.hole, node.fallback, node.inserted)
        return map_children(node, row_context)

    # Composition resolves names at their insertion sites. Any remaining
    # OuterName is a parameter, even deep inside an already filled part.
    root = row_context(fragment.root) if scoped else fragment.root
    args = []
    for node, _ in walk(root):
        if isinstance(node, ir.OuterName):
            if not node.name.isascii() or not node.name.isidentifier():
                raise ir.Unsupported("invalid outer parameter")
            arg = f"(_outer_{node.name} : String)"
            if arg not in args:
                args.append(arg)
        if not isinstance(node, ir.Port) or node.inserted:
            continue
        h = node.hole
        if isinstance(h, ir.BlockHole):
            ty = "Option (Block S)" if node.fallback is not None else "Block S"
        elif isinstance(h, ir.KeywordHole):
            ty = "List (String × Expr S)"
        elif isinstance(h, ir.PositionalHole):
            ty = "List (Expr S)"
        elif isinstance(h, ir.ElementHole):
            ty = "List (Expr S)"
        elif isinstance(h, ir.ParameterHole):
            ty = "Parameters S"
        elif isinstance(h, ir.ClauseHole):
            ty = "Clause S"
        elif isinstance(h, ir.ArgumentsHole):
            ty = "Arguments S"
        elif isinstance(h, ir.Identifier):
            ty = "String"
        else:
            ty = "Value" if isinstance(h, ir.External) else "Operand S"
        if h in scoped:
            ty = "Machine S → " + ty
        arg = f"({port_name(h)} : {ty})"
        if arg not in args:
            args.append(arg)
    sig = " ".join(["(_m : Machine S)", *args])
    ty = {
        ir.Arguments: "Arguments",
        ir.Clause: "Clause",
        ir.Parameters: "Parameters",
    }.get(type(fragment.root.body), "Expr" if fragment.expression else "Block")
    # Even an unused import must be supplied when the fragment is closed.
    declarations = "".join(
        f"let _ := {port_name(h)}\n  "
        for h in fragment.holes
        if isinstance(h, ir.ImportedName)
    )
    resolved = inline_names(root)
    value = term(resolved)
    result = f"open AstichiLean in\ndef {name} {{S : Type}} {sig} : {ty} S :=\n  {declarations}{value}"
    if fragment.expression:
        result += f"\n\nopen AstichiLean in\ndef {name}.operand {{S : Type}} {sig} : Operand S :=\n  {declarations}⟨{value}, {predicate(resolved)}⟩"
    if (
        fragment.expression
        or isinstance(root.body, (ir.Arguments, ir.Parameters))
        or any(
            isinstance(d, ir.ImportName) and d.shell and isinstance(d.name, ir.Port)
            for d, _ in walk(root)
        )
    ):
        # An independently emitted inline fragment has no enclosing shell yet.
        # Abstract exactly the same name sites that fill() will instantiate.
        scoped_root = inline_names(root, ShellName)
        scoped_value = term(scoped_root)
        if fragment.expression:
            scoped_value = f"⟨{scoped_value}, {predicate(scoped_root)}⟩"
            ty = "Operand"
        result += (
            f"\n\nopen AstichiLean in\ndef {name}.inScope {{S : Type}} {sig} "
            f"(_names : String → String) : {ty} S :=\n  {declarations}{scoped_value}"
        )
    return result
