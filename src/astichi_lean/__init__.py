"""Astichi Lean. Compile Python AST fragments and emit composable Lean 4 definitions."""

from .bindings import Assembly, compile_bindings
from .fragment import Fragment, compile_fragment
from .ir import (
    ArgumentsHole,
    BlockHole,
    ClauseHole,
    ElementHole,
    ExpressionHole,
    External,
    Identifier,
    ImportedName,
    Issue,
    KeywordHole,
    ParameterHole,
    PositionalHole,
    Unsupported,
)
from .lean import prelude
from .observer import CompositionObserver
from .projection import project

__all__ = [
    "CompositionObserver",
    "Assembly",
    "compile_bindings",
    "ArgumentsHole",
    "BlockHole",
    "ClauseHole",
    "ElementHole",
    "ExpressionHole",
    "External",
    "Fragment",
    "Identifier",
    "ImportedName",
    "Issue",
    "KeywordHole",
    "ParameterHole",
    "PositionalHole",
    "Unsupported",
    "compile_fragment",
    "prelude",
    "project",
]
