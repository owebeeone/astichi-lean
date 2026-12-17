"""Astichi Lean. Compile Python AST fragments and emit composable Lean 4 definitions."""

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
from .projection import project

__all__ = [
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
