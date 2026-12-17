import ast
import unittest
from types import SimpleNamespace

from astichi_lean import (
    BlockHole,
    ExpressionHole,
    External,
    Unsupported,
    compile_bindings,
    compile_fragment,
)


class Composition(unittest.TestCase):
    def test_snapshot_replay_cannot_mutate_shared_reference(self):
        tree = ast.parse("return value")
        snapshot = SimpleNamespace(
            tree=tree,
            template=tree,
            decisions=(
                SimpleNamespace(
                    path=("body", 0, "value"), source_name="value", emitted_name="stale"
                ),
            ),
            statements=(SimpleNamespace(path=("body", 0), blocks=()),),
        )
        with self.assertRaisesRegex(Unsupported, "stale binding"):
            compile_bindings(snapshot)
        self.assertEqual(ast.unparse(tree), "return value")

    def test_nested_order_and_original_tree(self):
        tree = ast.parse("astichi_hole(body)")
        base = compile_fragment(tree)
        tree.body.clear()
        child = compile_fragment("if astichi_hole(test):\n    astichi_hole(inner)")
        stage = base.fill("body", "return 5", order=4).fill("body", child, order=1)
        self.assertEqual(base.holes, (BlockHole("body"),))
        self.assertEqual(stage.holes, (ExpressionHole("test"), BlockHole("inner")))
        final = stage.fill("test", ast.parse("False", mode="eval")).fill(
            "inner", "return 9"
        )
        self.assertFalse(final.holes)
        self.assertLess(final.definition().index("9"), final.definition().index("5"))
        self.assertIn("body", base.definition())

    def test_unresolved_fallback_and_empty(self):
        p = compile_fragment(
            "with astichi_hole(body) as astichi_fallback:\n    return astichi_bind_external(x)"
        )
        self.assertIn(External("x"), p.holes)
        self.assertTrue(p.fallback("body").bind(x=2).closed)
        self.assertTrue(p.fill("body", "").closed)
        with self.assertRaises(ValueError):
            compile_fragment("astichi_hole(body)").fallback("body")

    def test_reject_ambiguous_or_bad_composition(self):
        base = compile_fragment("astichi_hole(body)")
        with self.assertRaises(ValueError):
            base.fill("absent", "pass")
        with self.assertRaises(ValueError):
            base.fill("body", base)
        with self.assertRaises(ValueError):
            compile_fragment("astichi_hole(h)\nx=astichi_hole(h)")
        with self.assertRaises(ValueError):
            compile_fragment("x=astichi_hole(h)").fill("h", "return 1")
        with self.assertRaises(ValueError):
            base.definition("bad\naxiom test : False")
        with self.assertRaises(ValueError):
            base.bind(missing=1)

    def test_unmodelled_preserves_diagnostics_and_never_certifies(self):
        for src in (
            "pass\ntry:\n    pass\nfinally:\n    pass",
            "yield 1",
            "x = {i for i in xs}",
            "with session() as obj: pass",
            "a=b=1",
        ):
            p = compile_fragment(src, origin="fixture")
            self.assertTrue(p.issues, src)
            self.assertIn("fixture", str(p.issues[0]))
            self.assertIn("syntax", p.structure())
            with self.assertRaises(Unsupported):
                p.lean()
        self.assertEqual(compile_fragment("pass\nfrom . import x").issues[0].line, 2)

    def test_nested_origins(self):
        p = compile_fragment("astichi_hole(body)").fill(
            "body", compile_fragment("from . import x", origin="insert")
        )
        self.assertIn("insert", str(p.issues[0]))
        self.assertIn("body", str(p.issues[0]))
        self.assertIn("insert", p.structure())

    def test_function_body_projection_is_explicit(self):
        src = "def f(x):\n    return x + 1"
        self.assertIn("makeFunction", compile_fragment(src).definition())
        self.assertNotIn(
            "makeFunction", compile_fragment(src, function="f").definition()
        )
        self.assertTrue(compile_fragment(src, function="f").closed)
        with self.assertRaises(ValueError):
            compile_fragment(src, function="g")
