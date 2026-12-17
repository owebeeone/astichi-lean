"""Name-resolution regressions checked against real Astichi materialization."""

from astichi_lean import compile_fragment as compile_piece, project, Unsupported


def materialize(astichi, root, middle, leaf=None):
    builder = astichi.build()
    builder.add.Root(root.bind_identifier(x="renamed"))
    builder.add.Middle(middle)
    builder.Root.a.add.Middle()
    if leaf is not None:
        builder.add.Leaf(leaf)
        builder.Middle.b.add.Leaf()
    return compile_piece(builder.build().to_executable_ast())


def order_actions(root, middle, leaf, **names):
    names = names or dict(x="renamed")
    early = root.bind_identifier(**names)
    partial = root.fill("a", middle)
    inner = middle.fill("b", leaf)
    return (
        lambda: early.fill("a", middle).fill("b", leaf),
        lambda: partial.bind_identifier(**names).fill("b", leaf),
        lambda: early.fill("a", inner),
        lambda: partial.fill("b", leaf).bind_identifier(**names),
        lambda: root.fill("a", inner).bind_identifier(**names),
    )


def orders(root, middle, leaf, **names):
    for action in order_actions(root, middle, leaf, **names):
        yield action()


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
    check_projected_suppliers(astichi, root, host, defs, equations, equal)
    check_sorted(astichi, defs, equations, equal)
    check_signatures(astichi, root)
    check_sort_bindings(astichi, defs, equations, equal)
    check_serialized_binders(astichi, defs, equal)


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


def carrier_orders(a, b, child, **names):
    stage = b.fill("b", child)
    bound = b.bind_identifier(**names)
    yield a.fill("a", bound).fill("b", child)
    yield a.fill("a", bound.fill("b", child))
    yield a.fill("a", stage.bind_identifier(**names))
    yield a.fill("a", b).bind_identifier(**names).fill("b", child)
    yield a.fill("a", b).fill("b", child).bind_identifier(**names)
    yield a.fill("a", stage).bind_identifier(**names)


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
        tree = builder.build().to_executable_ast()
        actual = compile_piece(tree)
        stage = b.fill("b", child)
        defs.extend(
            [
                actual.definition(label + "Tree"),
                b.definition(label + "Middle"),
                stage.definition(label + "Stage"),
            ]
        )
        equal(independent, label + "Stage m k", symbolic=True)
        if label == "directClause":
            branch = compile_piece(tree.body[0].orelse[0])
            defs.append(branch.definition("clauseBranch"))
            defs.append(
                compile_piece(tree.body[0].orelse[0].body[0]).definition(
                    "assignmentTree"
                )
            )
            check_projections(middle, b, child, stage, defs, equations, equal)
        check_overlap(astichi, target, source, row, label, defs, equations, equal)
        check_authored(astichi, target, source, label, defs, equations, equal)
        for i, result in enumerate(carrier_orders(a, b, child, x="renamed")):
            name = f"{label}Order{i}"
            defs.append(result.definition(name))
            equal(name + " m", label + "Tree m")
    equations.append("""
example : (directArgsTree scopeMachine scopeEnv).1 = .error (.returned (.items [.int 10])) := rfl
example : (directClauseTree scopeMachine scopeEnv).2 "value" = some (.items [.int 10]) := rfl
""")


def check_projections(middle, clause, child, stage, defs, equations, equal):
    closed = stage.bind_identifier(x="renamed")
    branch = closed.root.body.branch
    for name, piece in [
        ("assignmentOnly", project(closed, branch.statements[-1].yes)),
        ("branchSlice", project(closed, branch, start=1)),
    ]:
        defs.append(piece.definition(name))
        equal(
            name + " m",
            "assignmentTree m" if name == "assignmentOnly" else "clauseBranch m",
        )
        equations.append(
            f'example : ({name} basic scopeEnv).2 "value" = some (.items [.int 10]) := rfl'
        )
    projected = project(clause, clause.root.body.branch)
    named = compile_piece(middle.tree, function="astichi_elif")
    after = project(stage, stage.root.body.branch)
    defs.append(after.definition("projectedAfter"))
    equal("projectedAfter m k", "directClauseStage m k AstichiLean.skip", symbolic=True)
    for label, source in [("byNode", projected), ("byName", named)]:
        defs.append(source.definition(label + "Open"))
        equal(
            label + "Open m k (forwardOuterLeaf.inScope m k (renameX k))",
            "projectedAfter m k",
            symbolic=True,
        )
        for i, model in enumerate(
            [
                source.bind_identifier(x="renamed").fill("b", child),
                source.fill("b", child).bind_identifier(x="renamed"),
            ]
        ):
            name = f"{label}Projected{i}"
            defs.append(model.definition(name))
            equal(name + " m", "clauseBranch m")
    equations.append(
        'example : (byNameProjected0 basic scopeEnv).2 "value" = some (.items [.int 10]) := rfl'
    )


