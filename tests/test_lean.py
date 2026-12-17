import ast
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from astichi_lean import compile_bindings, compile_fragment, prelude


@unittest.skipUnless(shutil.which("lean"), "Lean 4 required to check artifacts")
class LeanTests(unittest.TestCase):
    def test_snapshot_proof_rejects_wrong_open_application(self):
        # This producer only supplies standard AST nodes and data records.
        evidence = SimpleNamespace(
            template=ast.parse("return x"),
            tree=ast.parse("return public"),
            decisions=(
                SimpleNamespace(
                    path=("body", 0, "value"), source_name="x", emitted_name="public"
                ),
            ),
            statements=(SimpleNamespace(path=("body", 0), blocks=()),),
        )
        generated = compile_bindings(evidence).lean("lookup")
        correct = 'lookupOpen m "public"'
        self.assertIn(correct, generated)
        for text, expected in (
            (generated, True),
            (generated.replace(correct, 'lookupOpen m "private"'), False),
        ):
            result = subprocess.run(
                ["lean", "-DwarningAsError=true", "--stdin"],
                input=text,
                text=True,
                capture_output=True,
            )
            self.assertEqual(
                result.returncode == 0, expected, result.stdout + result.stderr
            )
            if not expected:
                self.assertIn("lookupOpen", result.stdout)

    def test_model(self):
        guarded = compile_fragment(
            "if not active:\n    raise error\nastichi_hole(body)"
        )
        loop = compile_fragment("""total = 0
for x in [1,2,3,4]:
    if x == 2:
        continue
    if x > 3:
        break
    total = total + x
else:
    total = 99
return total""")
        definitions = [
            guarded.definition("guarded"),
            loop.definition("loopSum"),
            guarded.fill("body", "return 7").definition("good"),
            compile_fragment("return 0 and missing()").definition("lazyBool"),
            compile_fragment("return astichi_hole(expr)")
            .fill("expr", "4 * 3")
            .definition("exprHole"),
            compile_fragment("if astichi_bind_external(flag):\n    return 3\nreturn 9")
            .bind(flag=True)
            .definition("bound"),
            compile_fragment("return sorted(users,key=lambda u:u.rank)").definition(
                "ordered"
            ),
            compile_fragment("a.b = c[x]\nreturn f(a.b)").definition("objectCase"),
            compile_fragment("return 'a\\n\\x00λ'").definition("quoted"),
            compile_fragment("return -3").definition("negative"),
            compile_fragment(
                "if first or second:\n    raise error\nreturn 5"
            ).definition("singleGuard"),
            compile_fragment(
                "if first:\n    raise error\nif second:\n    raise error\nreturn 5"
            ).definition("splitGuard"),
        ]
        definitions.extend(
            [
                compile_fragment(
                    "n = 4\nwhile n > 0:\n    n = n - 1\nreturn n"
                ).definition("countdown"),
                compile_fragment("while True:\n    pass").definition("forever"),
                compile_fragment(
                    "x = 12\nxs = [x * 2 for x in [-1,0,2,3] if x > 0]\nreturn [x,xs]"
                ).definition("filtered"),
                compile_fragment("x = 0\nx += 3\nreturn x").definition("augmented"),
            ]
        )
        default = compile_fragment(
            "with astichi_hole(body) as astichi_fallback:\n    return 8\nreturn 0"
        )
        stages = compile_fragment("astichi_hole(tasks)").fill(
            "tasks", "return 9", order=2
        )
        definitions.extend(
            [
                default.definition("chooseFallback"),
                default.fill("body", "").definition("emptyReplacement"),
                stages.fill("tasks", "x=4\nraise error", order=1).definition("failed"),
                compile_fragment(
                    "return astichi_hole(val) + astichi_hole(val)"
                ).definition("twice"),
                compile_fragment("return missing()").definition("missingHelper"),
            ]
        )
        laws = r"""
open AstichiLean
def env (enabled : Bool) : Locals :=
  fun k => if k = "active" then some (.bool enabled)
           else if k = "error" then some (.text "inactive") else none

theorem protects (tail : Block Locals) :
    guarded basic tail (env false) = (.error (.raised (.text "inactive")), env false) := by rfl
theorem allows (tail : Block Locals) :
    guarded basic tail (env true) = tail (env true) := by rfl
example : (chooseFallback basic none (env false)).1 = .error (.returned (.int 8)) := by rfl
example : (emptyReplacement basic (env false)).1 = .error (.returned (.int 0)) := by rfl
example : (failed basic (env false)).1 = .error (.raised (.text "inactive")) ∧
    (failed basic (env false)).2 "x" = some (.int 4) := by exact ⟨rfl, rfl⟩
example : (twice basic ⟨pureE (.int 3), pureE true⟩ (env true)).1 = .error (.returned (.int 6)) := by rfl
example : (missingHelper basic (env true)).1 = .error (.unsupported "unbound missing") := by rfl
example : (countdown {basic with fuel := 4} (env true)).1 = .error (.returned (.int 0)) := by rfl
example : (forever {basic with fuel := 2} (env true)).1 = .error (.unsupported "loop limit") := by rfl
example : (filtered basic (env true)).1 = .error (.returned (.items [.int 12,.items [.int 4, .int 6]])) := by rfl
example : (augmented basic (env true)).1 = .error (.returned (.int 3)) := by rfl
example : (good basic (env true)).1 = .error (.returned (.int 7)) := by rfl
example : (loopSum basic (env true)).1 = .error (.returned (.int 4)) := by rfl
example : (lazyBool basic (env true)).1 = .error (.returned (.int 0)) := by rfl
example : (exprHole basic (env true)).1 = .error (.returned (.int 12)) := by rfl
example : (bound basic (env true)).1 = .error (.returned (.int 3)) := by rfl
def flags (a b : Bool) : Locals :=
  fun k => if k = "first" then some (.bool a) else if k = "second" then some (.bool b) else env false k
theorem refactor (a b : Bool) :
    singleGuard basic (flags a b) = splitGuard basic (flags a b) := by
  cases a <;> cases b <;> rfl
#print axioms protects
#print axioms refactor
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "Check.lean"
            path.write_text("\n\n".join([prelude(), *definitions, laws]))
            result = subprocess.run(
                ["lean", "-DwarningAsError=true", path.name],
                cwd=tmp,
                text=True,
                capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("sorryAx", result.stdout)
