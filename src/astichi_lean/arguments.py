"""Resolve ordered call contributions without evaluating their expressions."""

from collections.abc import Iterator
from . import ir


def lane(args: ir.Arguments, *, keywords: bool) -> Iterator[ir.Node]:
    """Plain call holes append their named arguments after authored keywords."""
    entries = args.positional
    if keywords:
        entries = args.keywords + tuple(
            p
            for p in args.positional
            if isinstance(p, ir.Port) and type(p.hole) is ir.ArgumentsHole
        )
    for node in entries:
        if not isinstance(node, ir.Port) or not node.inserted:
            yield node
            continue
        for part in node.inserted:
            if not isinstance(part.body, ir.Arguments):
                raise ValueError("expected an argument payload")
            yield from lane(part.body, keywords=keywords)


def validate_keywords(args: ir.Arguments, *, reserved: tuple[str, ...] = ()) -> None:
    """Catch collisions after each insertion or identifier substitution."""
    seen: set[str | ir.Hole] = set(reserved)
    for entry in lane(args, keywords=True):
        if not isinstance(entry, ir.Keyword):
            continue
        key = entry.name
        if isinstance(key, ir.Part) and isinstance(key.body, ir.BoundName):
            key = key.body.name
        elif isinstance(key, ir.Port):
            key = key.hole
        if not isinstance(key, (str, ir.Hole)):
            raise ValueError("invalid keyword name")
        if key in seen:
            raise ValueError(f"duplicate keyword {key!r}")
        seen.add(key)
