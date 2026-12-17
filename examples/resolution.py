"""Name-resolution regressions checked against real Astichi materialization."""

from astichi_lean import compile_fragment as compile_piece


def materialize(astichi, root, middle, leaf=None):
    builder = astichi.build()
    builder.add.Root(root.bind_identifier(x="renamed"))
    builder.add.Middle(middle)
    builder.Root.a.add.Middle()
    if leaf is not None:
        builder.add.Leaf(leaf)
        builder.Middle.b.add.Leaf()
    return compile_piece(builder.build().to_executable_ast())


def orders(root, middle, leaf):
    early = root.bind_identifier(x="renamed")
    partial = root.fill("a", middle)
    inner = middle.fill("b", leaf)
    yield early.fill("a", middle).fill("b", leaf)
    yield partial.bind_identifier(x="renamed").fill("b", leaf)
    yield early.fill("a", inner)
    yield partial.fill("b", leaf).bind_identifier(x="renamed")
    yield root.fill("a", inner).bind_identifier(x="renamed")


def check_resolution(astichi, defs, equations):
    """Compare open application, intermediate application and completed trees."""
    root = astichi.compile("astichi_import(x)\nastichi_hole(a)")
    host = compile_piece(root.tree)
    defs.append(host.definition("resolutionHost"))
    equations.append(
        """def renameX (k n : String) := if n = "x" then k else n
def exceptionEnv : Locals := fun n => if n = "error" then some (.obj 7) else scopeEnv n"""
    )

    def equal(left, right, *, symbolic=False):
        key = " (k : String)" if symbolic else ""
        equations.append(
            f"example {{S : Type}} (m : Machine S){key} : {left} = {right} := rfl"
        )

    def chain(
        label,
        parent,
        middle,
        leaf,
        independent,
        *,
        header=False,
        block=False,
        forwarded=False,
    ):
        actual = materialize(astichi, parent, middle, leaf)
        r = compile_piece(parent.tree)
        m = compile_piece(middle.tree.body[0].value if header else middle.tree)
        l = compile_piece(leaf.tree if block else leaf.tree.body[0].value)
        stage = m.fill("b", l)
        defs.extend(
            [
                r.definition(label + "Root"),
                m.definition(label + "Middle"),
                l.definition(label + "Leaf"),
                stage.definition(label + "Stage"),
                actual.definition(label + "Tree"),
            ]
        )
        if header:
            equal(
                f"{label}Middle m ({label}Leaf.operand m k)",
                f"{label}Stage m k",
                symbolic=True,
            )
            inputs = {"a": f'({label}Stage.operand m "renamed")', "x": '"renamed"'}
            full = f"{label}Root m " + " ".join(inputs[h.name] for h in r.holes)
        else:
            staged = (
                f"{label}Stage.inScope m k (renameX k)"
                if forwarded
                else f"{label}Stage m k"
            )
            equal(independent.format(p=label), staged, symbolic=True)
            arg = (
                f'{label}Stage.inScope m "renamed" (renameX "renamed")'
                if forwarded
                else f'{label}Stage m "renamed"'
            )
            full = f'{label}Root m "renamed" ({arg})'
        equal(full, label + "Tree m")
        for i, result in enumerate(orders(r, m, l)):
            if not result.closed:
                raise ValueError(
                    f"{label} order {i} left {result.holes} or {result.issues}"
                )
            name = f"{label}Order{i}"
            defs.append(result.definition(name))
            equal(name + " m", label + "Tree m")

    chain(
        "aliasCase",
        root,
        astichi.compile(
            "astichi_import(x,bound=True)\ntry: raise error\nexcept BaseException as x: astichi_hole(b)"
        ),
        astichi.compile("return astichi_pass(x,outer_bind=True)"),
        "{p}Middle m k ({p}Leaf m k)",
        block=True,
    )
    equations.append("""
example : (aliasCaseOrder0 basic exceptionEnv).1 = .error (.returned (.int 22)) := rfl
example : (aliasCaseOrder0 basic exceptionEnv).2 "x" = none := rfl
example : (aliasCaseOrder0 basic exceptionEnv).2 "renamed" = some (.int 22) := rfl
""")

    loop = astichi.compile("astichi_import(y)\nfor y,z in [(1,2)]: return y")
    bound = loop.bind_identifier(y="x")
    unpack = compile_piece(bound.tree)
    builder = astichi.build()
    builder.add.Loop(bound)
    defs.extend(
        [
            compile_piece(loop.tree).definition("unpackOpen"),
            unpack.definition("unpackBound"),
            compile_piece(builder.build().to_executable_ast()).definition(
                "unpackStandalone"
            ),
            materialize(astichi, root, bound).definition("unpackTree"),
            host.bind_identifier(x="renamed")
            .fill("a", unpack)
            .definition("unpackEarly"),
            host.fill("a", unpack)
            .bind_identifier(x="renamed")
            .definition("unpackLate"),
        ]
    )
    equal("unpackOpen m k", "unpackBound m k", symbolic=True)
    equal('unpackBound m "x"', "unpackStandalone m")
    equal('resolutionHost m "renamed" (unpackBound m "renamed")', "unpackTree m")
    for name in ["unpackEarly", "unpackLate"]:
        equal(name + " m", "unpackTree m")
    equations.append("""
example : (unpackStandalone basic scopeEnv).1 = .error (.returned (.int 1)) := rfl
example : (unpackEarly basic scopeEnv).1 = .error (.returned (.int 1)) := rfl
example : (unpackLate basic scopeEnv).2 "renamed" = some (.int 1) := rfl
example : (unpackLate basic scopeEnv).2 "z" = some (.int 2) := rfl
example : (unpackLate basic scopeEnv).2 "x" = some (.int 11) := rfl
""")

    for label, template in [
        ("baseCase", "class Cl(astichi_hole(a)):\n    astichi_import(x)\n    pass"),
        (
            "decoratorCase",
            "@astichi_hole(a)\nclass Cl:\n    astichi_import(x)\n    pass",
        ),
    ]:
        chain(
            label,
            astichi.compile(template),
            astichi.compile("astichi_hole(b).__base__"),
            astichi.compile("astichi_pass(x).Base"),
            "",
            header=True,
        )

    row = "[astichi_pass(x,outer_bind=True)+1 for x in [9]]"
    for variant, leaf in [
        ("Outer", astichi.compile(row)),
        ("Serialized", astichi.compile(row.replace("outer_bind", "bound"))),
        (
            "Bound",
            astichi.compile(row.replace("x,outer_bind=True", "y")).bind_identifier(
                y="x"
            ),
        ),
    ]:
        for kind, marker in [
            ("transparent", ""),
            ("forward", "astichi_import(x,outer_bind=True)\n"),
            ("ordinary", "astichi_import(x)\n"),
        ]:
            label = kind + variant
            chain(
                label,
                root,
                astichi.compile(marker + "return astichi_hole(b)"),
                leaf,
                (
                    "{p}Middle m k ({p}Leaf.inScope m k (renameX k))"
                    if marker
                    else "{p}Middle m ({p}Leaf.operand m k)"
                ),
                forwarded=kind == "ordinary",
            )
            expected = 10 if marker else 23
            equations.append(
                f"example : ({label}Order0 basic scopeEnv).1 = .error (.returned (.items [.int {expected}])) := rfl"
            )

    # Parameter contributions preserve their own keys even inside an
    # importing shell. Inspect the actual default supplied to the closure.
    chain(
        "paramCase",
        root,
        astichi.compile("astichi_import(x)\ndef fn(b__astichi_param_hole__): return k"),
        astichi.compile(f"def astichi_params(k={row}): pass"),
        "{p}Middle m k ({p}Leaf m k)",
        block=True,
        forwarded=True,
    )
    equations.append("""
def defaultMachine : Machine Locals := { basic with
  closure := fun _ ps _ _ => match ps with
    | [⟨_, "k", some v⟩] => pureE v
    | _ => unknown "expected one default" }
example : (paramCaseOrder0 defaultMachine scopeEnv).2 "fn" = some (.items [.int 23]) := rfl
example {S : Type} (m : Machine S) (k : String) :
    paramCaseLeaf.inScope m k (renameX k) = paramCaseLeaf m k := rfl
""")
    spelling = astichi.compile("def astichi_params(x): pass")
    fn = astichi.compile("astichi_import(x)\ndef fn(b__astichi_param_hole__): pass")
    defs.extend(
        [
            materialize(astichi, root, fn, spelling).definition("spellingTree"),
            host.fill("a", compile_piece(fn.tree))
            .bind_identifier(x="renamed")
            .fill("b", compile_piece(spelling.tree))
            .definition("spellingModel"),
        ]
    )
    equal("spellingModel m", "spellingTree m")

    check_wrappers(astichi, root, row, defs, equations, equal)
    check_carriers(astichi, row, defs, equations, equal)


