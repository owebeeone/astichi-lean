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

    def compare(label, model, actual, args=""):
        defs.extend([model.definition(label), actual.definition(label + "Actual")])
        equations.append(
            f"example {{S : Type}} (m : Machine S) : {label} m{args} = {label}Actual m := rfl"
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
        compare(
            f"rows{offset}", opened.fill("body", element), emitted(rows, expr), ' "x"'
        )
        equations.append(
            f'example {{S : Type}} (m : Machine S) : openRows m (fun row => rowValue{offset}.operand row "x") = rows{offset} m "x" := rfl'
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
    compare(
        "closedTest",
        fragment(pred.tree).fill("body", test),
        emitted(pred, expr),
        ' "x"',
    )
    equations.append(
        'example {S : Type} (m : Machine S) : openTest m (checkX.operand m "x") = closedTest m "x" := rfl'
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

    # Compare open application and independent intermediate emission for
    # any binding. Check both assembly orders against the executable tree
    # for a concrete rename distinct from the source spelling.
    def nested(label, mid_source, leaf, inner, application):
        mid = astichi.compile(mid_source)
        builder = astichi.build()
        builder.add.Root(imported.bind_identifier(x="renamed"))
        builder.add.Mid(mid)
        builder.add.Leaf(leaf)
        builder.Root.body.add.Mid()
        builder.Mid.b.add.Leaf()
        actual = fragment(builder.build().to_executable_ast())
        middle = fragment(mid.tree)
        assembled = middle.fill("b", inner)
        complete = named.fill("body", assembled)
        bound = named.bind_identifier(x="renamed")
        partial = named.fill("body", middle)
        defs.extend(
            [
                middle.definition(label),
                assembled.definition(label + "Part"),
                complete.definition(label + "All"),
                actual.definition(label + "Actual"),
            ]
        )
        for suffix, value in (
            ("Early", bound.fill("body", middle).fill("b", inner)),
            ("Between", partial.bind_identifier(x="renamed").fill("b", inner)),
            ("After", partial.fill("b", inner).bind_identifier(x="renamed")),
            ("Prefilled", bound.fill("body", assembled)),
            ("Late", complete.bind_identifier(x="renamed")),
        ):
            defs.append(value.definition(label + suffix))
            equations.append(
                f"example {{S : Type}} (m : Machine S) : {label}{suffix} m = {label}Actual m := rfl"
            )
        equations.extend(
            [
                f"example {{S : Type}} (m : Machine S) (k : String) : {application} = {label}Part m k := rfl",
                f"example {{S : Type}} (m : Machine S) (k : String) : openName m k ({label}Part m k) = {label}All m k := rfl",
                f'example {{S : Type}} (m : Machine S) : {label}All m "renamed" = {label}Actual m := rfl',
            ]
        )

    nested(
        "forwardName",
        "astichi_import(x,outer_bind=True)\nastichi_hole(b)",
        child,
        block,
        "forwardName m k (readName m k)",
    )
    leaf = astichi.compile("astichi_pass(x,outer_bind=True)+1")
    inner = fragment(leaf.tree.body[0].value)
    nested(
        "leafName",
        "return astichi_hole(b)+1",
        leaf,
        inner,
        "leafName m (rowValue1.operand m k)",
    )
    nested(
        "sharedName",
        "return astichi_pass(x,outer_bind=True)+astichi_hole(b)",
        leaf,
        inner,
        "sharedName m k (rowValue1.operand m k)",
    )

    nested(
        "rowName",
        "return [astichi_pass(x,outer_bind=True)+astichi_hole(b) for x in [1,2]]",
        leaf,
        inner,
        "rowName m k (fun row => rowValue1.operand row k)",
    )

    for label, call_src, argument, projection in (
        (
            "byKey",
            "f(**astichi_hole(n))",
            "v=[astichi_hole(b) for y in [1]]",
            ".keywords",
        ),
        ("byPosition", "fn(astichi_hole(n))", "[astichi_hole(b) for y in [0]]", ""),
    ):
        host = astichi.compile(f"return [{call_src} for x in [1,2]]")
        payload = astichi.compile(
            f"astichi_funcargs({argument},__astichi_ph_0__=astichi_import(x))"
        )
        builder = astichi.build()
        builder.add.Root(host)
        builder.add.Payload(payload.bind_identifier(x="renamed"))
        builder.add.Leaf(leaf)
        builder.Root.n.add.Payload()
        builder.Payload.b.add.Leaf()
        materialized = fragment(builder.build().to_executable_ast())
        call = fragment(host.tree)
        args = fragment(payload.tree).bind_identifier(x="renamed")
        filled = args.fill("b", inner)
        defs.extend(
            [
                call.definition(label + "Host"),
                args.definition(label + "Payload"),
                filled.definition(label + "Filled"),
                materialized.definition(label + "Actual"),
                call.fill("n", filled).definition(label + "Inside"),
                call.fill("n", args).fill("b", inner).definition(label + "Outside"),
            ]
        )
        equations.extend(
            [
                f'example {{S : Type}} (m : Machine S) : {label}Payload m (fun r => rowValue1.operand r "renamed") = {label}Filled m := rfl',
                f"example {{S : Type}} (m : Machine S) : {label}Host m (fun r => ({label}Filled r){projection}) = {label}Actual m := rfl",
                f"example {{S : Type}} (m : Machine S) : {label}Inside m = {label}Actual m := rfl",
                f"example {{S : Type}} (m : Machine S) : {label}Outside m = {label}Actual m := rfl",
            ]
        )

    equations.append("""
def scopeEnv : Locals := fun k => some (.int (if k = "renamed" then 22 else 11))
def scopeMachine : Machine Locals := { basic with
  invokeNamed := fun _ _ args => match args with
    | [("v",v)] => pureE v
    | _ => unknown "keyword"
  invoke := fun _ args => match args with
    | [.items [v]] => pureE v
    | _ => unknown "positional" }
example : (rowNamePart basic "renamed" scopeEnv).1 =
    .error (.returned (.items [.int 45,.int 45])) := rfl
example : (byKeyOutside scopeMachine scopeEnv).1 =
    .error (.returned (.items [.items [.int 23],.items [.int 23]])) := rfl
example : (byPositionOutside scopeMachine scopeEnv).1 =
    .error (.returned (.items [.int 23,.int 23])) := rfl
""")

    keyed = astichi.compile("return sorted(astichi_hole(body),key=lambda v:v.rank)")
    values = astichi.compile("astichi_funcargs(xs)")
    call, args = fragment(keyed.tree), fragment(values.tree)
    defs.extend([call.definition("openSort"), args.definition("sortArgs")])
    compare("closedSort", call.fill("body", args), emitted(keyed, values))
    equations.append(
        "example {S : Type} (m : Machine S) : openSort m (sortArgs m) = closedSort m := rfl"
    )

    return "\n\n".join([*defs, "open AstichiLean", *equations])
