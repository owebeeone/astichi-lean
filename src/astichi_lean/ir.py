"""Immutable operation tree. No dependency on Astichi, a compiler or a prover."""

from __future__ import annotations
from dataclasses import dataclass


class Unsupported(ValueError):
    """The fragment is inspectable but lacks a supported executable interpretation."""


@dataclass(frozen=True, slots=True)
class Issue:
    origin: str
    line: int
    column: int
    reason: str
    path: tuple[str, ...] = ()

    def __str__(self) -> str:
        place = " / ".join((*self.path, self.origin))
        return f"{place}:{self.line}:{self.column}: {self.reason}"


@dataclass(frozen=True, slots=True)
class Hole:
    name: str


class BlockHole(Hole):
    __slots__ = ()


class ExpressionHole(Hole):
    __slots__ = ()


class External(Hole):
    __slots__ = ()


class Identifier(Hole):
    __slots__ = ()


class ImportedName(Identifier):
    __slots__ = ()


class ArgumentsHole(Hole):
    """A plain call-position port accepts positional and named arguments."""

    __slots__ = ()


class PositionalHole(ArgumentsHole):
    __slots__ = ()


class KeywordHole(ArgumentsHole):
    __slots__ = ()


class Node:
    __slots__ = ()


@dataclass(frozen=True, slots=True)
class Unknown(Node):
    issue: Issue


@dataclass(frozen=True, slots=True)
class Literal(Node):
    value: int | bool | str | None


@dataclass(frozen=True, slots=True)
class BoundName(Node):
    name: str


@dataclass(frozen=True, slots=True)
class OuterName(Node):
    name: str


@dataclass(frozen=True, slots=True)
class Local(Node):
    name: str | Node


@dataclass(frozen=True, slots=True)
class ImportName(Node):
    source: str
    name: str | Node
    line: int
    column: int
    shell: bool = True
    carrier: bool = False


@dataclass(frozen=True, slots=True)
class ExportName(Node):
    name: str


@dataclass(frozen=True, slots=True)
class Access(Node):
    receiver: Node
    key: Node


@dataclass(frozen=True, slots=True)
class Index(Node):
    receiver: Node
    key: Node


@dataclass(frozen=True, slots=True)
class Keyword(Node):
    name: str | Node
    value: Node


@dataclass(frozen=True, slots=True)
class Arguments(Node):
    positional: tuple[Node, ...]
    keywords: tuple[Node, ...]
    imports: tuple[ImportName, ...] = ()


@dataclass(frozen=True, slots=True)
class Invoke(Node):
    callee: Node
    arguments: Arguments
    line: int = 1
    column: int = 1


@dataclass(frozen=True, slots=True)
class Items(Node):
    elements: tuple[Node, ...]


@dataclass(frozen=True, slots=True)
class Binary(Node):
    operator: str
    left: Node
    right: Node


@dataclass(frozen=True, slots=True)
class LogicalAnd(Node):
    left: Node
    right: Node


@dataclass(frozen=True, slots=True)
class LogicalOr(Node):
    left: Node
    right: Node


@dataclass(frozen=True, slots=True)
class Negate(Node):
    argument: Node


@dataclass(frozen=True, slots=True)
class Conditional(Node):
    condition: Node
    yes: Node
    no: Node


@dataclass(frozen=True, slots=True)
class Sorted(Node):
    rows: Node
    attribute: str | Port


@dataclass(frozen=True, slots=True)
class OpaqueSort(Node):
    call: Invoke


@dataclass(frozen=True, slots=True)
class NameCase(Node):
    name: str | Node
    spelling: str | Node
    yes: Node
    no: Node


@dataclass(frozen=True, slots=True)
class ShellName(Node):
    name: str


@dataclass(frozen=True, slots=True)
class Assign(Node):
    target: Node
    value: Node


@dataclass(frozen=True, slots=True)
class Discard(Node):
    expression: Node


@dataclass(frozen=True, slots=True)
class Return(Node):
    expression: Node


@dataclass(frozen=True, slots=True)
class Raise(Node):
    expression: Node


@dataclass(frozen=True, slots=True)
class Binding(Node):
    """One lexical binding relative to the suite, before final spelling.

    Owner paths distinguish insertions, including repeated copies of the
    same fragment. A supplied occurrence follows the named boundary instead
    of declaring a local in the writer's part.
    """

    owner: tuple[str, ...]
    name: str | Node
    supplier: str | None = None