def check_wrappers(astichi, root, row, defs, equations, equal):
    """Both intermediate groupings retain an enclosing import demand."""
    outer = compile_piece(root.tree).bind_identifier(x="renamed")
    leaf = astichi.compile(row)
    child = compile_piece(leaf.tree.body[0].value)
    for label, wrapper, source, independent in [
        (
            "wrapped",
            "astichi_hole(b)",
            "astichi_import(x)\nreturn astichi_hole(c)",
            "wrappedHost m (wrappedMiddle m k (forwardOuterLeaf.inScope m k (renameX k)))",
        ),
        (
            "wrappedArgs",
            "return f(**astichi_hole(b))",
            "astichi_funcargs(v=astichi_hole(c),__astichi_ph_0__=astichi_import(x))",
            "wrappedArgsHost m (wrappedArgsMiddle m (forwardOuterLeaf.inScope m k (renameX k)) k).keywords",
        ),
    ]:
        parent, middle = map(astichi.compile, (wrapper, source))
        b, c = map(compile_piece, (parent.tree, middle.tree))
        builder = astichi.build()
        builder.add.Root(root.bind_identifier(x="renamed"))
        builder.add.Wrapper(parent)
        builder.add.Middle(middle)
        builder.add.Leaf(leaf)
        builder.Root.a.add.Wrapper()
        builder.Wrapper.b.add.Middle()
        builder.Middle.c.add.Leaf()
        actual = compile_piece(builder.build().to_executable_ast())
        defs.extend(
            [
                actual.definition(label + "Tree"),
                b.definition(label + "Host"),
                c.definition(label + "Middle"),
            ]
        )
        first = b.fill("b", c).fill("c", child)
        second = b.fill("b", c.fill("c", child))
        for suffix, stage in [("Left", first), ("Right", second)]:
            name = label + suffix
            defs.append(stage.definition(name))
            equal(independent, name + ".inScope m k (renameX k)", symbolic=True)
            equal(
                f'resolutionHost m "renamed" ({name}.inScope m "renamed" (renameX "renamed"))',
                label + "Tree m",
            )
        for i, result in enumerate(
            [
                outer.fill("a", b).fill("b", c).fill("c", child),
                outer.fill("a", b.fill("b", c)).fill("c", child),
                outer.fill("a", b).fill("b", c.fill("c", child)),
                outer.fill("a", first),
                outer.fill("a", second),
            ]
        ):
            name = f"{label}Order{i}"
            defs.append(result.definition(name))
            equal(name + " m", label + "Tree m")
        equations.append(
            f"example : ({label}Tree scopeMachine scopeEnv).1 = .error (.returned (.items [.int 10])) := rfl"
        )


