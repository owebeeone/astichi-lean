"""Check the producer's physical ownership and branch evidence without Astichi."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from .ir import Unsupported
from .lean import quote

if TYPE_CHECKING:
    from .evidence import Operation, OriginKey, Path
    from .observer import Composition

type Placement = tuple[int, ...]


@dataclass(frozen=True)
class Gate:
    site: Path
    insertion: Placement
    parents: tuple[int, ...]
    replacements: tuple[Placement, ...]
    selected: bool


@dataclass(frozen=True)
class Offer:
    owner: Placement
    insertion: Placement
    origin: OriginKey
    key: str
    guards: tuple[int, ...]


@dataclass(frozen=True)
class Decision:
    owner: Placement
    origin: OriginKey
    supplier: int
    key: str
    applied: bool


@dataclass(frozen=True)
class Selection:
    gates: tuple[Gate, ...] = ()
    offers: tuple[Offer, ...] = ()

    def emit(self, label: str, definitions: list[str]) -> None:
        if not self.gates and not self.offers:
            return
        replaced = [i for i, g in enumerate(self.gates) if g.replacements]
        definitions.append(f"def {label}Replaced : List Nat := {replaced}")
        definitions.append(
            f"def {label}Live (guards : List Nat) : Bool := "
            f"guards.all fun i => !{label}Replaced.contains i"
        )
        for i, gate in enumerate(self.gates):
            definitions.append(
                f"example : {label}Live {[*gate.parents, i]} = "
                f"{str(gate.selected).lower()} := by decide"
            )
        rows = ", ".join(
            f"({list(o.owner)}, {o.origin[0]}, {quote(o.key)}, {list(o.guards)})"
            for o in self.offers
        )
        definitions.append(
            f"def {label}Offers : List (List Nat × Nat × String × List Nat) := [{rows}]"
        )
        definitions.append(
            f"def {label}Supported (reader owner : List Nat) (op : Nat) (key : String) : Bool :=\n"
            f"  owner.isPrefixOf reader && {label}Offers.any fun (p, i, k, gs) =>\n"
            f"    p == owner && i == op && k == key && {label}Live gs"
        )


def check_selection(
    layout: Composition, operations: list[Operation]
) -> tuple[Selection, dict[Path, tuple[Decision, ...]]]:
    """Recompute permission for each attempted step, including revoked steps."""
    events = getattr(layout, "insertions", ())
    if any(event.serial != i for i, event in enumerate(events)):
        raise Unsupported("duplicate or missing insertion identity")

    def placement(ids: Placement, parent: Placement = ()) -> Placement:
        if (any(type(i) is not int or not 0 <= i < len(events) for i in ids)
                or len(set(ids)) != len(ids) or ids[:len(parent)] != parent):
            raise Unsupported("missing or unrelated insertion identity")
        return ids

    steps = {(i, s.path): s for i, op in enumerate(operations) for s in op.steps}
    addresses: dict[Path, int] = {}
    gates: list[Gate] = []

    def guards(paths: tuple[Path, ...]) -> tuple[int, ...]:
        if any(path not in addresses for path in paths):
            raise Unsupported("unknown enclosing fallback")
        return tuple(addresses[p] for p in paths)

    for g in getattr(layout, "fallbacks", ()):
        if g.site in addresses:
            raise Unsupported("duplicate fallback")
        parents = guards(g.parents)
        selected = not g.replacements and all(gates[i].selected for i in parents)
        if g.selected is not selected:
            raise Unsupported("fallback disagrees with the selected insertions")
        placement(g.insertion)
        for i in parents:
            placement(g.insertion, gates[i].insertion)
        for ids in g.replacements:
            placement(ids, g.insertion)
            if ids and events[ids[-1]].target != g.name:
                raise Unsupported("replacement targets a different hole")
        addresses[g.site] = len(gates)
        gates.append(Gate(g.site, g.insertion, parents, g.replacements, selected))

    offers = []
    for site in getattr(layout, "supplies", ()):
        identity = (site.origin.operation, site.origin.path)
        step = steps.get(identity)
        if step is None or step.supplier is not None:
            raise Unsupported("unknown or forwarded supplier declaration")
        source = step.source.removesuffix("__astichi_arg__")
        enclosing = guards(site.guards)
        for i in enclosing:
            placement(site.insertion, gates[i].insertion)
        offers.append(Offer(placement(site.owner), placement(site.insertion, site.owner),
                            identity, source, enclosing))

    by_path = {}
    for entry in layout.inputs:
        reader = placement(getattr(entry, "insertion", ()))
        history = getattr(entry, "forwarding", ())
        result = []
        actual = (entry.origin.operation, entry.origin.path) if entry.origin else None
        current = actual
        attempted = set()
        answered = set()
        for event in reversed(history):
            identity = (event.origin.operation, event.origin.path)
            change = steps.get(identity)
            if change is None or change.supplier is None or not event.owner:
                raise Unsupported("forwarding lacks a supplier identity")
            placement(reader, event.owner)
            key = change.source.removesuffix("__astichi_arg__")
            # A declined step leaves its predecessor in place, so a replay
            # would otherwise pass. One owner answers a request once per use.
            application = (event.owner, change.supplier, key)
            if identity in attempted or application in answered:
                raise Unsupported("duplicate forwarding decision")
            attempted.add(identity)
            answered.add(application)
            sites = [o for o in offers if (o.owner, o.origin[0], o.key)
                     == (event.owner, change.supplier, key)]
            if not sites:
                raise Unsupported("missing original supplier site")
            supported = any(all(gates[i].selected for i in site.guards) for site in sites)
            if event.applied is not supported:
                raise Unsupported("forwarding disagrees with fallback selection")
            if current != (identity if supported else change.prior):
                raise Unsupported("forwarding does not reach this use")
            if not supported and current == actual and entry.name != change.source:
                raise Unsupported("revoked forwarding changed the original name")
            current = change.prior
            result.append(Decision(event.owner, identity, change.supplier, key, supported))
        if current is not None and steps[current].supplier is not None:
            raise Unsupported("missing forwarding decision")
        by_path[entry.path] = tuple(reversed(result))
    return Selection(tuple(gates), tuple(offers)), by_path
