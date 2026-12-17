"""Reject invalid event sequences without a client installation."""

import ast
from types import SimpleNamespace as Record
import unittest

from astichi_lean import CompositionObserver, Unsupported


def batch(before="x", after="y", operation=0, predecessor=None):
    origin = Record(operation=operation, path=("body", 0, "value"))
    change = Record(
        origin=origin, source_name=before, emitted_name=after, predecessor=predecessor
    )
    return Record(
        operation=operation, template=ast.parse(before), substitutions=(change,)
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
