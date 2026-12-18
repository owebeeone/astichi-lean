"""Compare statement binding identities with real Astichi materialization."""

import ast
from itertools import permutations
from textwrap import indent

from astichi_lean import Unsupported, compile_fragment, project


def check_identity(astichi, defs, equations):
    def equal(left, right):
        equations.append(
            f"example {{S : Type}} (m : Machine S) : {left} = {right} := rfl"
        )

    def build(root, writer, reader=None):
        builder = astichi.build()
        builder.add.Host(root.bind_identifier(x="renamed"))
        builder.add.Writer(writer)
        builder.Host.a.add.Writer()
        if reader is not None:
            builder.add.Reader(reader)
            builder.Host.b.add.Reader()
        return builder.build().to_executable_ast()

    def host(ret):
        return astichi.compile(
            "def fn():\n    astichi_import(x)\n    astichi_hole(a)\n    return " + ret
        )

    def body(piece):
        return compile_fragment(piece.tree, function="fn")

    def orders(root, writer):
        return (
            root.bind_identifier(x="renamed").fill("a", writer),
            root.fill("a", writer).bind_identifier(x="renamed"),
        )

    def reject(model):
        try:
            model.definition()
        except Unsupported as exc:
            if "private binding" not in str(exc):
                raise
        else:
            raise AssertionError("unresolved private name capture")

    # A write in a different part must not overwrite the host's free read.
    root = host("renamed")
    template = astichi.compile(
        "slot__astichi_arg__=5\nz=astichi_pass(x,outer_bind=True)"
    )
    writer = template.bind_identifier(slot="renamed")
    client = build(root, writer)
    fresh = client.body[0].body[0].targets[0].id
    if fresh == "renamed":
        raise AssertionError("expected a client-private local")
    step = compile_fragment(writer.tree)
    for whole, named in zip(
        orders(compile_fragment(root.tree), step), orders(body(root), step)
    ):
        reject(whole)
        reject(named)
        reject(project(whole, whole.root.body.statements[0].body))
        reject(project(named, named.root.body, start=-1))
        reject(project(named, named.root.body.statements[1].inserted[0].body))
    # The key is evidence from Astichi. An explicit identifier slot makes
    # the private name and the shared read independent inputs to Lean.
    explicit = compile_fragment(template.tree)
    defs.extend(
        [
            body(root).definition("privateHost"),
            explicit.definition("privateStep"),
            compile_fragment(client, function="fn").definition("privateTree"),
        ]
    )
    # Flattening a two-statement splice changes the association of seq.
    # Split on the first write so both normal and exceptional exits agree.
    equations.append(f"""
theorem privateAgreement {{S : Type}} (m : Machine S) :
    privateHost m "renamed" (privateStep m "{fresh}" "renamed") = privateTree m := by
  funext s
  simp only [privateHost, privateStep, privateTree, AstichiLean.seq, AstichiLean.skip, bindE, pureE]
  cases h : m.writeVar "{fresh}" (.int 5) s with
  | mk result t => cases result <;> rfl
""")
    for i, model in enumerate(orders(body(root), explicit.bind_identifier(slot=fresh))):
        defs.append(model.definition(f"privateOrder{i}"))
        equations.append(
            f"example {{S : Type}} (m : Machine S) : privateOrder{i} m = privateTree m := privateAgreement m"
        )
    equations.append(f"""
example : (privateOrder0 basic scopeEnv).1 = .error (.returned (.int 22)) := rfl
example : (privateOrder1 basic scopeEnv).2 "z" = some (.int 22) := rfl
example : (privateTree basic scopeEnv).2 "{fresh}" = some (.int 5) := rfl
""")

    for label, statement, ret in [
        ("importWrite", "x=1", "astichi_hole(b)"),
        ("importSeparate", "x=5", "x"),
        ("importLoop", "for x in [5]: z=x", "x"),
        ("importUnpack", "for x,q in [(5,6)]: z=x", "x"),
        ("importDelete", "del x", "x"),
        ("importDirect", "x=5", "renamed"),
    ]:
        root = host(ret)
        writer = astichi.compile("astichi_import(x,outer_bind=True)\n" + statement)
        reader = (
            astichi.compile("astichi_pass(x,outer_bind=True)+1")
            if ret.startswith("astichi_hole")
            else None
        )
        client = build(root, writer, reader)
        actual = compile_fragment(client, function="fn")
        step = compile_fragment(writer.tree)
        defs.extend(
            [
                actual.definition(label + "Tree"),
                body(root).definition(label + "Host"),
                step.definition(label + "Step"),
            ]
        )
        terms = f'{label}Host m "renamed" ({label}Step m "renamed")'
        if reader:
            read = compile_fragment(reader.tree.body[0].value)
            defs.append(read.definition(label + "Read"))
            terms += f' ({label}Read.operand m "renamed")'
        equal(terms, label + "Tree m")
        for i, (whole, named) in enumerate(
            zip(orders(compile_fragment(root.tree), step), orders(body(root), step))
        ):
            if reader:
                whole, named = whole.fill("b", read), named.fill("b", read)
            selected = project(whole, whole.root.body.statements[0].body)
            for kind, piece in (("Selected", selected), ("Named", named)):
                if not piece.closed:
                    raise AssertionError((piece.issues, piece.holes))
                ident = f"{label}{kind}{i}"
                defs.append(piece.definition(ident))
                equal(ident + " m", label + "Tree m")
    equations.append("""
example : (importWriteNamed0 basic scopeEnv).1 = .error (.returned (.int 2)) := rfl
example : (importSeparateSelected1 basic scopeEnv).1 = .error (.returned (.int 5)) := rfl
example : (importSeparateNamed0 basic scopeEnv).2 "renamed" = some (.int 5) := rfl
example : (importLoopNamed1 basic scopeEnv).2 "z" = some (.int 5) := rfl
example : (importDirectNamed1 basic scopeEnv).1 = .error (.returned (.int 5)) := rfl
""")

    # Capture failures affect assembly even when the triggering statement
    # is absent from a projection or never executes. Check real client keys.
    defs.append(
        'open AstichiLean in\ndef identityEnv : Locals := fun n => if n = "renamed" then some (.int 22) else none'
    )

    def collision(
        label,
        suite,
        code,
        expected,
        leaf=None,
        *,
        inline=False,
        valid=False,
        class_import=False,
    ):
        declaration = "" if class_import else "    astichi_import(x)\n"
        root = astichi.compile("def fn():\n" + declaration + indent(suite, "    "))
        writer = astichi.compile(code)
        nested = "astichi_hole(b)" in code
        builder = astichi.build()
        builder.add.Host(root.bind_identifier(x="renamed"))
        builder.add.Writer(writer)
        builder.Host.a.add.Writer()
        if leaf:
            reader = astichi.compile(leaf)
            builder.add.Reader(reader)
            (builder.Writer if nested else builder.Host).b.add.Reader()
            snippet = reader.tree.body[0].value if inline else reader.tree
            read = compile_fragment(snippet)
        tree = builder.build().to_executable_ast()
        ns = {"renamed": 22}
        exec(compile(ast.fix_missing_locations(tree), "<scope>", "exec"), ns)
        try:
            result = ns["fn"]()
        except NameError as exc:
            if expected is not NameError:
                raise
            outcome = f'.unsupported "unbound {exc.name}"'
        else:
            if result != expected:
                raise AssertionError((label, ast.unparse(tree), result, expected))
            val = (
                f".items [.int {result[0]}]"
                if isinstance(result, list)
                else f".int {result}"
            )
            outcome = f".returned ({val})"
        actual = compile_fragment(tree, function="fn")
        defs.append(actual.definition(label + "Tree"))
        equations.append(
            f"example : ({label}Tree basic identityEnv).1 = .error ({outcome}) := rfl"
        )

        step = compile_fragment(writer.tree)
        start = body(root)
        variants = orders(start, step)
        if leaf:
            variants = tuple(f.fill("b", read) for f in variants) + (
                start.fill("a", step).fill("b", read).bind_identifier(x="renamed"),
            )
            if nested:
                variants += orders(start, step.fill("b", read))
            else:
                variants += orders(start.fill("b", read), step)
        for index, candidate in enumerate(variants):
            if valid:
                # Include both a nested writer and a distinct comprehension row.
                ident = f"{label}Order{index}"
                defs.append(candidate.definition(ident))
                equations.append(
                    f"example : ({ident} basic identityEnv).1 = .error ({outcome}) := rfl"
                )
            else:
                reject(candidate)
                reject(project(candidate, candidate.root.body, start=-1))
                reject(project(candidate, candidate.root.body, stop=2))

    block = "astichi_hole(a)"
    use = "astichi_pass(x,outer_bind=True)"
    supplied = "astichi_import(x,outer_bind=True)\nx={}\nastichi_hole(b)"
    for value in (1, 5):
        collision(
            f"ordinaryChild{value}",
            block,
            supplied.format(value),
            23,
            "return renamed+1",
        )
    collision(
        "explicitChild", block, supplied.format(5), 6, f"return {use}+1", valid=True
    )
    collision(
        "inlineLocal",
        block,
        "renamed=5\nreturn astichi_hole(b)",
        NameError,
        "renamed+1",
        inline=True,
    )
    collision(
        "inlinePair",
        block,
        f"renamed=5\nreturn astichi_hole(b)+{use}",
        NameError,
        "renamed",
        inline=True,
    )
    row = block + "\nreturn [astichi_hole(b) for renamed in [17]]"
    # The private write no longer captures the pass in the host row.
    collision("rowConflict", row, "renamed=5", [18], use + "+1", inline=True)
    collision("rowControl", row, "other=5", [18], use + "+1", inline=True, valid=True)
    base = "class C(renamed): pass"
    returning = "renamed=5\nreturn " + use
    collision("lateBase", block + "\n" + base, returning, 22)
    collision("earlyBase", "if False:\n    " + base + "\n" + block, returning, 22)
    collision("classRead", block + "\nclass C:\n    a=renamed", returning, 22)

    for value in (1, 5):
        writer_src = (
            f"astichi_import(x,outer_bind=True)\nx={value}\nreturn astichi_hole(b)"
        )
        collision(
            f"forwardRow{value}",
            block,
            writer_src,
            [value + 1],
            f"[{use}+1 for x in [17]]",
            inline=True,
        )
        if value == 5:
            collision("forwardRead", block, writer_src, NameError, "x+1", inline=True)

        # This supplier is bound inside the writer. There is no host import.
        root = astichi.compile("def fn():\n    astichi_hole(a)")
        writer = astichi.compile(f"astichi_import(y)\ny={value}\nastichi_hole(b)")
        reader = astichi.compile("return renamed+1")
        builder = astichi.build()
        builder.add.Host(root)
        builder.add.Writer(writer.bind_identifier(y="renamed"))
        builder.add.Reader(reader)
        builder.Host.a.add.Writer()
        builder.Writer.b.add.Reader()
        tree = builder.build().to_executable_ast()
        label = f"writerBinding{value}"
        actual = compile_fragment(tree, function="fn")
        defs.append(actual.definition(label))
        equations.append(
            f"example : ({label} basic identityEnv).1 = .error (.returned (.int 23)) := rfl"
        )
        start = body(root)
        step = compile_fragment(writer.tree)
        read = compile_fragment(reader.tree)
        for dest in ("renamed", "other"):
            ready = step.bind_identifier(y=dest)
            stage = start.fill("a", step)
            for variant in (
                start.fill("a", ready).fill("b", read),
                start.fill("a", ready.fill("b", read)),
                start.fill("a", step.fill("b", read)).bind_identifier(y=dest),
                stage.bind_identifier(y=dest).fill("b", read),
                stage.fill("b", read).bind_identifier(y=dest),
            ):
                inner = variant.root.body.statements[0].inserted[0].body
                for part in (
                    variant,
                    project(variant, inner),
                    project(variant, inner, start=-1),
                ):
                    if dest == "renamed":
                        reject(part)
                    else:
                        part.definition()

    root = astichi.compile(
        "def fn():\n    astichi_import(x)\n    class C:\n        astichi_hole(a)\n    return C.z+renamed"
    )
    writer = astichi.compile("renamed=5\nz=" + use)
    ast_body = build(root, writer).body[0].body[0].body
    defs.append(
        compile_fragment(ast.Module(body=ast_body, type_ignores=[])).definition(
            "classProjected"
        )
    )
    equations.append(
        'example : (classProjected basic identityEnv).2 "z" = some (.int 22) := rfl'
    )

    def select(model):
        return project(model, model.root.body.statements[1].body)

    start = body(root)
    for target in (start, select(start)):
        for model in orders(target, compile_fragment(writer.tree)):
            reject(model)
            if target is start:
                reject(select(model))
        for model in orders(target, compile_fragment("other=5\nz=" + use)):
            model.definition()

    relay = "astichi_import(x,outer_bind=True)\n"
    end = block + "\nreturn renamed"
    collision("missingLink", end, "astichi_hole(b)", 22, relay + "x=5")
    collision(
        "sharedLink", end, relay + "astichi_hole(b)", 5, relay + "x=5", valid=True
    )

    conditional = (
        "if False:\n    class C:\n        astichi_import(x)\n        astichi_hole(a)"
    )
    # The real function now reserves the imported name at its return,
    # even when the earlier class branch is unreachable.
    for expr in ("x", "other"):
        collision(
            "classLocal" + expr,
            conditional + "\nreturn renamed",
            relay + "z=astichi_hole(b)",
            22,
            expr,
            inline=True,
            valid=expr == "other",
            class_import=True,
        )

    # The class and the competing writer are independent contributions.
    # Every ordering must discharge the same binding check, even for a slice.
    source = "def fn():\n" + indent(
        conditional.replace("hole(a)", "hole(b)") + "\n" + block, "    "
    )
    root = astichi.compile(source)
    writer = astichi.compile("renamed=5\nreturn astichi_pass(k)").bind_identifier(
        k="renamed"
    )
    member = astichi.compile(relay + "z=x")
    for dest, expected in (("renamed", 22), ("other", 5)):
        builder = astichi.build()
        builder.add.Host(root.bind_identifier(x=dest))
        builder.add.Write(writer)
        builder.add.Member(member)
        builder.Host.a.add.Write()
        builder.Host.b.add.Member()
        tree = builder.build().to_executable_ast()
        label = "classPair" + dest
        defs.append(compile_fragment(tree, function="fn").definition(label))
        equations.append(
            f"example : ({label} basic identityEnv).1 = .error (.returned (.int {expected})) := rfl"
        )
        parts = {
            "a": compile_fragment("renamed=5\nreturn astichi_pass(k)").bind_identifier(
                k="renamed"
            ),
            "b": compile_fragment(member.tree),
        }
        for index, order in enumerate(permutations("xab")):
            model = body(root)
            for key in order:
                model = (
                    model.bind_identifier(x=dest)
                    if key == "x"
                    else model.fill(key, parts[key])
                )
            if dest == "renamed":
                reject(model)
                reject(project(model, model.root.body, start=-1))
                reject(
                    project(model, model.root.body.statements[0].yes.statements[0].body)
                )
            else:
                name = f"classPairOrder{index}"
                defs.append(model.definition(name))
                equations.append(
                    f"example : ({name} basic identityEnv).1 = .error (.returned (.int {expected})) := rfl"
                )
