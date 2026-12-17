"""Build open block fragments from one Astichi materialization, without importing it."""

from __future__ import annotations

import ast
from copy import deepcopy
from dataclasses import dataclass
from itertools import groupby
from typing import Protocol

from .fragment import Fragment, compile_fragment
from .ir import Identifier, Unsupported

type Path = tuple[str | int, ...]


class Decision(Protocol):
    @property
    def path(self) -> Path: ...
    @property
    def source_name(self) -> str | None: ...
    @property
    def emitted_name(self) -> str: ...


class Block(Protocol):
    @property
    def occurrence(self) -> int: ...
    @property
    def target(self) -> str: ...


class Placement(Protocol):
    @property
    def path(self) -> Path: ...
    @property
    def blocks(self) -> tuple[Block, ...]: ...


class Snapshot(Protocol):
    """Structural interface. The producer retains responsibility for hygiene."""

    @property
    def tree(self) -> ast.Module: ...
    @property
    def template(self) -> ast.Module: ...
    @property
    def decisions(self) -> tuple[Decision, ...]: ...
    @property
    def statements(self) -> tuple[Placement, ...]: ...


@dataclass(frozen=True, slots=True)
class Assembly:
    """One open definition, its evidence and its ordered block contributions."""

    template: Fragment
    bindings: tuple[tuple[str, Decision], ...]
    children: tuple[tuple[str, Assembly], ...]
    fragment: Fragment
    reference: Fragment

    def definition(self, name: str = "program") -> str:
        """Emit open applications, the bound model and two Lean equality checks."""
        from .lean import quote

        definitions = [
            self.fragment.definition(name),
            self.reference.definition(name + "Actual"),
        ]

        def application(part: Assembly, label: str) -> str:
            definitions.append(part.template.definition(label))
            args = {key: quote(d.emitted_name) for key, d in part.bindings}
            for i, (key, child) in enumerate(part.children):
                args[key] = "(" + application(child, label + "Part" + str(i)) + ")"
            return " ".join([label, "m", *(args[h.name] for h in part.template.holes)])

        term = application(self, name + "Open")
        theorem = "open AstichiLean in\nexample {S : Type} (m : Machine S) : "
        definitions.extend(
            [
                theorem + f"{term} = {name} m := rfl",
                # One inserted block may contribute several adjacent
                # statements. Flattening changes only their grouping.
                theorem + f"""{name} m = {name}Actual m := by
  first
  | rfl
  | have assoc (a b c : Block S) :
        AstichiLean.seq (AstichiLean.seq a b) c =
        AstichiLean.seq a (AstichiLean.seq b c) := by
      funext s
      simp only [AstichiLean.seq, bindE]
      cases h : a s with
      | mk result state => cases result <;> rfl
    simp only [{name}, {name}Actual, assoc]""",
            ]
        )
        return "\n\n".join(definitions)

    def lean(self, name: str = "program") -> str:
        from .lean import prelude

        return prelude() + "\n\n" + self.definition(name) + "\n"


def _node(root: ast.AST, path: Path) -> ast.AST:
    current = root
    for part in path:
        if isinstance(current, ast.AST) and part in current._fields:
            current = getattr(current, part)
        elif (
            isinstance(current, list) and type(part) is int and 0 <= part < len(current)
        ):
            current = current[part]
        else:
            raise Unsupported(f"invalid binding path {path!r}")
    if not isinstance(current, ast.AST):
        raise Unsupported(f"incomplete binding path {path!r}")
    return current


