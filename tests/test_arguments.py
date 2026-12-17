"""Contracts for ordered call contributions, exported names and late binding."""

import unittest
import shutil
import subprocess
import tempfile
from pathlib import Path

from astichi_lean import (
    compile_fragment as fragment,
    Identifier,
    ImportedName,
    KeywordHole,
    PositionalHole,
    Unsupported,
)


class CallComposition(unittest.TestCase):
    def test_shapes_and_identifier(self):
        root = fragment("return send(*astichi_hole(xs), **astichi_hole(kw))")
        self.assertEqual(root.holes, (PositionalHole("xs"), KeywordHole("kw")))
        data = fragment(
            "astichi_funcargs(param__astichi_arg__=astichi_pass(source__astichi_arg__, outer_bind=True))"
        )
        self.assertEqual(data.holes, (Identifier("param"), Identifier("source")))
        self.assertIn("Arguments S", data.definition())
        bound = data.bind_identifier(param="size", source="height")
        done = root.fill("xs", "astichi_funcargs()").fill("kw", bound)
        self.assertTrue(done.closed)
        self.assertIn('"height"', done.definition())
        self.assertIn('"size"', done.definition())
        self.assertNotIn("__astichi_arg__", done.definition())
        self.assertFalse(data.closed)

    def test_reject_bad_arguments(self):
        root = fragment("send(x=0, **astichi_hole(kw))")
        for child in (
            "pass",
            "astichi_funcargs(1)",
            "astichi_funcargs(1,z=3)",
            "astichi_funcargs(x=1)",
        ):
            with self.subTest(child=child), self.assertRaises(ValueError):
                root.fill("kw", child)
        with self.assertRaises(ValueError):
            root.fill("kw", "astichi_funcargs(y=0)").fill("kw", "astichi_funcargs(y=1)")
        with self.assertRaises(ValueError):
            root.fill("kw", "astichi_funcargs(y__astichi_arg__=1)").bind_identifier(
                y="x"
            )
        with self.assertRaises(ValueError):
            fragment("astichi_hole(body)").fill("body", "astichi_funcargs()")
        with self.assertRaises(ValueError):
            fragment("send(*astichi_hole(xs))").fill("xs", "astichi_funcargs(y=3)")
        with self.assertRaises(ValueError):
            fragment("astichi_funcargs(k__astichi_arg__=1)").bind_identifier(k="class")
        for src in (
            "send(**opts)",
            "send(*opts)",
            "astichi_funcargs(x); pass",
            "value=astichi_funcargs(x)",
            "astichi_import(x, wrong=True)\nreturn x",
        ):
            p = fragment(src)
            self.assertTrue(p.issues)
            with self.assertRaises(Unsupported):
                p.lean()

    def test_imports_are_threaded(self):
        part = fragment("astichi_import(shared)\nshared += 2\nreturn shared")
        self.assertEqual(part.holes, (ImportedName("shared"),))
        self.assertTrue(part.bind_identifier(shared="other").closed)
        self.assertNotIn('"shared"', part.bind_identifier(shared="other").definition())
        parent = fragment("shared=3\nastichi_export(shared)\nastichi_hole(body)")
        self.assertTrue(parent.fill("body", part).closed)
        missing = fragment("astichi_hole(body)").fill("body", part)
        self.assertFalse(missing.closed)
        self.assertIn("port_shared : String", missing.definition())
        self.assertTrue(fragment("astichi_import(x,bound=True)\nreturn x").closed)

    def test_nested_payload(self):
        root = fragment("return send(**astichi_hole(kw))")
        assembled = root.fill("kw", "astichi_funcargs(size=astichi_hole(amount))")
        self.assertEqual([h.name for h in assembled.holes], ["amount"])
        self.assertTrue(assembled.fill("amount", "7").closed)

    def test_plain_and_ordered_holes(self):
        root = fragment("return f(astichi_hole(both), fixed=1)")
        made = root.fill("both", "astichi_funcargs(0, extra=2)")
        self.assertTrue(made.closed)
        self.assertLess(
            made.definition().index('"fixed"'), made.definition().index('"extra"')
        )
        with self.assertRaises(ValueError):
            made.fill("both", "astichi_funcargs(fixed=3)")
        staged = fragment("f(**astichi_hole(left), **astichi_hole(right))")
        staged = staged.fill("right", "astichi_funcargs(a=1)", order=-1)
        staged = staged.fill("left", "astichi_funcargs(b=2)").fill(
            "left", "astichi_funcargs(c=3)"
        )
        rendered = staged.definition()
        self.assertLess(rendered.index('"b"'), rendered.index('"c"'))
        self.assertLess(rendered.index('"c"'), rendered.index('"a"'))

    def test_explicit_binding_and_unrelated_names(self):
        part = fragment("return astichi_pass(shared)")
        parent = fragment("astichi_hole(a)\nastichi_hole(b)")
        assembled = parent.fill("a", "astichi_export(shared)").fill("b", part)
        self.assertEqual(assembled.holes, (ImportedName("shared"),))
        local = fragment("astichi_import(x)\nreturn [x for x in x]")
        rendered = local.bind_identifier(x="values").definition()
        self.assertIn('collect _m "values"', rendered)
        self.assertEqual(rendered.count('readVar "values"'), 2)
        self.assertNotIn('readVar "x"', rendered)

    def test_payload_local_import_is_metadata(self):
        payload = fragment(
            "astichi_funcargs(v=src,__astichi_ph_0__=astichi_import(src))"
        )
        self.assertEqual(payload.holes, (ImportedName("src"),))
        body = fragment("return f(**astichi_hole(kw))").fill("kw", payload)
        out = body.bind_identifier(src="other").definition()
        self.assertNotIn("__astichi_ph_", out)
        self.assertIn('readVar "other"', out)
        self.assertNotIn('"src"', out)
        for bad in (
            "_=7",
            "__astichi_ph_0__=unknown()",
            "__astichi_ph_1__=astichi_export(value)",
        ):
            with self.subTest(bad=bad):
                self.assertTrue(fragment(f"astichi_funcargs({bad})").issues)

    def test_threaded_import_survives_late_parent_rename(self):
        parent = fragment("astichi_import(x)\nastichi_hole(body)")
        for src in (
            "return astichi_pass(x,outer_bind=True)",
            "return astichi_pass(x)",
            "astichi_import(x,outer_bind=True)\nreturn x",
        ):
            with self.subTest(src=src):
                early = parent.bind_identifier(x="other").fill("body", src)
                late = parent.fill("body", src).bind_identifier(x="other")
                self.assertTrue(early.closed)
                self.assertEqual(early.definition(), late.definition())
                self.assertIn('readVar "other"', early.definition())
        for src in ("astichi_import(x)\nastichi_export(x)", "astichi_pass(x)._"):
            self.assertTrue(fragment(src).issues)

    def test_nested_imports_have_the_same_scope_in_both_orders(self):
        root = fragment("astichi_export(x)\nastichi_hole(body)")
        leaf = fragment("return astichi_pass(x)")
        for prefix in ("", "astichi_import(x)\n"):
            with self.subTest(prefix=prefix):
                mid = fragment(prefix + "astichi_hole(inner)")
                first = root.fill("body", mid).fill("inner", leaf)
                last = root.fill("body", mid.fill("inner", leaf))
                self.assertEqual(first.definition(), last.definition())
                self.assertEqual(first.closed, bool(prefix))