def check_overlap(astichi, target, source, row, label, defs, equations, equal):
    """An intermediate name can differ from the final explicit read."""
    host = astichi.compile("astichi_import(x)\n" + target)
    carrier = astichi.compile(source.replace("import(x)", "import(y)"))
    leaf = astichi.compile(row.replace("x", "y"))
    actual = materialize(astichi, host, carrier.bind_identifier(y="x"), leaf)
    a, b = map(compile_piece, (host.tree, carrier.tree))
    child = compile_piece(leaf.tree.body[0].value)
    stage = b.fill("b", child)
    label += "Overlap"
    defs.extend(
        [
            actual.definition(label + "Tree"),
            a.definition(label + "Host"),
            stage.definition(label + "Stage"),
        ]
    )
    arg = f'({label}Stage.inScope m "renamed" (fun n => if n = "y" then "x" else n))'
    if b.arguments:
        arg += ".keywords"
    equal(label + 'Host m "renamed" ' + arg, label + "Tree m")
    state = (
        ".1 = .error (.returned (.items [.int 23]))"
        if b.arguments
        else '.2 "value" = some (.items [.int 23])'
    )
    equations.append(f"example : ({label}Tree scopeMachine scopeEnv){state} := rfl")
    for spelling in ["x", "renamed"]:
        for result in carrier_orders(
            a.bind_identifier(x="renamed"), b, child, y=spelling
        ):
            try:
                result.definition()
            except Unsupported as e:
                if "ambiguous carrier binding" not in str(e):
                    raise
            else:
                raise AssertionError("accepted ambiguous carrier chain")


def check_projected_suppliers(astichi, root, host, defs, equations, equal):
    """A block resets ordinary names but retains explicit suppliers for future fills."""
    leaf = astichi.compile("astichi_pass(x)+1")
    child = compile_piece(leaf.tree.body[0].value)
    defs.append(child.definition("projectRead"))
    for label, prefix in (("insertedBody", ""), ("insertedBranch", "if True: ")):
        middle = astichi.compile(prefix + "return astichi_hole(b)")
        mid = compile_piece(middle.tree)
        stage = host.fill("a", mid)
        bound = stage.bind_identifier(x="renamed")

        def select(piece):
            block = piece.root.body.statements[1].inserted[0].body
            return project(piece, block.statements[0].yes if prefix else block)

        builder = astichi.build()
        builder.add.Root(root.bind_identifier(x="renamed"))
        builder.add.Middle(middle)
        builder.add.Leaf(leaf)
        builder.Root.a.add.Middle()
        builder.Middle.b.add.Leaf()
        tree = builder.build().to_executable_ast()
        actual = compile_piece(tree.body[0].body[0] if prefix else tree.body[0])
        defs.append(actual.definition(label + "Tree"))
        defs.append(select(bound).definition(label + "Open"))
        equal(f'{label}Open m (projectRead.operand m "renamed")', label + "Tree m")
        for i, model in enumerate(
            (
                select(bound).fill("b", child),
                select(bound.fill("b", child)),
                select(stage).fill("b", child).bind_identifier(x="renamed"),
                select(stage.fill("b", child)).bind_identifier(x="renamed"),
            )
        ):
            if not model.closed:
                raise AssertionError((model.holes, model.issues))
            defs.append(model.definition(label + str(i)))
            equal(label + str(i) + " m", label + "Tree m")
        equations.append(
            f"example : ({label}0 basic scopeEnv).1 = .error (.returned (.int 23)) := rfl"
        )
        plain = select(bound).fill("b", "x+1")
        defs.append(plain.definition(label + "Plain"))
        equations.append(
            f"example : ({label}Plain basic scopeEnv).1 = .error (.returned (.int 12)) := rfl"
        )