class _Assembly:
    def __init__(self, snapshot: Snapshot):
        # Other structural producers can expose a shared tree. Replaying
        # evidence must never change the reference used for the comparison.
        self.tree = deepcopy(snapshot.template)
        self.routes: dict[ast.stmt, tuple[int, ...]] = {}
        self.slots: dict[ast.Name | ast.arg, str] = {}
        self.decisions: dict[str, Decision] = {}
        origins: dict[int, tuple[tuple[int, ...], str]] = {}
        for placement in snapshot.statements:
            stmt = _node(self.tree, placement.path)
            if not isinstance(stmt, ast.stmt) or stmt in self.routes:
                raise Unsupported(f"invalid statement evidence at {placement.path!r}")
            route: tuple[int, ...] = ()
            for block in placement.blocks:
                number = block.occurrence
                if type(number) is not int or number < 0 or not block.target:
                    raise Unsupported(f"invalid block at {placement.path!r}")
                identity = (route, block.target)
                if origins.setdefault(number, identity) != identity:
                    raise Unsupported(f"inconsistent block identity {number}")
                route = (*route, number)
            self.routes[stmt] = route
        for index, decision in enumerate(snapshot.decisions):
            name = _node(self.tree, decision.path)
            if not isinstance(name, (ast.Name, ast.arg)) or name in self.slots:
                raise Unsupported(f"invalid name evidence at {decision.path!r}")
            raw = name.id if isinstance(name, ast.Name) else name.arg
            if (
                decision.source_name is not None
                and raw != decision.source_name.removesuffix("__astichi_keep__")
            ):
                raise Unsupported(f"stale source name at {decision.path!r}")
            slot = f"binding{index}"
            self.slots[name] = slot
            self.decisions[slot] = decision
        for node in ast.walk(self.tree):
            if isinstance(node, ast.stmt) and node not in self.routes:
                raise Unsupported("missing statement evidence")
            if isinstance(node, (ast.Name, ast.arg)) and node not in self.slots:
                raise Unsupported("missing name evidence")
        # Replay into the unrenamed input. The executable tree is only an
        # independent structural check, never the source of a slot value.
        for node, slot in self.slots.items():
            value = self.decisions[slot].emitted_name
            if isinstance(node, ast.Name):
                node.id = value
            else:
                node.arg = value
        if ast.dump(self.tree) != ast.dump(snapshot.tree):
            raise Unsupported("stale binding evidence or mismatched executable tree")

    def build(self, function: str | None) -> Assembly:
        if function is None:
            return self.block(self.tree, ())
        matches = [
            f
            for f in self.tree.body
            if isinstance(f, ast.FunctionDef) and f.name == function
        ]
        if len(matches) != 1:
            raise ValueError(f"expected exactly one definition of {function!r}")
        fn = matches[0]
        return self.block(
            ast.Module(body=[fn], type_ignores=[]), self.routes[fn], function
        )

    def block(
        self, module: ast.Module, route: tuple[int, ...], function: str | None = None
    ) -> Assembly:
        # The snapshot owns the spelling. Turn reads into explicit inputs,
        # so later composition cannot reinterpret them as implicit captures.
        children = []
        seen: set[int] = set()
        depth = len(route)

        def next_block(stmt: ast.stmt) -> int | None:
            owner = self.routes[stmt]
            if owner[:depth] != route:
                raise Unsupported("inconsistent block ancestry")
            return owner[depth] if len(owner) > depth else None

        def suite(stmts: list[ast.stmt]) -> list[ast.stmt]:
            result = []
            for number, group in groupby(stmts, next_block):
                if number is None:
                    result.extend(visit(s) for s in group)
                else:
                    if number in seen:
                        raise Unsupported(f"discontinuous insertion {number}")
                    seen.add(number)
                    name = f"block{number}"
                    part = ast.Module(body=list(group), type_ignores=[])
                    children.append((name, self.block(part, (*route, number))))
                    result.append(
                        ast.Expr(
                            value=ast.Call(
                                func=ast.Name(id="astichi_hole", ctx=ast.Load()),
                                args=[ast.Name(id=name, ctx=ast.Load())],
                                keywords=[],
                            )
                        )
                    )
            return result

        def visit(node: ast.AST) -> ast.AST:
            if isinstance(node, ast.Name):
                slot = self.slots[node]
                if isinstance(node.ctx, ast.Load):
                    return ast.copy_location(
                        ast.Call(
                            func=ast.Name(id="astichi_pass", ctx=ast.Load()),
                            args=[ast.Name(id=slot, ctx=ast.Load())],
                            keywords=[],
                        ),
                        node,
                    )
                node.id = slot + "__astichi_arg__"
            elif isinstance(node, ast.arg):
                node.arg = self.slots[node] + "__astichi_arg__"
            for key, value in ast.iter_fields(node):
                if isinstance(value, ast.AST):
                    setattr(node, key, visit(value))
                elif isinstance(value, list):
                    if value and all(isinstance(s, ast.stmt) for s in value):
                        setattr(node, key, suite(value))
                    else:
                        setattr(
                            node,
                            key,
                            [visit(n) if isinstance(n, ast.AST) else n for n in value],
                        )
            return node

        origin = "snapshot" + "".join(f".block{i}" for i in route)
        # Compile the already checked tree before replacing any occurrences.
        # This second lowering has no synthetic identifiers or block markers.
        reference = compile_fragment(module, function=function, origin=origin)
        if reference.issues or not reference.closed:
            raise Unsupported(
                f"unsupported executable at {origin}: {reference.issues or reference.holes}"
            )
        visit(module)
        template = compile_fragment(module, function=function, origin=origin)
        bindings = tuple(
            (h.name, self.decisions[h.name])
            for h in template.holes
            if isinstance(h, Identifier) and h.name in self.decisions
        )
        fragment = template.bind_identifier(
            **{name: binding.emitted_name for name, binding in bindings}
        )
        for key, child in children:
            fragment = fragment.fill(key, child.fragment)
        if fragment.issues:
            raise Unsupported("\n".join(map(str, fragment.issues)))
        if fragment.holes:
            raise Unsupported(f"unaccounted inputs at {origin}: {fragment.holes}")
        return Assembly(template, bindings, tuple(children), fragment, reference)


def compile_bindings(snapshot: Snapshot, *, function: str | None = None) -> Assembly:
    """Consume a fresh Astichi binding snapshot, keeping each block open and bound."""
    return _Assembly(snapshot).build(function)
