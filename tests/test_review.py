"""Counterexamples from the independent implementation review."""

import ast
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from astichi_lean import (
    compile_fragment as compile_piece,
    prelude,
    project,
    Unsupported,
)


class ReviewTests(unittest.TestCase):
    def test_raw_class_import_cannot_guess_authored_references(self):
        for use in (" z=x", " x=5", " pass\ny=x"):
            raw = compile_piece("class C:\n astichi_import(x)\n" + use)
            with self.assertRaisesRegex(Unsupported, "binding snapshot"):
                raw.bind_identifier(x="renamed").definition()

    def test_inserted_class_supply_does_not_forward_shell_ownership(self):
        wrapper = "class C:\n astichi_import(x)\n astichi_hole(b)"
        entry = compile_piece(
            "def fn():\n astichi_hole(a)\n return renamed", function="fn"
        )
        for statement in ("z=x", "x=5"):
            leaf = "astichi_import(x,outer_bind=True)\n" + statement
            cls = compile_piece(wrapper)
            bound = cls.bind_identifier(x="renamed")
            partial = entry.fill("a", cls)
            for case in (
                entry.fill("a", bound.fill("b", leaf)),
                entry.fill("a", bound).fill("b", leaf),
                entry.fill("a", cls.fill("b", leaf).bind_identifier(x="renamed")),
                entry.fill("a", cls.fill("b", leaf)).bind_identifier(x="renamed"),
                partial.bind_identifier(x="renamed").fill("b", leaf),
                partial.fill("b", leaf).bind_identifier(x="renamed"),
            ):
                body = case.root.body
                inner = body.statements[0].inserted[0].body.statements[0].body
                for piece in (
                    case,
                    project(case, inner),
                    project(case, body, start=-1),
                ):
                    with self.assertRaisesRegex(Unsupported, "private binding"):
                        piece.definition()
            partial.fill("b", leaf).bind_identifier(x="other").definition()

    def test_unreachable_class_still_affects_ownership(self):
        host = compile_piece(
            "def fn():\n astichi_hole(a)\n renamed=5\n return astichi_pass(k)",
            function="fn",
        ).bind_identifier(k="renamed")
        part = host.fill(
            "a", "if False:\n class C:\n  astichi_import(x)\n  astichi_hole(b)"
        )
        read = "astichi_import(x,outer_bind=True)\nz=x"
        for piece in (
            part.fill("b", read).bind_identifier(x="renamed"),
            part.bind_identifier(x="renamed").fill("b", read),
        ):
            with self.assertRaisesRegex(Unsupported, "private binding"):
                piece.definition()
        part.fill("b", read).bind_identifier(x="other").definition()

    def test_late_binding_rechecks_excluded_reads(self):
        fn = compile_piece(
            "def fn():\n astichi_import(x,outer_bind=True)\n astichi_hole(a)"
            "\n renamed=5\n return astichi_pass(k)",
            function="fn",
        ).bind_identifier(k="renamed")
        body = fn.fill("a", "if False: astichi_hole(b)").fill(
            "b", "astichi_import(x,outer_bind=True)\nz=x"
        )
        outer = compile_piece("astichi_import(x)\nastichi_hole(f)")
        tail = project(body, body.root.body, start=-2)
        for part in (body, tail, project(tail, tail.root.body)):
            for case in (
                outer.bind_identifier(x="renamed").fill("f", part),
                outer.fill("f", part).bind_identifier(x="renamed"),
            ):
                with self.assertRaisesRegex(Unsupported, "private binding"):
                    case.definition()
            outer.fill("f", part).bind_identifier(x="other").definition()

    def test_scalar_path(self):
        child = compile_piece(ast.parse("2/3", mode="eval"), origin="insert")
        result = compile_piece("return astichi_hole(body)").fill("body", child)
        self.assertEqual(result.issues[0].path, ("body",))
        with self.assertRaisesRegex(Unsupported, "body / insert:1:1"):
            result.definition()

    def test_nested_binding(self):
        child = "return astichi_pass(x,outer_bind=True)"
        target = compile_piece(
            "def fn():\n    astichi_import(x)\n    astichi_hole(body)"
        )
        for filled in (
            target.fill("body", child).bind_identifier(x="other"),
            target.bind_identifier(x="other").fill("body", child),
        ):
            self.assertTrue(filled.closed)
            self.assertIn('readVar "other"', filled.definition())
        layered = compile_piece(
            "astichi_import(x)\ndef fn():\n    astichi_import(y)\n    astichi_hole(body)"
        )
        filled = layered.fill("body", child).bind_identifier(x="other", y="extra")
        self.assertIn('readVar "other"', filled.definition())
        for shadow in (
            "def fn(x):\n    return x",
            "def fn():\n    x = 1\n    return x",
        ):
            result = compile_piece(
                f"astichi_import(x)\n{shadow}\nreturn x"
            ).bind_identifier(x="other")
            with self.assertRaisesRegex(Unsupported, "shadowed boundary name"):
                result.definition()

    def test_conflicting_ancestor_bindings(self):
        outer = compile_piece("astichi_import(x)\nastichi_hole(mid)")
        mid = compile_piece("astichi_import(x)\nreturn x+astichi_hole(b)", origin="mid")
        other = mid.bind_identifier(x="other")
        read = "astichi_pass(x,outer_bind=True)+1"
        for value in (
            outer.bind_identifier(x="renamed").fill("mid", other).fill("b", read),
            outer.fill("mid", other.fill("b", read)).bind_identifier(x="renamed"),
        ):
            self.assertFalse(value.closed)
            self.assertEqual(value.issues[0].path, ("mid",))
            with self.assertRaisesRegex(Unsupported, "conflicting nested bindings"):
                value.definition()
        # An open host can still be completed with a matching rename.
        matching = outer.fill("mid", other.fill("b", read)).bind_identifier(x="other")
        self.assertTrue(matching.closed)
        self.assertEqual(matching.definition().count('readVar "other"'), 2)
        siblings = compile_piece("astichi_hole(a)\nastichi_hole(b)")
        direct = compile_piece("astichi_import(x)\nreturn x")
        siblings = siblings.fill("a", direct.bind_identifier(x="one")).fill(
            "b", direct.bind_identifier(x="two")
        )
        self.assertTrue(siblings.closed)

    def test_string_declarations_keep_explicit_identifier_slots(self):
        for kind in ("def x():", "class x:"):
            piece = compile_piece(f"astichi_import(x)\n{kind} pass")
            literal = piece.bind_identifier(x="other")
            self.assertEqual(literal.root.body.statements[1].name, "x")
            slot = compile_piece(kind.replace(" x", " x__astichi_arg__") + " pass")
            self.assertEqual([h.name for h in slot.holes], ["x"])
            self.assertTrue(slot.bind_identifier(x="other").closed)

    def test_unpacked_import_requires_flat_name_targets(self):
        for target in ("x, (y, z)", "x, *rest", "owner.x, y"):
            loop = compile_piece(f"astichi_import(x)\nfor {target} in rows: pass")
            with self.assertRaisesRegex(Unsupported, "unsupported For"):
                loop.bind_identifier(x="other").definition()

    def test_imported_exception_filter_cannot_be_specialized_as_catch_all(self):
        root = compile_piece("astichi_import(BaseException)\nastichi_hole(a)")
        for alias in ("x", "BaseException"):
            body = (
                "astichi_import(BaseException,outer_bind=True)\n"
                f"try: raise error\nexcept BaseException as {alias}: return 22"
            )
            middle = compile_piece(body)
            for part in (
                middle,
                root.fill("a", middle).bind_identifier(BaseException="ValueError"),
                root.bind_identifier(BaseException="TypeError").fill("a", middle),
            ):
                with self.assertRaisesRegex(Unsupported, "renamable exception filter"):
                    part.definition()
        with self.assertRaisesRegex(Unsupported, "unsupported Try"):
            compile_piece("try: raise error\nexcept ValueError as x: return 22").lean()

    def test_key_lambda_shadowing_precedes_call_selection(self):
        for callee in ("f", "sorted", "astichi_pass(f,outer_bind=True)"):
            source = f"astichi_import(x)\nreturn {callee}([], key=lambda x:x.rank)"
            clash = compile_piece(source).bind_identifier(x="renamed")
            with self.assertRaisesRegex(Unsupported, "shadowed boundary name"):
                clash.definition()
            clean = source.replace("lambda x:x.", "lambda v:v.")
            compile_piece(clean).bind_identifier(x="renamed").definition()

        renamed = compile_piece("astichi_import(f)\nreturn f([], key=lambda x:x.rank)")
        with self.assertRaisesRegex(Unsupported, "shadowed boundary name"):
            renamed.bind_identifier(f="x").definition()

    def test_live_declaration_binders(self):
        def select(piece):
            return project(piece, piece.root.body.statements[-1].body)

        for declaration, insert in [
            (
                "def fn(a__astichi_param_hole__): return x",
                "def astichi_params(renamed): pass",
            ),
            ("def fn():\n astichi_hole(a)\n return x", "renamed=5"),
        ]:
            host = compile_piece("astichi_import(x)\n" + declaration)
            partial = host.fill("a", insert)
            bound = host.bind_identifier(x="renamed")
            cases = [
                partial.bind_identifier(x="renamed"),
                bound.fill("a", insert),
                select(partial).bind_identifier(x="renamed"),
            ]
            if "param_hole" not in declaration:
                cases.append(select(bound).fill("a", insert))
            for result in cases:
                with self.assertRaisesRegex(Unsupported, "shadowed boundary name"):
                    result.definition()
            for result in cases[:2]:
                with self.assertRaisesRegex(Unsupported, "shadowed boundary name"):
                    select(result).definition()
            select(partial.bind_identifier(x="other")).definition()

    def test_private_destination_capture(self):
        source = "def fn():\n astichi_import(x)\n astichi_hole(a)\n return renamed"

        def last(piece):
            return project(piece, piece.root.body, start=-1)

        outer = compile_piece(source, function="fn")
        for writer in (
            "renamed=5\nz=astichi_pass(x,outer_bind=True)",
            "for renamed in [5]: z=renamed",
            "if True: renamed=5",
        ):
            partial = outer.fill("a", writer)
            for case in (
                last(partial).bind_identifier(x="renamed"),
                last(partial.bind_identifier(x="renamed")),
                last(last(partial)).bind_identifier(x="renamed"),
            ):
                with self.assertRaisesRegex(Unsupported, "private binding"):
                    case.definition()

    def test_binding_identity_survives_nested_projection(self):
        raw = "def fn():\n astichi_import(x)\n astichi_hole(a)\n return renamed"
        top = compile_piece(raw, function="fn")
        wrapper = "if True: astichi_hole(b)"
        stage = top.fill("a", wrapper)
        body = stage.root.body.statements[1].inserted[0].body.statements[0].yes
        for part in (stage, project(stage, body)):
            private = part.fill("b", "renamed=5\nz=renamed")
            with self.assertRaisesRegex(Unsupported, "private binding"):
                private.bind_identifier(x="renamed").definition()
            for marker in ("x", "x,bound=True", "x,outer_bind=True"):
                public = part.fill("b", f"astichi_import({marker})\nx=1")
                with self.assertRaisesRegex(Unsupported, "private binding"):
                    public.bind_identifier(x="renamed").definition()
            part.fill("b", "other=1\nz=other").bind_identifier(x="renamed").definition()

        linked = top.fill("a", "astichi_import(x,outer_bind=True)\n" + wrapper)
        branch = linked.root.body.statements[1].inserted[0].body.statements[1].yes
        for part in (linked, project(linked, branch)):
            for marker in ("x", "x,bound=True", "x,outer_bind=True"):
                writer = part.fill("b", f"astichi_import({marker})\nx=1")
                writer.bind_identifier(x="renamed").definition()

    def test_private_reads_and_bound_pass_have_distinct_provenance(self):
        source = "def fn():\n astichi_import(x)\n astichi_hole(a)\n return renamed"
        root = compile_piece(source, function="fn").bind_identifier(x="renamed")
        for read in ("renamed", "slot__astichi_arg__", "lambda renamed: 0"):
            child = compile_piece("z=" + read)
            if child.holes:
                child = child.bind_identifier(slot="renamed")
            with self.assertRaisesRegex(Unsupported, "private binding"):
                root.fill("a", child).definition()
        passed = compile_piece("z=astichi_pass(x)").bind_identifier(x="renamed")
        root.fill("a", passed).definition()

    def test_projected_child_tracks_own_supplier(self):
        outer = compile_piece("def fn(): astichi_hole(a)", function="fn")
        stage = outer.fill("a", "astichi_import(y)\ny=1\nastichi_hole(b)")
        block = stage.root.body.statements[0].inserted[0].body
        projected = project(stage, block, start=-1)
        guarded = projected.fill("b", "return renamed+1")
        guarded.bind_identifier(y="other").definition()
        with self.assertRaisesRegex(Unsupported, "private binding"):
            guarded.bind_identifier(y="renamed").definition()

    def test_excluded_statement_still_binds_function_local(self):
        source = "astichi_import(x)\ndef fn():\n astichi_hole(a)\n return x"

        def last(piece):
            return project(piece, piece.root.body, start=-1)

        for selector in (None, "fn"):
            raw = compile_piece(source, function=selector)
            partial = raw.fill("a", "renamed=5")
            if selector is None:
                partial = project(partial, partial.root.body.statements[-1].body)
            for sliced in (
                last(partial).bind_identifier(x="renamed"),
                last(partial.bind_identifier(x="renamed")),
            ):
                with self.assertRaisesRegex(Unsupported, "shadowed boundary name"):
                    sliced.definition()
                with self.assertRaisesRegex(Unsupported, "shadowed boundary name"):
                    last(sliced).definition()
            last(partial).bind_identifier(x="other").definition()

    def test_local_import_uses_source_for_shadowing(self):
        for signature, statement, payload in [
            ("a__astichi_param_hole__", "", "def astichi_params(x): pass"),
            ("", "astichi_hole(a)\n ", "x=5"),
        ]:
            source = f"def fn({signature}):\n astichi_import(x)\n {statement}return x"
            host = compile_piece(source)
            for piece in (
                host.fill("a", payload).bind_identifier(x="renamed"),
                host.bind_identifier(x="renamed").fill("a", payload),
            ):
                with self.assertRaisesRegex(Unsupported, "shadowed boundary name"):
                    piece.definition()
                with self.assertRaisesRegex(Unsupported, "shadowed boundary name"):
                    project(piece, piece.root.body.statements[0].body).definition()
            host.fill("a", payload.replace("x", "other")).bind_identifier(
                x="renamed"
            ).definition()
            if not signature:
                with self.assertRaisesRegex(Unsupported, "private binding"):
                    host.fill("a", "renamed=5").bind_identifier(
                        x="renamed"
                    ).definition()
        for param in ("x", "k__astichi_arg__"):
            src = f"def fn({param}):\n astichi_import(x)\n return x"
            names = {} if param == "x" else {"k": "x"}
            with self.assertRaisesRegex(Unsupported, "shadowed boundary name"):
                compile_piece(src).bind_identifier(x="renamed", **names).definition()

    def test_pass_supplier_forwarding_is_refused_in_both_orders(self):
        # Astichi lets the host's bound pass redirect the child's read of x.
        # Source alone cannot follow that, so it must not publish a model.
        def assemble(order, host_target="renamed", child_target="x"):
            host = compile_piece("v = astichi_pass(x)\nastichi_hole(a)", origin="host")
            child = compile_piece("return astichi_pass(slot)", origin="child")
            child = child.bind_identifier(slot=child_target)
            if order == "bind first":
                return host.bind_identifier(x=host_target).fill("a", child)
            return host.fill("a", child).bind_identifier(x=host_target)

        for order in ("bind first", "fill first"):
            whole = assemble(order)
            self.assertIn("composition observer", " ".join(i.reason for i in whole.issues))
            with self.assertRaises(Unsupported):
                whole.definition("forwarded")
            # A read of another name, or a host pass that keeps its name, forwards nothing.
            for options in (dict(child_target="other"), dict(host_target="x")):
                control = assemble(order, **options)
                self.assertEqual(control.issues, ())
                self.assertIn("readVar", control.definition("control"))

    def test_discarded_fallback_binders(self):
        piece = compile_piece(
            "def fn():\n with astichi_hole(a) as astichi_fallback: p__astichi_arg__=5"
        )

        def select(part):
            return project(part, part.root.body.statements[0].body)

        replaced = piece.fill("a", "pass")
        for case in (replaced, select(replaced), select(piece).fill("a", "pass")):
            self.assertTrue(case.closed)
            self.assertNotIn("port_p", case.definition())
        self.assertEqual([h.name for h in piece.fallback("a").holes], ["p"])

    def test_symbolic_shadowing(self):
        for rows in ("[]", "[value]"):
            piece = compile_piece(
                f"astichi_import(x)\nreturn sorted({rows},key=lambda k__astichi_arg__:x.rank)"
            )
            for names in (
                dict(x="renamed", k="renamed"),
                dict(k="renamed", x="renamed"),
            ):
                with self.assertRaisesRegex(Unsupported, "shadowed boundary name"):
                    piece.bind_identifier(**names).definition()
            piece.bind_identifier(x="renamed", k="other").definition()

    def test_projected_shadowing(self):
        for param in ("renamed", "p__astichi_arg__"):
            source = compile_piece(
                f"astichi_import(x)\ndef fn({param}):\n if True: return x"
            )
            names = {} if param == "renamed" else {"p": "renamed"}
            for branch in (False, True):

                def select(piece):
                    body = piece.root.body.statements[-1].body
                    return project(piece, body.statements[0].yes if branch else body)

                for result in (
                    select(source).bind_identifier(x="renamed", **names),
                    select(source.bind_identifier(x="renamed", **names)),
                ):
                    with self.assertRaisesRegex(Unsupported, "shadowed boundary name"):
                        result.definition()
                    with self.assertRaisesRegex(Unsupported, "shadowed boundary name"):
                        project(result, result.root.body).definition()
                select(source).bind_identifier(x="other", **names).definition()

    def test_sort_cannot_acquire_syntax_from_an_operand(self):
        for call, value in [
            ("astichi_hole(a)([], key=lambda v:v.rank)", "sorted"),
            ("sorted([], key=astichi_hole(a))", "lambda v:v.rank"),
            ("sorted([], key=lambda v:astichi_hole(a))", "v.rank"),
        ]:
            piece = compile_piece("return " + call).fill("a", value)
            with self.assertRaisesRegex(
                Unsupported, "keyed sort crosses a syntax hole"
            ):
                piece.definition()
        compile_piece("return astichi_hole(a)([], key=lambda v:v.rank)").fill(
            "a", "f"
        ).definition()

    def test_reserved_sort_keyword(self):
        target = compile_piece("return sorted(astichi_hole(body),key=lambda v:v.rank)")
        with self.assertRaisesRegex(ValueError, "duplicate keyword"):
            target.fill("body", "astichi_funcargs(xs,key=3)")
        pending = target.fill("body", "astichi_funcargs(xs,opt__astichi_arg__=3)")
        with self.assertRaisesRegex(ValueError, "duplicate keyword"):
            pending.bind_identifier(opt="key")

    def test_guard_growth(self):
        code = (
            "".join(" " * i + "if x or y:\n" for i in range(14)) + " " * 14 + "return 1"
        )
        self.assertLess(len(compile_piece(code).definition()), 5000)

    def test_exclusive_output(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
        try:
            from survey import save_proof
        finally:
            sys.path.pop(0)
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.yidl"
            source.write_text("untouched")
            alias = source.with_suffix(".lean")
            alias.symlink_to(source)
            hard = source.with_name("hard.lean")
            hard.hardlink_to(source)
            for p in (source, alias, hard):
                with self.assertRaises(FileExistsError):
                    save_proof(p, "invalid")
            self.assertEqual(source.read_text(), "untouched")
            saved = source.with_name("fresh.lean")
            save_proof(saved, "original")
            with self.assertRaises(FileExistsError):
                save_proof(saved, "changed")
            self.assertEqual(saved.read_text(), "original")

    @unittest.skipUnless(shutil.which("lean"), "Lean needed")
    def test_semantics(self):
        target = compile_piece("return [astichi_hole(body) for x in [1,2]]")
        model = [prelude(), target.definition("rows")]
        for n in (0, 1):
            child = compile_piece(
                ast.parse(f"astichi_pass(x,outer_bind=True)+{n}", mode="eval")
            )
            model += [
                child.definition(f"elem{n}"),
                target.fill("body", child).definition(f"filled{n}"),
            ]
        for name, code in {
            "directSort": "def f(*xs): return sorted(vals,key=lambda v:v.rank)",
            "forwardSort": "def f(*xs): return sorted(*xs,key=lambda v:v.rank)",
            "unusedBoundary": "astichi_import(x,outer_bind=True)\npass",
            "openCheck": "if astichi_hole(body): return 7\nreturn 8",
            "asValue": "return not (x or False)",
            "asTest": "if not (x or False): return 8\nreturn 7",
            "parent": "astichi_import(x)\nastichi_hole(body)",
            "child": "return astichi_pass(x,outer_bind=True)",
            "openKey": "return sorted(astichi_hole(body),key=lambda v:v.rank)",
        }.items():
            model.append(compile_piece(code).definition(name))
        expr = compile_piece(
            ast.parse("astichi_pass(x,outer_bind=True) or False", mode="eval")
        )
        model.append(expr.definition("truthExpr"))
        model.append(
            compile_piece("if astichi_hole(body): return 7\nreturn 8")
            .fill("body", expr)
            .definition("closedCheck")
        )
        for name, code in {
            "nested": "astichi_import(x)\ndef fn(): return x\nreturn x",
            "unpacked": "return {x:x for (x,) in [(1,)]}",
            "scalar": "return {x:x for x in [(1,)]}",
            "badArity": "return {x:x for (x,) in [(1,2)]}",
            "repeated": "return {x:x for x,x in [(1,2)]}",
            "condOr": "if x or False: return 7\nreturn 8",
            "condAnd": "if x and True: return 7\nreturn 8",
        }.items():
            f = compile_piece(code)
            if name == "nested":
                f = f.bind_identifier(x="renamed")
            model.append(f.definition(name))
        root = compile_piece("astichi_import(x)\nastichi_hole(n)")
        mid = compile_piece("return astichi_hole(b)+1")
        child = compile_piece(
            ast.parse("astichi_pass(x,outer_bind=True)+1", mode="eval")
        )
        explicit = compile_piece("astichi_import(x,outer_bind=True)\nastichi_hole(b)")
        shared = compile_piece("return astichi_pass(x,outer_bind=True)+astichi_hole(b)")
        model.extend(
            [
                explicit.fill("b", "return astichi_pass(x,outer_bind=True)").definition(
                    "forwarded"
                ),
                mid.fill("b", child).definition("leafOnly"),
                shared.fill("b", child).definition("bothReads"),
                compile_piece("return astichi_pass(y,outer_bind=True)+astichi_hole(b)")
                .fill("b", child)
                .definition("distinctReads"),
            ]
        )
        model.append(
            root.fill("n", mid.fill("b", child))
            .bind_identifier(x="renamed")
            .definition("through")
        )
        model.append(
            root.fill("n", "return [astichi_pass(x,outer_bind=True) for x in [1,2]]")
            .bind_identifier(x="other")
            .definition("outsideRow")
        )
        model.append("""
open AstichiLean
example {S : Type} (m : Machine S) (k : String) : rows m (fun row => elem0.operand row k) = filled0 m k := rfl
example {S : Type} (m : Machine S) (k : String) : rows m (fun row => elem1.operand row k) = filled1 m k := rfl
example : (rows basic (fun row => elem0.operand row "x") (fun _ => some (.int 7))).1 =
    .error (.returned (.items [.int 1, .int 2])) := rfl
example : (rows basic (fun row => elem1.operand row "x") (fun _ => some (.int 99))).1 =
    .error (.returned (.items [.int 2, .int 3])) := rfl
def observe : Machine Locals := { basic with
  closure := fun _ _ _ body s => match body s with
    | (.error (.returned v), t) => (.ok v,t)
    | _ => unknown "function" s
  mapping := fun pairs => pureE (.items (pairs.map Prod.fst)) }
def env : Locals := fun k => some (.int (if k = "renamed" then 22 else 11))
example : (forwarded basic "renamed" env).1 = .error (.returned (.int 22)) := rfl
example : (leafOnly basic "renamed" env).1 = .error (.returned (.int 24)) := rfl
example : (bothReads basic "renamed" env).1 = .error (.returned (.int 45)) := rfl
example : (distinctReads basic "y" "renamed" env).1 = .error (.returned (.int 34)) := rfl
example : (distinctReads basic "y" "x" env).1 = .error (.returned (.int 23)) := rfl
example : (through basic env).1 = .error (.returned (.int 24)) := rfl
example : (outsideRow basic (fun _ => some (.int 7))).1 =
    .error (.returned (.items [.int 7,.int 7])) := rfl
def forwarding : Machine Locals := {observe with rank := fun v _ => match v with
    | .int n => pureE n
    | _ => unknown "rank"}
def argsEnv (args : List Value) : Locals := fun k =>
  if k = "vals" then args.head? else some (.tuple args)
example (rows : List Value) :
    forwardSort forwarding (argsEnv [.items rows]) =
    directSort forwarding (argsEnv [.items rows]) := rfl
#guard match (forwardSort forwarding (argsEnv [.items [.int 2,.int 1]])).2 "f" with
  | some (.items [.int 1,.int 2]) => true
  | _ => false
example : (forwardSort forwarding (argsEnv [])).1 = .error (.unsupported "function") := rfl
example : (forwardSort forwarding (argsEnv [.items [],.items []])).1 =
    .error (.unsupported "function") := rfl
example : (nested observe env).2 "fn" = some (.int 22) := rfl
example : (nested observe env).1 = .error (.returned (.int 22)) := rfl
example : (unpacked observe env).1 = .error (.returned (.items [.int 1])) := rfl
example : (scalar observe env).1 = .error (.returned (.items [.tuple [.int 1]])) := rfl
example : (badArity observe env).1 = .error (.unsupported "unpack arity") := rfl
example : (repeated observe env).1 = .error (.returned (.items [.int 2])) := rfl
def counted (initial : Bool) : Machine Nat where
  readVar := fun _ => pureE (.obj 1)
  writeVar := fun _ _ => unknown "store"
  truth := fun _ n => (.ok (if n = 0 then initial else !initial),n+1)
  binary := fun _ _ _ => unknown "binary"
example : openCheck (counted true) (truthExpr.operand (counted true) "x") 0 =
    (.error (.returned (.int 7)),1) := rfl
example {S : Type} (m : Machine S) (k : String) :
    openCheck m (truthExpr.operand m k) = closedCheck m k := rfl
example : asValue (counted true) 0 = (.error (.returned (.bool true)),2) := rfl
example : asTest (counted true) 0 = (.error (.returned (.int 7)),1) := rfl
example : (parent basic "renamed" (child basic "renamed") env).1 =
    .error (.returned (.int 22)) := rfl
example : (openKey basic ⟨[], []⟩ env).1 = .error (.unsupported "sorted arguments") := rfl
example : condOr (counted true) 0 = (.error (.returned (.int 7)),1) := rfl
example : condOr (counted false) 0 = (.error (.returned (.int 7)),2) := rfl
example : condAnd (counted false) 0 = (.error (.returned (.int 8)),1) := rfl
""")
        p = subprocess.run(
            ["lean", "-DwarningAsError=true", "--stdin"],
            input="\n\n".join(model),
            capture_output=True,
            text=True,
        )
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
