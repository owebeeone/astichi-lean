"""Example consumer. Supply trees from the composables, never raw resource source."""

from pathlib import Path
import ast
from astichi_lean import compile_fragment, prelude


def guard_module(setter: ast.Module, identity: ast.Module) -> str:
    fragment = compile_fragment(
        setter,
        origin="ManagedDefaultProperty",
        function="property_setter_name__astichi_arg__",
    )
    comparison = compile_fragment(identity, origin="IdentityCompareGuard")
    slots = fragment.bind(working_slot="working", current_slot="current")
    audit = slots.bind(tx_index=1)
    return "\n\n".join(
        [
            prelude(),
            fragment.definition("openSetter"),
            comparison.definition("identityGuard"),
            audit.fallback("compare_guard").definition("asDefault"),
            audit.fill("compare_guard", comparison).definition("asIdentity"),
            slots.bind(tx_index=0).fallback("compare_guard").definition("wrong"),
            Path(__file__).with_name("Guard.lean").read_text(encoding="utf-8"),
        ]
    )
