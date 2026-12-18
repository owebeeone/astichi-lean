"""Incremental binding and composition. Astichi is a structural client only."""

from __future__ import annotations

import ast
from dataclasses import dataclass, replace
from typing import Protocol

from .bindings import Assembly, Path, Placement, _Assembly, _node
from .evidence import Evidence, Operation, Step, Use
from .fragment import Fragment, _compile_tree
from .selection import check_selection
from .ir import BoundName, Unsupported


class Origin(Protocol):
    @property
    def operation(self) -> int: ...
    @property
    def path(self) -> Path: ...


class Substitution(Protocol):
    @property
    def origin(self) -> Origin: ...
    @property
    def predecessor(self) -> Origin | None: ...
    @property
    def supplier(self) -> int | None: ...
    @property
    def source_name(self) -> str: ...
    @property
    def emitted_name(self) -> str: ...


class Batch(Protocol):
    @property
    def operation(self) -> int: ...
    @property
    def template(self) -> ast.Module: ...
    @property
    def substitutions(self) -> tuple[Substitution, ...]: ...
    @property
    def requests(self) -> tuple[tuple[str, str], ...]: ...


class Identity(Protocol):
    @property
    def path(self) -> Path: ...
    @property
    def origin(self) -> Origin | None: ...
    @property
    def scope_id(self) -> int | None: ...
    @property
    def collision_domain(self) -> int | None: ...
    @property
    def ordinal(self) -> int | None: ...
    @property
    def is_binding(self) -> bool | None: ...


class Input(Identity, Protocol):
    @property
    def name(self) -> str: ...


class Rename(Identity, Protocol):
    @property
    def source_name(self) -> str | None: ...
    @property
    def emitted_name(self) -> str: ...


class Composition(Protocol):
    @property
    def template(self) -> ast.Module: ...
    @property
    def inputs(self) -> tuple[Input, ...]: ...
    @property
    def statements(self) -> tuple[Placement, ...]: ...


@dataclass(frozen=True)
class _Value:
    path: Path
    source_name: str
    emitted_name: str


def _identity(entry: Identity):
    origin = entry.origin
    return (
        entry.path,
        None if origin is None else (origin.operation, origin.path),
        entry.scope_id,
        entry.collision_domain,
        entry.ordinal,
        entry.is_binding,
        getattr(entry, "insertion", ()),
        getattr(entry, "forwarding", ()),
    )


