"""Optional integration check. Only this fixture loader needs the sibling repositories.

The inputs to the generator are ordinary trees from Astichi. No YIDL adapter
or installed copy of any earlier translator participates in the translation.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
from collections import Counter
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from astichi_lean import compile_fragment, prelude
from factory import factory_module
from guard import guard_module
from graph import proof_module
from scope import scope_module


def composables(base: Path, *, verify_insertion=False):
    from yidl.concept_parser import compile_yidl_files

    sources = {
        p.name: p.read_text(encoding="utf-8") for p in base.parent.glob("*.yidl")
    }
    concept = compile_yidl_files(sources, base.name).concepts["LifecycleBase"]
    if verify_insertion:
        from yidl.generation.data_def_sys import emit_concept_runtime_source

        system = concept.plan.build_data_definition()
        source = emit_concept_runtime_source(
            system, resources=concept.resources, assembly_plan=concept
        )
        expected = ast.parse(
            "def run_build_default_factory_facts(builder):\n    ctx = DDSOperationContext(builder, 'BuildDefaultFactoryFacts', ordered_inputs={})"
        ).body[0]
        expected.body.extend(
            concept.resources["BuildDefaultFactoryFactsBody"].to_generator().tree.body
        )
        found = [
            n
            for n in ast.parse(source).body
            if isinstance(n, ast.FunctionDef) and n.name == expected.name
        ]
        if len(found) != 1 or ast.dump(found[0]) != ast.dump(expected):
            raise ValueError("Generated operation differs from the composable")
    return {
        name: resource.to_generator() for name, resource in concept.resources.items()
    }


def survey(trees: dict[str, ast.Module]) -> str:
    definitions = []
    counts = Counter()
    for key, tree in sorted(trees.items()):
        f = compile_fragment(tree, origin=key)
        counts[type(f.root.body).__name__] += 1
        definitions.append(f.definition(f"body{len(definitions)}"))
    print(dict(counts), len(definitions), "definitions")
    return "\n\n".join([prelude(), *definitions])


def check(directory: Path, module: str, code: str, replay: bool = False) -> None:
    path = directory / f"{module}.lean"
    path.write_text(code, encoding="utf-8")
    subprocess.run(
        ["lean", "-DwarningAsError=true", "-o", module + ".olean", path.name],
        cwd=directory,
        check=True,
    )
    if replay:
        subprocess.run(
            ["leanchecker", "-v", module],
            cwd=directory,
            env={**os.environ, "LEAN_PATH": "."},
            check=True,
        )


def save_proof(destination: Path, module: str) -> None:
    """Exclusive creation also protects hard links, symlinks and source files."""
    with destination.open("x", encoding="utf-8") as output:
        output.write(module)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path, help="Lifecycle's lifecycle_base.yidl")
    parser.add_argument(
        "--cycle-output",
        type=Path,
        help="Save to a new file after all checks (default: temporary only)",
    )
    parser.add_argument(
        "--exercise",
        action="store_true",
        help="Execute the trusted Python fixture and check proof mutations (default: off)",
    )
    parser.add_argument(
        "--replay",
        action="store_true",
        help="Replay each module with leanchecker (default: off)",
    )
    args = parser.parse_args()
    pieces = composables(args.base, verify_insertion=args.exercise)
    trees = {name: piece.tree for name, piece in pieces.items()}
    with TemporaryDirectory() as tmp:
        directory = Path(tmp)
        check(directory, "Survey", survey(trees), args.replay)
        check(directory, "Scope", scope_module(), args.replay)
        check(
            directory,
            "Factory",
            factory_module(
                pieces["InitVarDefaultFactoryEvalNoInit"],
                pieces["DefaultFactoryLocalArg"],
                pieces["RequiresValidationBranch"],
            ),
            args.replay,
        )
        check(
            directory,
            "Guard",
            guard_module(
                trees["ManagedDefaultProperty"], trees["IdentityCompareGuard"]
            ),
            args.replay,
        )
        graph = trees["BuildDefaultFactoryFactsBody"]
        bindings = json.loads(
            Path(__file__).with_name("graph-bindings.json").read_text()
        )
        module = proof_module(graph, bindings)
        check(directory, "Cycle", module, args.replay)
        if args.exercise:
            from lifecycle_checks import compare, mutations, renamed

            compare(directory, graph)
            check(directory, "Renamed", renamed(graph, bindings), args.replay)
            mutations(directory, graph, bindings)
        if args.cycle_output:
            try:
                save_proof(args.cycle_output, module)
            except FileExistsError:
                parser.error("output already exists, choose a new path")


if __name__ == "__main__":
    main()
