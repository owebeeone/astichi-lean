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
            f'example {{S : Type}} (m : Machine S) : openRows m (fun row => rowValue{offset}.operand row "x") = rows{offset} m := rfl'
        )
        shadow = astichi.compile(
            "astichi_import(x)\nreturn [astichi_hole(body) for x in [1,2]]"
        )
        shadowed = fragment(shadow.tree)
        actual = emitted(shadow, expr, x="renamed")
        compare(
            f"early{offset}",
            shadowed.bind_identifier(x="renamed").fill("body", element),
            actual,
        )
        compare(
            f"late{offset}",
            shadowed.fill("body", element).bind_identifier(x="renamed"),
            actual,
        )
        defs.append(shadowed.definition(f"openShadow{offset}"))
        equations.append(
            f'example {{S : Type}} (m : Machine S) : openShadow{offset} m "renamed" (fun row => rowValue{offset}.operand row "x") = early{offset} m := rfl'
        )

    pred = astichi.compile("if astichi_hole(body): return 7\nreturn 8")
    expr = astichi.compile("astichi_pass(x,outer_bind=True) or False")
    test = fragment(expr.tree.body[0].value)
    defs.extend([fragment(pred.tree).definition("openTest"), test.definition("checkX")])
    compare("closedTest", fragment(pred.tree).fill("body", test), emitted(pred, expr))
    equations.append(
        'example {S : Type} (m : Machine S) : openTest m (checkX.operand m "x") = closedTest m := rfl'
    )

    imported = astichi.compile("astichi_import(x)\nastichi_hole(body)")
    named = fragment(imported.tree)
    defs.extend([named.definition("openName"), block.definition("readName")])
    compare(
        "closedName",
        named.fill("body", block).bind_identifier(x="other"),
        emitted(imported, child, x="other"),
    )
    equations.append(
        'example {S : Type} (m : Machine S) : openName m "other" (readName m "other") = closedName m := rfl'
    )

    owned = astichi.compile("return [astichi_pass(x,outer_bind=True) for x in [1,2]]")
    body = fragment(owned.tree)
    actual = emitted(imported, owned, x="other")
    compare("importEarly", named.bind_identifier(x="other").fill("body", body), actual)
    compare("importLate", named.fill("body", body).bind_identifier(x="other"), actual)
    defs.append(body.definition("outerRows"))
    equations.append(
        'example {S : Type} (m : Machine S) : openName m "other" (outerRows m "other") = importLate m := rfl'
    )

    mid = astichi.compile("return astichi_hole(b)+1")
    leaf = astichi.compile("astichi_pass(x,outer_bind=True)+1")
    builder = astichi.build()
    builder.add.Root(imported.bind_identifier(x="renamed"))
    builder.add.Mid(mid)
    builder.add.Leaf(leaf)
    builder.Root.body.add.Mid()
    builder.Mid.b.add.Leaf()
    actual = fragment(builder.build().to_executable_ast())
    middle = fragment(mid.tree)
    inner = fragment(leaf.tree.body[0].value)
    compare(
        "nestedEarly",
        named.bind_identifier(x="renamed").fill("body", middle).fill("b", inner),
        actual,
    )
    compare(
        "nestedLate",
        named.fill("body", middle.fill("b", inner)).bind_identifier(x="renamed"),
        actual,
    )
    defs.append(middle.definition("middle"))
    equations.append(
        'example {S : Type} (m : Machine S) : openName m "renamed" (middle m (rowValue1.operand m "renamed")) = nestedLate m := rfl'
    )

    keyed = astichi.compile("return sorted(astichi_hole(body),key=lambda v:v.rank)")
    values = astichi.compile("astichi_funcargs(xs)")
    call, args = fragment(keyed.tree), fragment(values.tree)
    defs.extend([call.definition("openSort"), args.definition("sortArgs")])
    compare("closedSort", call.fill("body", args), emitted(keyed, values))
    equations.append(
        "example {S : Type} (m : Machine S) : openSort m (sortArgs m) = closedSort m := rfl"
    )

    return "\n\n".join([*defs, "open AstichiLean", *equations])