def check_sorted(astichi, defs, equations, equal):
    for label, source, destination, flag in [
        ("sort", "sorted", "renamed", None),
        ("reverseSort", "ordering", "sorted", None),
        ("passSort", "f", "sorted", ""),
        ("explicitSort", "f", "sorted", ",outer_bind=True"),
        ("serializedSort", "f", "sorted", ",bound=True"),
        ("passCall", "sorted", "renamed", ""),
        ("explicitCall", "sorted", "renamed", ",outer_bind=True"),
        ("serializedCall", "sorted", "renamed", ",bound=True"),
    ]:
        marker = f"astichi_import({source})\n"
        root = astichi.compile(marker + "astichi_hole(a)")
        middle = astichi.compile(marker + "return astichi_hole(b)")
        callee = source if flag is None else f"astichi_pass({source}{flag})"
        leaf = astichi.compile(f"{callee}([], key=lambda v:v.rank)")
        names = {source: destination}
        builder = astichi.build()
        builder.add.Root(root.bind_identifier(**names))
        builder.add.Middle(middle)
        builder.add.Leaf(leaf.bind_identifier(**names) if flag == "" else leaf)
        builder.Root.a.add.Middle()
        builder.Middle.b.add.Leaf()
        actual = compile_piece(builder.build().to_executable_ast())
        a, b = map(compile_piece, (root.tree, middle.tree))
        child = compile_piece(leaf.tree.body[0].value)
        defs.extend(
            [
                a.definition(label + "Root"),
                b.definition(label + "Middle"),
                child.definition(label + "Leaf"),
                b.fill("b", child).definition(label + "Stage"),
                actual.definition(label + "Tree"),
            ]
        )
        equations.append(
            f'def {label}Names (n : String) := if n = "{source}" then "{destination}" else n'
        )
        staged = f'{label}Stage.inScope m "{destination}" {label}Names'
        extra = "" if flag is None else f' "{destination}"'
        equal(
            f'{label}Middle m "{destination}" ({label}Leaf.inScope m{extra} {label}Names)',
            staged,
        )
        equal(f'{label}Root m "{destination}" ({staged})', label + "Tree m")
        if flag is not None:
            expected = "reverseSortTree" if destination == "sorted" else "sortTree"
            equal(label + "Tree m", expected + " m")
        for i, assembled in enumerate(orders(a, b, child, **names)):
            name = f"{label}Order{i}"
            defs.append(assembled.definition(name))
            equal(name + " m", label + "Tree m")
    equations.append("""
def trackingSort : Machine Locals := { basic with
  readVar := fun key s => (.ok (.text key),fun k => if k = "seen" then some (.text key) else s k)
  closure := fun _ _ _ _ => pureE .nil
  invokeNamed := fun fn _ _ => pureE fn }
example : (reverseSortOrder0 basic (fun _ => none)).1 = .error (.returned (.items [])) := by
  change (reverseSortTree basic (fun _ => none)).1 = _
  simp [reverseSortTree, sortedBy, bindE, pureE, evalAll, basic, stop]
example : (reverseSortOrder4 trackingSort (fun _ => none)).2 "seen" = none := rfl
example : (sortOrder0 basic (fun _ => none)).1 = .error (.unsupported "unbound renamed") := rfl
example : (sortOrder4 trackingSort scopeEnv).1 = .error (.returned (.text "renamed")) := rfl
example : (sortOrder4 trackingSort scopeEnv).2 "seen" = some (.text "renamed") := rfl
""")