@dataclass(frozen=True, slots=True)
class ScopeFacts(Node):
    """Authored Python binders and source location, before assembly."""

    names: tuple[str | Node, ...]
    line: int
    column: int
    captures: tuple[str, ...] = ()
    parameters: tuple[str | Node, ...] = ()
    reads: tuple[Binding, ...] = ()
    writes: tuple[Binding, ...] = ()
    # A projected suite can still receive new statements. Recheck those
    # in its owning definition, with that definition's import boundary.
    scan: bool = False
    owner: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Block(Node):
    statements: tuple[Node, ...]
    scope: ScopeFacts | None = None


@dataclass(frozen=True, slots=True)
class Loop(Node):
    name: str | Node
    source: Node
    body: Node
    otherwise: Node


@dataclass(frozen=True, slots=True)
class Break(Node):
    pass


@dataclass(frozen=True, slots=True)
class Continue(Node):
    pass


@dataclass(frozen=True, slots=True)
class While(Node):
    test: Node
    body: Node
    otherwise: Node


@dataclass(frozen=True, slots=True)
class Collect(Node):
    name: str | Node
    source: Node
    filters: tuple[Node, ...]
    value: Node


@dataclass(frozen=True, slots=True)
class Frame(Node):
    """A projection's enclosing statement shell, without executable code."""

    declarations: tuple[ImportName | ExportName, ...]
    checks: tuple[ScopeFacts, ...] = ()


@dataclass(frozen=True, slots=True)
class Part(Node):
    origin: str
    syntax: str
    body: Node
    order: int = 0
    via: str | None = None
    enclosing: tuple[Frame, ...] = ()
    inherited: tuple[ScopeFacts, ...] = ()
    # An explicit pass stays distinct from a local identifier slot after binding.
    via_import: bool = False


@dataclass(frozen=True, slots=True)
class Port(Node):
    hole: Hole
    fallback: Block | None = None
    inserted: tuple[Part, ...] = ()


class ParameterHole(Hole):
    __slots__ = ()


class ClauseHole(Hole):
    __slots__ = ()


class ElementHole(Hole):
    __slots__ = ()


VARIADIC = (BlockHole, ArgumentsHole, ParameterHole, ClauseHole, ElementHole)


@dataclass(frozen=True, slots=True)
class Parameter(Node):
    kind: str
    name: str | Node
    default: Node | None


@dataclass(frozen=True, slots=True)
class Parameters(Node):
    entries: tuple[Node, ...]


@dataclass(frozen=True, slots=True)
class Clause(Node):
    branch: Block


@dataclass(frozen=True, slots=True)
class Alternatives(Node):
    clauses: Port
    otherwise: Block


@dataclass(frozen=True, slots=True)
class Function(Node):
    name: str | Node
    parameters: Parameters
    body: Block
    captures: tuple[str, ...]
    decorators: tuple[Node, ...]
    scope: ScopeFacts | None = None


@dataclass(frozen=True, slots=True)
class Lambda(Node):
    parameters: Parameters
    body: Node
    scope: ScopeFacts | None = None


@dataclass(frozen=True, slots=True)
class Class(Node):
    name: str | Node
    bases: tuple[Node, ...]
    body: Block
    decorators: tuple[Node, ...]
    scope: ScopeFacts | None = None


@dataclass(frozen=True, slots=True)
class Import(Node):
    module: str
    member: str
    alias: str


@dataclass(frozen=True, slots=True)
class Delete(Node):
    name: str | Node


@dataclass(frozen=True, slots=True)
class Handler(Node):
    body: Block
    name: str | None
    handler: Block
    line: int = 1
    column: int = 1


@dataclass(frozen=True, slots=True)
class Context(Node):
    manager: Node
    body: Block


@dataclass(frozen=True, slots=True)
class UnpackLoop(Node):
    names: tuple[str | Node, ...]
    source: Node
    body: Block
    otherwise: Block


@dataclass(frozen=True, slots=True)
class Spread(Node):
    value: Node


@dataclass(frozen=True, slots=True)
class Collection(Node):
    kind: str
    entries: tuple[Node, ...]


@dataclass(frozen=True, slots=True)
class Pair(Node):
    key: Node
    value: Node


@dataclass(frozen=True, slots=True)
class Comprehension(Node):
    kind: str
    unpack: bool
    names: tuple[str | Node, ...]
    source: Node
    filters: tuple[Node, ...]
    value: Node


@dataclass(frozen=True, slots=True)
class Slice(Node):
    lower: Node
    upper: Node
    step: Node


@dataclass(frozen=True, slots=True)
class Format(Node):
    value: Node
    conversion: str