def check_carriers(astichi, row, defs, equations, equal):
    """Arguments and conditional clauses apply bindings to the whole payload."""
    leaf = astichi.compile(row)
    child = compile_piece(leaf.tree.body[0].value)
    for label, target, source, independent in [
        (
            "directArgs",
            "return f(**astichi_hole(a))",
            "astichi_funcargs(v=astichi_hole(b),__astichi_ph_0__=astichi_import(x))",
            "directArgsMiddle m (forwardOuterLeaf.inScope m k (renameX k)) k",
        ),
        (
            "directClause",
            "if False: pass\nelif astichi_elif(a): pass",
            "def astichi_elif():\n    astichi_import(x)\n    if True: value=astichi_hole(b)",
            "directClauseMiddle m k (forwardOuterLeaf.inScope m k (renameX k))",
        ),
    ]:
        parent, middle = map(astichi.compile, (target, source))
        a, b = map(compile_piece, (parent.tree, middle.tree))
        builder = astichi.build()
        builder.add.Host(parent)
        builder.add.Carrier(middle.bind_identifier(x="renamed"))
        builder.add.Leaf(leaf)
        builder.Host.a.add.Carrier()
        builder.Carrier.b.add.Leaf()
        actual = compile_piece(builder.build().to_executable_ast())
        stage = b.fill("b", child)
        defs.extend(
            [
                actual.definition(label + "Tree"),
                b.definition(label + "Middle"),
                stage.definition(label + "Stage"),
            ]
        )
        equal(independent, label + "Stage m k", symbolic=True)
        bound = b.bind_identifier(x="renamed")
        for i, result in enumerate(
            (
                a.fill("a", bound).fill("b", child),
                a.fill("a", bound.fill("b", child)),
                a.fill("a", stage.bind_identifier(x="renamed")),
                a.fill("a", b).bind_identifier(x="renamed").fill("b", child),
                a.fill("a", b).fill("b", child).bind_identifier(x="renamed"),
                a.fill("a", stage).bind_identifier(x="renamed"),
            )
        ):
            name = f"{label}Order{i}"
            defs.append(result.definition(name))
            equal(name + " m", label + "Tree m")
    equations.append("""
example : (directArgsTree scopeMachine scopeEnv).1 = .error (.returned (.items [.int 10])) := rfl
example : (directClauseTree scopeMachine scopeEnv).2 "value" = some (.items [.int 10]) := rfl
""")