def check_authored(astichi, target, source, label, defs, equations, equal):
    host = astichi.compile("astichi_import(x)\n" + target)
    leaf = astichi.compile("astichi_pass(y,outer_bind=True)+1")
    child = compile_piece(leaf.tree.body[0].value)
    payload = source.replace("import(x)", "import(y)")
    kw = label == "directArgs"
    for suffix, replacement in [
        ("Row", "[astichi_hole(b) for y in [9]]"),
        ("Read", "astichi_hole(b),w=y" if kw else "astichi_hole(b)+y"),
    ]:
        prefix = label + suffix
        carrier = astichi.compile(payload.replace("astichi_hole(b)", replacement))
        actual = materialize(astichi, host, carrier.bind_identifier(y="x"), leaf)
        stage = compile_piece(carrier.tree).fill("b", child)
        defs.extend(
            [stage.definition(prefix + "Stage"), actual.definition(prefix + "Tree")]
        )
        arg = (
            f'({prefix}Stage.inScope m "renamed" (fun n => if n = "y" then "x" else n))'
        )
        if kw:
            arg += ".keywords"
        equal(f'{label}OverlapHost m "renamed" ' + arg, prefix + "Tree m")
    if kw:
        equations.append("""
def sumKeywords : Machine Locals := { scopeMachine with
  invokeNamed := fun _ _ args => match args with
    | [("v", .int v),("w", .int w)] => pureE (.int (v+w))
    | _ => unknown "keyword pair" }
example : (directArgsReadTree sumKeywords scopeEnv).1 = .error (.returned (.int 34)) := rfl
example : (directArgsRowTree scopeMachine scopeEnv).1 = .error (.returned (.items [.int 23])) := rfl
""")
    else:
        equations.append("""
example : (directClauseReadTree basic scopeEnv).2 "value" = some (.int 34) := rfl
example : (directClauseRowTree basic scopeEnv).2 "value" = some (.items [.int 23]) := rfl
""")


def check_signatures(astichi, root):
    """A late rename can turn a valid lambda into an invalid one."""
    middle = astichi.compile("astichi_import(x)\nreturn astichi_hole(b)")
    a, b = map(compile_piece, (root.tree, middle.tree))
    leaf = astichi.compile("lambda x,renamed:x")
    c = compile_piece(leaf.tree.body[0].value)

    def duplicate(action):
        try:
            action()
        except ValueError as exc:
            if "duplicate parameter" not in str(
                exc
            ) and "duplicate final parameter" not in str(exc):
                raise
        else:
            raise AssertionError("accepted duplicate lambda parameter")

    duplicate(lambda: materialize(astichi, root, middle, leaf))
    for action in order_actions(a, b, c):
        duplicate(action)
    if not all(result.closed for result in orders(a, b, c, x="other")):
        raise AssertionError("distinct parameters must remain valid")