@unittest.skipUnless(shutil.which("lean"), "Lean 4 required")
class LeanArguments(unittest.TestCase):
    def test_arguments(self):
        root = fragment("return f(*astichi_hole(xs), flag=0, **astichi_hole(kw))")
        partial = root.fill("xs", "astichi_funcargs(1)").fill(
            "kw", "astichi_funcargs(last=3)", order=9
        )
        filled = partial.fill("kw", "astichi_funcargs(first=2)", order=1)
        part = fragment("astichi_import(x)\nx += 2\nreturn x")
        parent = fragment("x=3\nastichi_export(x)\nastichi_hole(body)")
        pieces = [
            root.lean("openCall"),
            filled.definition("closedCall"),
            fragment("return f(astichi_hole(mixed),flag=0)").definition("mixedCall"),
            fragment("astichi_funcargs(1,first=2,last=3)").definition("mixed"),
            fragment("astichi_funcargs(1)").definition("one"),
            fragment("astichi_funcargs(first=2,last=3)").definition("named"),
            part.definition("threaded"),
            parent.fill("body", part).definition("shared"),
            fragment("f(**astichi_hole(kw))")
            .fill("kw", "astichi_funcargs()")
            .definition("empty"),
            fragment("astichi_pass(x, outer_bind=True)._ = 7\nreturn x").definition(
                "store"
            ),
            fragment("return f(first=g(), last=bad())").definition("fails"),
            fragment("return f(first=bad(), last=g())").definition("early"),
        ]
        pieces.append(r"""
open AstichiLean
def state : Locals := fun k =>
  match k with
  | "f" => some (.obj 0)
  | "g" => some (.obj 1)
  | "bad" => some (.obj 2)
  | "other" => some (.int 6)
  | _ => none
def model : Machine Locals := { basic with
  invoke := fun f xs =>
    match f, xs with
    | .obj 0, [] => pureE .nil
    | .obj 1, [] => fun s => (.ok .nil, fun k => if k = "ran" then some .nil else s k)
    | .obj 2, [] => stop (.raised (.text "stop"))
    | _, _ => unknown "call"
  invokeNamed := fun f xs ks =>
    match f, xs, ks with
    | .obj 0, [.int 1], [("flag",.int 0), ("first",.int 2), ("last",.int 3)] => pureE (.int 9)
    | _, _, _ => unknown "wrong arguments" }
example : (closedCall model state).1 = .error (.returned (.int 9)) := by rfl
example : (empty model state).1 = .ok () := by rfl
theorem plugs (s : Locals) :
    openCall model (one model).positional (named model).keywords s = closedCall model s := by rfl
theorem plain (s : Locals) :
    mixedCall model (mixed model) s = closedCall model s := by rfl
example : (threaded model "other" state).1 = .error (.returned (.int 8)) := by rfl
example : (shared model "x" state).1 = .error (.returned (.int 5)) := by rfl
example : (store model "x" state).1 = .error (.returned (.int 7)) := by rfl
example : (fails model state).1 = .error (.raised (.text "stop")) := by rfl
example : (fails model state).2 "ran" = some .nil := by rfl
example : (early model state).2 "ran" = none := by rfl
example : (openCall model [] [("flag",pureE .nil)] state).1 =
    .error (.unsupported "duplicate keyword") := by rfl
#print axioms plugs
""")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "Args.lean"
            path.write_text("\n\n".join(pieces))
            result = subprocess.run(
                ["lean", "-DwarningAsError=true", path.name],
                cwd=tmp,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("sorryAx", result.stdout)
