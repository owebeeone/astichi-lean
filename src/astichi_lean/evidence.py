"""Emit a finite Lean replay of the producer's selected identifier paths."""

from __future__ import annotations

from dataclasses import dataclass
import json

from .lean import quote
from .selection import Decision, Placement, Selection

type Path = tuple[str | int, ...]
type OriginKey = tuple[int, Path]


def _path(path: Path) -> str:
    return quote(json.dumps(path, separators=(",", ":")))


@dataclass(frozen=True, slots=True)
class Step:
    path: Path
    source: str
    target: str
    prior: OriginKey | None
    supplier: int | None


@dataclass(frozen=True, slots=True)
class Operation:
    requests: tuple[tuple[str, str], ...]
    steps: tuple[Step, ...]


@dataclass(frozen=True, slots=True)
class Use:
    path: Path
    origin: OriginKey | None
    before: str
    after: str
    insertion: Placement = ()
    decisions: tuple[Decision, ...] = ()


@dataclass(frozen=True, slots=True)
class Evidence:
    operations: tuple[Operation, ...]
    uses: tuple[Use, ...]
    selection: Selection = Selection()

    def emit(self, label: str, definitions: list[str]) -> dict[Path, str]:
        """Derive the open arguments from requests and actual lexical decisions.

        Python supplies the selected paths and owner IDs. Lean checks the
        equations at those paths, including each link of a forwarding chain.
        """

        def table(name: str, entries: list[str]) -> None:
            rows = ", ".join(entries)
            definitions.append(f"def {name} : List (String × String) := [{rows}]")

        def selected(key: OriginKey) -> str:
            op, path = key
            return f'((List.lookup {_path(path)} {label}Selected{op}).getD "")'

        def check(lhs: str, value: str) -> None:
            definitions.append(f"example : {lhs} = {quote(value)} := by decide")

        for index, operation in enumerate(self.operations):
            requests = f"{label}Requests{index}"
            table(
                requests, [f"({quote(k)}, {quote(v)})" for k, v in operation.requests]
            )
            rows = []
            for step in operation.steps:
                key = quote(step.source.removesuffix("__astichi_arg__"))
                if step.prior is not None:
                    check(selected(step.prior), step.source)
                owner = requests
                if step.supplier is not None:
                    owner = f"{label}Requests{step.supplier}"
                    check(f'((List.lookup {key} {requests}).getD "")', step.target)
                rows.append(
                    f'({_path(step.path)}, (List.lookup {key} {owner}).getD "")'
                )
            table(f"{label}Selected{index}", rows)
            for step in operation.steps:
                check(selected((index, step.path)), step.target)

        self.selection.emit(label, definitions)
        arguments = {}
        for index, use in enumerate(self.uses):
            before = quote(use.before)
            if use.origin is not None:
                before = selected(use.origin)
                check(before, use.before)
            for hop, decision in enumerate(use.decisions):
                op, _ = decision.origin
                allowed = f"{label}Allowed{index}At{hop}"
                definitions.append(
                    f"def {allowed} := {label}Supported {list(use.insertion)} "
                    f"{list(decision.owner)} {decision.supplier} {quote(decision.key)}"
                )
                definitions.append(
                    f"example : {allowed} = {str(decision.applied).lower()} := by decide"
                )
                if hop == 0:
                    step = next(s for s in self.operations[op].steps if s.path == decision.origin[1])
                    before = selected(step.prior) if step.prior else quote(step.source)
                # Make the replayed selection supply the actual open argument.
                before = f"(if {allowed} then {selected(decision.origin)} else {before})"
            if use.decisions:
                check(before, use.before)
            # For an unchanged name the actual lookup result flows directly
            # into the open term. A hygiene rename is a separate decision.
            value = before if use.before == use.after else quote(use.after)
            slot = f"{label}Input{index}"
            definitions.append(f"def {slot} : String := {value}")
            arguments[use.path] = slot
        return arguments
