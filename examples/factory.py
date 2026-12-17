"""Compare composed models with two real executable ASTs from Astichi."""

import ast
from pathlib import Path

from astichi_lean import compile_fragment, prelude


def factory_module(root, child, branch) -> str:
    import astichi

    factory = compile_fragment(root.tree, origin="InitVarDefaultFactoryEvalNoInit")
    argument = compile_fragment(child.tree, origin="DefaultFactoryLocalArg")
    choice = compile_fragment(
        branch.tree, origin="RequiresValidationBranch", function="astichi_elif"
    )
    destination = dict(field_name="result", default_factory_name="compute")
    provider = dict(param_name="size", provider_name="count")

    target = factory.bind_identifier(**destination)
    assembled = target.fill(
        "default_factory_args", argument.bind_identifier(**provider)
    )
    faulty = target.fill(
        "default_factory_args",
        argument.bind_identifier(param_name="size", provider_name="different"),
    )

    # Use the production builder independently of the model's composition.
    builder = astichi.build()
    builder.add.Root(root.bind_identifier(**destination))
    builder.add.Arg(child.bind_identifier(**provider))
    builder.Root.default_factory_args.add.Arg()
    emitted = compile_fragment(
        builder.build().to_executable_ast(), origin="factory output"
    )

    dispatch = astichi.build()
    dispatch.add.Root(
        astichi.compile(
            "def dispatch(tx_index):\n"
            "    if False:\n"
            "        pass\n"
            "    elif astichi_elif(branches):\n"
            "        pass\n"
        )
    )
    dispatch.add.Check(branch.bind(tx_index_value=1))
    dispatch.Root.branches.add.Check()
    # Project only the branch at this fixture's known insertion point.
    match dispatch.build().to_executable_ast().body:
        case [ast.FunctionDef(body=[ast.If(orelse=[ast.If() as inserted])])]:
            emitted_branch = compile_fragment(inserted, origin="dispatch branch")
        case _:
            raise ValueError("unexpected dispatch fixture shape")

    return "\n\n".join(
        [
            prelude(),
            factory.definition("openFactory"),
            argument.definition("localArg"),
            assembled.definition("composedFactory"),
            faulty.definition("wrongProvider"),
            emitted.definition("emittedFactory"),
            choice.definition("openBranch"),
            emitted_branch.definition("emittedBranch"),
            Path(__file__).with_name("Factory.lean").read_text(encoding="utf-8"),
        ]
    )