class CompositionObserver:
    """Single-use consumer producing a candidate Assembly for Lean to check."""

    def __init__(self, *, function: str | None = None):
        self._function = function
        self._insertions = []
        self._fallbacks = []
        self._batches: list[dict[Path, BoundName]] = []
        self._operations: list[Operation] = []
        self._layout: _Assembly | None = None
        self._result: Assembly | None = None
        self._sealed = False

    def _start(self, valid: bool, operation: str) -> None:
        if self._sealed or not valid:
            self._sealed = True
            raise Unsupported(f"unexpected or stale {operation}")
        # A failed update must never leave a publishable partial result.
        self._sealed = True

    def insert(self, event) -> None:
        self._start(self._layout is None and not self._fallbacks
                    and event.serial == len(self._insertions), "insertion")
        self._insertions.append(event)
        self._sealed = False

    def select_fallback(self, event) -> None:
        self._start(self._layout is None, "fallback selection")
        self._fallbacks.append(event)
        self._sealed = False

    def bind_identifiers(self, batch: Batch) -> None:
        self._start(
            self._layout is None
            and batch.operation == len(self._batches)
            and bool(batch.substitutions),
            "binding batch",
        )
        pairs = getattr(batch, "requests", ())
        if not pairs or len(dict(pairs)) != len(pairs):
            raise Unsupported("missing or duplicate binding requests")
        requests = dict(pairs)
        terms = {}
        steps = []
        for change in batch.substitutions:
            origin = change.origin
            node = _node(batch.template, origin.path)
            if origin.operation != batch.operation or origin.path in terms:
                raise Unsupported(f"duplicate or stale binding at {origin.path!r}")
            if not isinstance(node, (ast.Name, ast.arg)) or change.source_name != (
                node.id if isinstance(node, ast.Name) else node.arg
            ):
                raise Unsupported(f"binding source differs at {origin.path!r}")
            prior = change.predecessor
            if prior is not None:
                if not 0 <= prior.operation < len(self._batches):
                    raise Unsupported(f"unknown predecessor at {origin.path!r}")
                value = self._batches[prior.operation].get(prior.path)
                if value is None or value.name != change.source_name:
                    raise Unsupported(f"stale predecessor at {origin.path!r}")
            key = change.source_name.removesuffix("__astichi_arg__")
            if (
                requests.get(key) != change.emitted_name
                or not change.emitted_name.isidentifier()
            ):
                raise Unsupported(f"binding changed from request at {origin.path!r}")
            supplier = change.supplier
            if supplier is not None:
                if type(supplier) is not int or not 0 <= supplier < batch.operation:
                    raise Unsupported("unknown binding supplier")
                source = self._operations[supplier]
                if (
                    any(s.supplier is not None for s in source.steps)
                    or dict(source.requests).get(key) != change.emitted_name
                ):
                    raise Unsupported("binding disagrees with supplier")
            elif prior is not None:
                raise Unsupported("missing forwarding supplier")
            steps.append(
                Step(
                    origin.path,
                    change.source_name,
                    change.emitted_name,
                    None if prior is None else (prior.operation, prior.path),
                    supplier,
                )
            )
            # The keys are input occurrences. No replacement can reach
            # another replacement's value, including a simultaneous swap.
            terms[origin.path] = BoundName(change.emitted_name)
        self._batches.append(terms)
        self._operations.append(Operation(tuple(pairs), tuple(steps)))
        self._sealed = False

    def compose(self, composition: Composition) -> None:
        self._start(self._layout is None, "composition")
        values = []
        for entry in composition.inputs:
            name = entry.name
            origin = entry.origin
            if origin is not None:
                if not 0 <= origin.operation < len(self._batches):
                    raise Unsupported(f"unknown binding operation at {entry.path!r}")
                term = self._batches[origin.operation].get(origin.path)
                if term is None or term.name != name:
                    raise Unsupported(
                        f"binding changed before hygiene at {entry.path!r}"
                    )
                name = term.name
            values.append(_Value(entry.path, name, name))
        if tuple(self._insertions) != getattr(composition, "insertions", ()):
            raise Unsupported("inconsistent insertion history")
        if tuple(self._fallbacks) != getattr(composition, "fallbacks", ()):
            raise Unsupported("inconsistent fallback history")
        self._selection, self._routes = check_selection(composition, self._operations)
        self._layout = _Assembly(
            composition.template, composition.statements, tuple(values)
        )
        self._inputs = tuple(map(_identity, composition.inputs))
        # Fill the selected blocks now. Their identifier arguments remain
        # independent until the producer supplies its lexical decisions.
        self._open = self._layout.build(self._function)
        self._sealed = False

    @property
    def open_fragment(self) -> Fragment:
        """The assembled mathematical term before lexical names are applied."""
        if self._layout is None or self._sealed:
            raise Unsupported("no open composition")
        return self._open.filled

    def rename(self, decisions: tuple[Rename, ...]) -> None:
        self._start(self._layout is not None and self._result is None, "rename")
        assert self._layout is not None
        if tuple(map(_identity, decisions)) != self._inputs:
            raise Unsupported("incomplete, duplicate or stale rename evidence")
        uses = []
        for (slot, prior), update in zip(
            self._layout.decisions.items(), decisions, strict=True
        ):
            if prior.emitted_name != update.source_name:
                raise Unsupported(f"rename has stale input at {prior.path!r}")
            origin = update.origin
            uses.append(
                Use(
                    prior.path,
                    None if origin is None else (origin.operation, origin.path),
                    prior.emitted_name,
                    update.emitted_name,
                    getattr(update, "insertion", ()),
                    self._routes[prior.path],
                )
            )
            if prior.emitted_name != update.emitted_name:
                if update.ordinal is None or update.scope_id is None:
                    raise Unsupported(
                        f"rename without lexical ownership at {prior.path!r}"
                    )
                self._layout.decisions[slot] = _Value(
                    prior.path, prior.emitted_name, update.emitted_name
                )
        self._result = replace(
            self._open.bind(self._layout.decisions),
            evidence=Evidence(tuple(self._operations), tuple(uses), self._selection),
        )
        self._sealed = False

    def finish(self, executable: ast.Module) -> Assembly:
        self._start(self._result is not None, "completion")
        assert self._result is not None and self._layout is not None
        self._layout.check(executable)
        reference = _compile_tree(executable, "executable", self._function, slots={})
        if not reference.closed:
            raise Unsupported(
                f"unsupported executable: {reference.issues or reference.holes}"
            )
        return replace(self._result, reference=reference)
