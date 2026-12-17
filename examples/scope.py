"""Cross-check the scope witnesses against Astichi without an extra runtime dependency."""

import ast

from astichi_lean import compile_fragment as fragment, prelude


def scope_module():
    import astichi

    def emitted(host, contribution=None, **names):
        builder = astichi.build()
        builder.add.Root(host.bind_identifier(**names) if names else host)
        if contribution is not None:
            builder.add.Child(contribution)
            builder.Root.body.add.Child()
        return fragment(builder.build().to_executable_ast())

    defs = [prelude()]
    equations = []

    def compare(label, model, actual):
        defs.extend([model.definition(label), actual.definition(label + "Actual")])
        equations.append(
            f"example {{S : Type}} (m : Machine S) : {label} m = {label}Actual m := rfl"
        )

    target = astichi.compile("def fn():\n    astichi_import(x)\n    astichi_hole(body)")
    child = astichi.compile("return astichi_pass(x,outer_bind=True)")
    rendered = emitted(target, child, x="other")
    parent = fragment(target.tree)
    block = fragment(child.tree)
    compare(
        "bindFirst", parent.bind_identifier(x="other").fill("body", block), rendered
    )
    compare(
        "fillFirst", parent.fill("body", block).bind_identifier(x="other"), rendered
    )

    host = astichi.compile("astichi_import(x)\ndef fn(): return x\nreturn x")
    compare(
        "nestedImport",
        fragment(host.tree).bind_identifier(x="renamed"),
        emitted(host, x="renamed"),
    )

    rows = astichi.compile("return [astichi_hole(body) for x in [1,2]]")
    opened = fragment(rows.tree)
    defs.append(opened.definition("openRows"))
    for offset in (0, 1):
        expr = astichi.compile(f"astichi_pass(x,outer_bind=True)+{offset}")
        match expr.tree.body:
            case [ast.Expr(value=node)]:
                element = fragment(node)
            case _:
                raise AssertionError("expected an expression")
        defs.append(element.definition(f"rowValue{offset}"))
        compare(f"rows{offset}", opened.fill("body", element), emitted(rows, expr))
        equations.append(
            f"example {{S : Type}} (m : Machine S) : openRows m rowValue{offset} = rows{offset} m := rfl"
        )
    return "\n\n".join([*defs, "open AstichiLean", *equations])
