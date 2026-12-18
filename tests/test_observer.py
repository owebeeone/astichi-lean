"""Reject invalid event sequences without a client installation."""

import ast
import shutil
import subprocess
from unittest.mock import patch
from types import SimpleNamespace as Record
import unittest

from astichi_lean import CompositionObserver, Unsupported, compile_fragment, project


def batch(before="x", after="y", operation=0, predecessor=None):
    origin = Record(operation=operation, path=("body", 0, "value"))
    change = Record(
        origin=origin,
        source_name=before,
        emitted_name=after,
        predecessor=predecessor,
        supplier=None,
    )
    return Record(
        operation=operation,
        template=ast.parse(before),
        substitutions=(change,),
        requests=((before, after),),
    )


class ObservationTests(unittest.TestCase):
    def test_invalid_batch_seals_consumer(self):
        for bad in (batch(operation=1), batch()):
            if bad.operation == 0:
                bad.substitutions *= 2
            observer = CompositionObserver()
            with self.assertRaises(Unsupported):
                observer.bind_identifiers(bad)
            with self.assertRaisesRegex(Unsupported, "stale"):
                observer.bind_identifiers(batch())

    def test_forwarding_must_read_actual_prior_output(self):
        observer = CompositionObserver()
        first = batch()
        observer.bind_identifiers(first)
        prior = first.substitutions[0].origin
        with self.assertRaisesRegex(Unsupported, "stale predecessor"):
            observer.bind_identifiers(batch("other", "final", 1, prior))

    def test_executable_cannot_substitute_for_earlier_operations(self):
        observer = CompositionObserver()
        with self.assertRaisesRegex(Unsupported, "no open composition"):
            _ = observer.open_fragment
        with self.assertRaisesRegex(Unsupported, "completion"):
            observer.finish(ast.parse("x"))

    def test_unsupported_origin_cannot_be_reconstructed_from_spelling(self):
        entry = Record(
            path=("body", 0, "value"),
            origin=Record(operation=0, path=("body", 0, "value")),
            name="y",
        )
        with self.assertRaisesRegex(Unsupported, "unknown binding operation"):
            CompositionObserver().compose(
                Record(template=ast.parse("y"), inputs=(entry,), statements=())
            )

    def test_rejects_missing_requests_and_an_unrelated_supplier(self):
        absent = batch()
        del absent.requests
        with self.assertRaisesRegex(Unsupported, "binding requests"):
            CompositionObserver().bind_identifiers(absent)
        for supplier in (0, 1):
            observer = CompositionObserver()
            observer.bind_identifiers(batch("y", "unrelated"))
            step = batch("y", "expected", 1)
            step.substitutions[0].supplier = supplier
            with self.assertRaisesRegex(Unsupported, "supplier"):
                observer.bind_identifiers(step)

    @staticmethod
    def observed(before):
        observer = CompositionObserver()
        request = batch(before=before)
        observer.bind_identifiers(request)
        origin = request.substitutions[0].origin
        identity = dict(
            origin=origin,
            path=origin.path,
            scope_id=1,
            collision_domain=0,
            ordinal=0,
            is_binding=False,
        )
        observer.compose(
            Record(
                template=ast.parse("y"),
                inputs=(Record(**identity, name="y"),),
                statements=(Record(path=("body", 0), blocks=()),),
            )
        )
        observer.rename((Record(**identity, source_name="y", emitted_name="y"),))
        return observer.finish(ast.parse("y"))

    def test_same_tree_different_requests_never_use_symbolic_resolution(self):
        with patch("astichi_lean.resolution._Resolver.run", side_effect=AssertionError):
            left, right = self.observed("x"), self.observed("z")
            self.assertEqual(left.fragment.definition(), right.fragment.definition())
            self.assertNotEqual(left.definition(), right.definition())

    @unittest.skipUnless(shutil.which("lean"), "Lean 4 required")
    def test_lean_rejects_changed_request_with_unchanged_executable(self):
        code = self.observed("x").lean()
        mutant = code.replace('("x", "y")', '("x", "wrong")', 1)
        self.assertNotEqual(code, mutant)
        for module, expected in [(code, True), (mutant, False)]:
            result = subprocess.run(
                ["lean", "--stdin", "-DwarningAsError=true"],
                input=module,
                text=True,
                capture_output=True,
            )
            self.assertEqual(
                result.returncode == 0, expected, result.stdout + result.stderr
            )
            if not expected:
                self.assertIn("decide", result.stdout + result.stderr)

    def test_source_only_cannot_claim_unobserved_forwarding_or_private_access(self):
        root = compile_fragment(
            "def fn():\n astichi_import(x)\n astichi_hole(a)", function="fn"
        )
        for child in (
            compile_fragment("return astichi_pass(slot)").bind_identifier(slot="x"),
            compile_fragment("renamed=5\nreturn astichi_pass(x)"),
            compile_fragment("renamed=5\nreturn astichi_pass(x,outer_bind=True)"),
        ):
            for case in (
                root.bind_identifier(x="renamed").fill("a", child),
                root.fill("a", child).bind_identifier(x="renamed"),
            ):
                self.assertFalse(case.closed)
                with self.assertRaises(Unsupported):
                    case.definition()
        free = compile_fragment(
            "def fn():\n astichi_hole(a)\n return astichi_pass(x)", function="fn"
        )
        with self.assertRaisesRegex(Unsupported, "private binding"):
            free.bind_identifier(x="renamed").fill("a", "renamed=5").definition()

    def test_catch_all_must_survive_piece_wide_binding(self):
        handler = "def fn():\n try: raise err\n except BaseException: return 7"
        source = (
            "def side():\n astichi_import(BaseException)\n return BaseException\n"
            + handler
        )
        whole = compile_fragment(source)
        for form in (
            compile_fragment(source, function="fn"),
            project(whole, whole.root.body.statements[1].body),
            whole.bind_identifier(BaseException="KeyError"),
        ):
            with self.assertRaisesRegex(Unsupported, "exception filter"):
                form.definition()
        self.assertTrue(compile_fragment(handler, function="fn").closed)