def check_sort_bindings(astichi, defs, equations, equal):
    """An independent host sees supplied names and argument lanes at application."""

    def executable(host, child=None):
        builder = astichi.build()
        builder.add.Host(host)
        if child is not None:
            builder.add.Child(child)
            builder.Host.a.add.Child()
        return compile_piece(builder.build().to_executable_ast())

    for label, spec, slot, values in (
        ("receiver", "key=lambda v:astichi_pass(x).rank", "x", ("v", "other")),
        ("keyword", "kw__astichi_arg__=lambda v:v.rank", "kw", ("key", "other")),
        ("binder", "key=lambda k__astichi_arg__:k__astichi_arg__.rank", "k", ("v",)),
        ("attribute", "key=lambda v:v.astichi_ref(external=k)", "k", ("rank", "other")),
    ):
        raw = astichi.compile(f"return sorted([], {spec})")
        host = compile_piece(raw.tree)
        defs.append(host.definition(label + "Input"))
        for i, value in enumerate(values):
            applied = f'{label}Input m "{value}"'

            def bind(piece):
                if label == "attribute":
                    return piece.bind(**{slot: value})
                return piece.bind_identifier(**{slot: value})

            if label == "attribute":
                applied = f'{label}Input m (.text "{value}")'
            name = label + str(i)
            defs.extend(
                [
                    bind(host).definition(name),
                    executable(bind(raw)).definition(name + "Tree"),
                ]
            )
            equal(applied, name + "Tree m")
            equal(name + " m", name + "Tree m")
            if i == 0:
                equal(applied, "reverseSortTree m")
            elif label != "attribute":
                equations.append(
                    f'example : ({name} basic (fun _ => none)).1 = .error (.unsupported "unbound sorted") := rfl'
                )

    empty = astichi.compile("astichi_funcargs()")
    for label, slot, arg in (
        ("emptyPos", "*", "[]"),
        ("emptyKw", "**", "[]"),
        ("emptyBoth", "", "(Arguments.mk [] [])"),
    ):
        root = astichi.compile(
            f"astichi_import(f)\nreturn f([], {slot}astichi_hole(a), key=lambda v:v.rank)"
            if slot != "**"
            else "astichi_import(f)\nreturn f([],key=lambda v:v.rank,**astichi_hole(a))"
        )
        open_host = compile_piece(root.tree)
        child = compile_piece(empty.tree)
        defs.append(open_host.definition(label + "Host"))
        defs.append(
            executable(root.bind_identifier(f="sorted"), empty).definition(
                label + "Tree"
            )
        )
        equal(f'{label}Host m "sorted" {arg}', label + "Tree m")
        for i, model in enumerate(
            (
                open_host.fill("a", child).bind_identifier(f="sorted"),
                open_host.bind_identifier(f="sorted").fill("a", child),
            )
        ):
            defs.append(model.definition(label + str(i)))
            equal(label + str(i) + " m", label + "Tree m")

    for label, slot in (("opaqueKw", "**"), ("opaqueBoth", "")):
        host = compile_piece(f"return sorted([],{slot}astichi_hole(a))")
        payload = compile_piece("astichi_funcargs(key=lambda v:v.rank)")
        defs.extend(
            [host.definition(label + "Host"), payload.definition(label + "Args")]
        )
        part = ".keywords" if slot else ""
        equations.append(
            f'example : ({label}Host basic ({label}Args basic){part} scopeEnv).1 = .error (.unsupported "opaque sort key") := rfl'
        )
        try:
            host.fill("a", payload).definition()
        except Unsupported as exc:
            if "opaque sort key" not in str(exc):
                raise
        else:
            raise AssertionError("accepted opaque sort specialization")

    for label, callee, binding in (
        ("spreadSort", "sorted", {}),
        ("spreadRename", "f__astichi_arg__", {"f": "sorted"}),
        ("spreadOther", "f__astichi_arg__", {"f": "g"}),
    ):
        source = astichi.compile(
            f"def test(*args): return {callee}(*args, **astichi_hole(a))"
        )
        host = compile_piece(source.tree)
        result = executable(
            source.bind_identifier(**binding) if binding else source, empty
        )
        defs.extend(
            [host.definition(label + "Host"), result.definition(label + "Tree")]
        )
        args = f' "{binding["f"]}"' if binding else ""
        equal(f"{label}Host m{args} []", label + "Tree m")
        for i, model in enumerate(
            (
                host.fill("a", compile_piece(empty.tree)).bind_identifier(**binding),
                host.bind_identifier(**binding).fill("a", compile_piece(empty.tree)),
            )
        ):
            defs.append(model.definition(label + str(i)))
            equal(label + str(i) + " m", label + "Tree m")


def check_serialized_binders(astichi, defs, equal):
    """The standalone spelling can still be replaced by a parent."""
    root = astichi.compile("astichi_import(renamed)\nastichi_hole(a)")
    for label, fn, payload in [
        (
            "serializedParam",
            "def fn(b__astichi_param_hole__): return x",
            "def astichi_params(renamed): pass",
        ),
        ("serializedAssign", "def fn():\n astichi_hole(b)\n return x", "renamed=1"),
    ]:
        middle = astichi.compile("astichi_import(x)\n" + fn).bind_identifier(
            x="renamed"
        )
        leaf = astichi.compile(payload)
        a, b, c = map(compile_piece, (root.tree, middle.tree, leaf.tree))
        stage = b.fill("b", c)
        for piece in (stage, project(stage, stage.root.body.statements[-1].body)):
            try:
                piece.definition()
            except Unsupported as exc:
                if "shadowed boundary name" not in str(exc):
                    raise
            else:
                raise AssertionError("serialized collision went undetected")
        builder = astichi.build()
        builder.add.Root(root.bind_identifier(renamed="other"))
        builder.add.Middle(middle)
        builder.add.Leaf(leaf)
        builder.Root.a.add.Middle()
        builder.Middle.b.add.Leaf()
        actual = compile_piece(builder.build().to_executable_ast())
        defs.append(actual.definition(label + "Tree"))
        for i, result in enumerate(orders(a, b, c, renamed="other")):
            defs.append(result.definition(label + str(i)))
            equal(label + str(i) + " m", label + "Tree m")
