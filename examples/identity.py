"""Compare statement binding identities with real Astichi materialization."""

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
example : (importSeparateSelected1 basic scopeEnv).1 = .error (.returned (.int 11)) := rfl
example : (importSeparateNamed0 basic scopeEnv).2 "renamed" = some (.int 5) := rfl
example : (importLoopNamed1 basic scopeEnv).2 "z" = some (.int 5) := rfl
example : (importDirectNamed1 basic scopeEnv).1 = .error (.returned (.int 5)) := rfl
""")
