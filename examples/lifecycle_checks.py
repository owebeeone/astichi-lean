"""Optional client tests. The compiler and graph proof never import this module."""

import ast
import io
import os
import tokenize
from copy import deepcopy
from pathlib import Path
import subprocess
from types import SimpleNamespace

from graph import HERE, proof_module


def python_results(tree):
    """Exercise the whole trusted fixture, including resolution and emission of facts."""
    fn = ast.parse("def operation(ctx): pass").body[0]
    fn.body = deepcopy(tree.body)
    scope = {}
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and n.id[0].isupper():
            scope[n.id] = (
                n.id
                if n.id.endswith("Collection")
                or n.id in ("ReplaceExisting", "RejectDuplicate")
                else SimpleNamespace
            )
    module = ast.fix_missing_locations(ast.Module(body=[fn], type_ignores=[]))
    exec(compile(module, "<factory operation>", "exec"), scope)
    for n in range(4):
        for bits in range(1 << (n * n)):
            for reverse in (False, True):
                rows = [
                    SimpleNamespace(
                        field_id=i,
                        field_order=n - i if reverse else i,
                        field_name=f"f{i}",
                        field_owner=0,
                        field_kind="field",
                        has_default_factory=True,
                        allow_self_factory=False,
                        init=True,
                        has_default=False,
                        value_slot_name="",
                        binding_shape="",
                        default_factory_param_name="factory",
                        default_factory_param_names=[
                            f"f{j}" for j in range(n) if bits & (1 << (i * n + j))
                        ],
                    )
                    for i in range(n)
                ]
                records = {
                    "ClassesCollection": [
                        SimpleNamespace(class_id=0, class_order=0, class_name="C")
                    ],
                    "FieldsCollection": rows,
                }
                facts = []
                ctx = SimpleNamespace(
                    records=records.__getitem__,
                    write=lambda collection, record, policy: facts.append(record),
                )
                scope["operation"](ctx)
                bad = [
                    f.diagnostic_field_id
                    for f in facts
                    if hasattr(f, "diagnostic_field_id")
                ]
                order = [f.eval_field_id for f in facts if hasattr(f, "eval_field_id")]
                if bad and (len(bad) != 1 or order):
                    raise AssertionError((bad, order))
                yield f"cycle {bad[0]}" if bad else str(order)


def compare(directory: Path, tree):
    (directory / "Compare.lean").write_text(
        "import Cycle\n" + (HERE / "Compare.lean").read_text()
    )
    result = subprocess.run(
        ["lean", "-DwarningAsError=true", "Compare.lean"],
        cwd=directory,
        env={**os.environ, "LEAN_PATH": "."},
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    cases = [
        line.removeprefix("result ")
        for line in result.stdout.splitlines()
        if line.startswith("result ")
    ]
    if len(cases) != 1062:
        raise AssertionError(f"Expected 1062 executions, got {len(cases)}")
    for i, (actual, expected) in enumerate(
        zip(cases, python_results(tree), strict=True)
    ):
        if actual != expected:
            raise AssertionError(f"case {i} got {actual}, expected {expected}")
    print("Python and generated Lean agree on", len(cases), "executions")


def renamed(tree, bindings):
    """Change all domain identifiers, including binders, without rewriting literals."""
    aliases = {v: f"symbol_{k}" for k, v in bindings.items()}
    tokens = tokenize.generate_tokens(io.StringIO(ast.unparse(tree)).readline)
    code = tokenize.untokenize(
        (
            tok.type,
            (
                aliases.get(tok.string, tok.string)
                if tok.type == tokenize.NAME
                else tok.string
            ),
        )
        for tok in tokens
    )
    return proof_module(ast.parse(code), {k: aliases[v] for k, v in bindings.items()})


def mutations(directory: Path, tree, bindings):
    src = ast.unparse(tree)
    changes = [
        ("item.class_order", "item.field_order"),
        ("item.field_order", "item.class_order"),
        ("if field_id in visiting:", "if field_id in visited:"),
        ("or field_id in visited:", "or field_id in visiting:"),
        ("ordered_field_ids.append(field_id)", "ordered_field_ids.insert(0, field_id)"),
        (
            "visit(provider_id, [*path, provider_id])",
            "visit(field_id, [*path, provider_id])",
        ),
        ("visiting.remove(field_id)", "visited.clear()"),
        ("cycle_found = True", "cycle_found = False"),
        ("visited.add(field_id)", "pass"),
        ("visiting = set()", "visiting = []"),
        ("visit(field.field_id, [field.field_id])", "pass"),
        ("diagnostic_count += 1", "diagnostic_count += 0"),
        ("if diagnostic_count:", "if False:"),
        ("visit(provider_id,", "visit(field.field_id,"),
        ("visit(field.field_id,", "visit(field,"),
        ("field_id in visited", "'here' in visited"),
        ("[*path, provider_id]", "[]"),
        ("path.index(field_id)", "[].index(field_id)"),
        ("cycle_found or field_id", "False or field_id"),
        ("cycle_found = True", "cycle_found = True\n            raise RuntimeError()"),
        ("nonlocal diagnostic_count\n        ", ""),
        (
            "diagnostic_count += 1",
            "diagnostic_count += 1\n        diagnostic_count = 0",
        ),
        ("diagnostic_count = 0", "diagnostic_count = 1"),
        (
            "visiting.add(field_id)",
            "if not cycle_found:\n            for field in factory_fields:\n                visited.add(field_id)\n        visiting.add(field_id)",
        ),
        (
            "visiting.add(field_id)",
            "visiting.add(field_id)\n        [visited.add(field_id) for item in factory_fields]",
        ),
        (
            "cycle_found = True",
            "cycle_found = True\n            if cycle_found: [].index(field_id)",
        ),
    ]
    # Machine operations outside their true scope must fail closed.
    changes.extend(
        [
            ("names = ' -> '.join((by_id[item].field_name for item in cycle))", "pass"),
            (
                "visiting.add(field_id)",
                "field_order[item]\n        visiting.add(field_id)",
            ),
        ]
    )
    for operation in (
        "field_order[item]",
        "path[None]",
        "path[::0]",
        "' -> '.join(visited.add(field_id) or '' for item in path)",
    ):
        changes.append(
            ("visiting.add(field_id)", f"visiting.add(field_id)\n        {operation}")
        )
    for before, after in changes:
        if src.count(before) != 1:
            raise ValueError(f"ambiguous fixture change {before}")
        mutated = ast.parse(src.replace(before, after))
        module = proof_module(mutated, bindings)
        (directory / "Fault.lean").write_text(module)
        result = subprocess.run(
            ["lean", "Fault.lean"],
            cwd=directory,
            capture_output=True,
            text=True,
        )
        first = next((s for s in result.stdout.splitlines() if ": error" in s), "")
        if (
            result.returncode == 0
            or not first.startswith("Fault.lean:")
            or int(first.split(":")[1])
            <= module[: module.index("namespace Verification")].count("\n")
        ):
            raise AssertionError(
                f"{before} did not fail in proof: {result.stdout[:350]}"
            )
        print("Rejected", before, "->", after, first[:85], flush=True)
