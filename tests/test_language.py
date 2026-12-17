"""Check composition and runtime obligations independently of client libraries."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from astichi_lean import compile_fragment as fragment, prelude, Unsupported
from astichi_lean.projection import project


class LanguageTests(unittest.TestCase):
    def test_projection_is_from_original_ir(self):
        model = fragment("import os\nreturn value")
        tail = project(model, model.root.body, start=1)
        self.assertNotIn("loadImport", tail.definition())
        self.assertEqual(tail.root.syntax, model.root.syntax)
        with self.assertRaises(ValueError):
            project(model, fragment("return value").root.body)

    def test_parameter_collisions(self):
        p = fragment("def f(x, args__astichi_param_hole__): pass")
        q = p.fill("args", "def astichi_params(name__astichi_arg__): pass")
        with self.assertRaises(ValueError):
            q.bind_identifier(name="x")
        with self.assertRaises(ValueError):
            p.fill("args", "def astichi_params(x): pass")
        with self.assertRaises(ValueError):
            p.fill("args", "def astichi_params(a=1): pass").fill(
                "args", "def astichi_params(b): pass"
            )

    def test_declarations_and_insertions(self):
        base = fragment("""
class Box:
    def handle(self, params__astichi_param_hole__):
        if False: pass
        elif astichi_elif(options): pass
        else: return ()
""")
        self.assertFalse(base.issues)
        self.assertEqual([h.name for h in base.holes], ["params", "options"])
        supplied = base.fill("params", "def astichi_params(*, flag=True): pass")
        implicit = supplied.fill(
            "options", "def astichi_elif():\n    if flag: return 1"
        )
        with self.assertRaisesRegex(Unsupported, "private binding"):
            implicit.definition()
        result = supplied.fill(
            "options",
            "def astichi_elif():\n    if astichi_pass(flag, outer_bind=True): return 1",
        )
        self.assertTrue(result.closed)
        self.assertIn('"flag"', result.definition())
        for key, bad in (
            ("params", "pass"),
            ("options", "return 1"),
            ("params", "def astichi_params(): return 3"),
        ):
            with self.assertRaises(ValueError):
                base.fill(key, bad)

    def test_unsupported_forms_remain_visible(self):
        for src in (
            "try: pass\nfinally: pass",
            "from x import *",
            "a = {**other}",
            "try: pass\nexcept TypeError: pass",
            "del obj.x",
            "async def f(): pass",
            "class C:\n def f(self): yield 2",
            "with ctx() as x: pass",
        ):
            with self.subTest(src=src):
                with self.assertRaises(Unsupported):
                    fragment(src).definition()


@unittest.skipUnless(shutil.which("lean"), "Lean 4 required")
class ExecutionTests(unittest.TestCase):
    def test_extended_semantics(self):
        sources = {
            "caught": "try:\n raise 'bad'\nexcept BaseException as ex:\n saved=ex\nreturn saved",
            "cleanup": "try:\n raise 7\nexcept BaseException as e:\n return e",
            "escape": "try:\n unknown()\nexcept BaseException:\n return 1",
            "deleted": "x=4\ndel x\nreturn ()",
            "combine": "total=0\nfor a,b in [(1,2),(3,4)]: total+=a+b\nreturn total",
            "display": "return f'bad {3!r}'",
            "spread": "return [1,*[2,3],4]",
            "choice": "if False: pass\nelif astichi_elif(options): pass\nelse: return 2",
            "maker": "def f(x=7): return x",
            "comp": "return {k:v+1 for k,v in [(1,2),(3,4)] if k>1}",
        }
        defs = [prelude()]
        pack = fragment("return (1,*astichi_hole(parts),4)")
        assembled = pack.fill("parts", "3", order=2).fill(
            "parts", fragment("astichi_bind_external(x)").bind(x=2)
        )
        defs.extend([pack.definition("pack"), assembled.definition("packed")])
        for name, src in sources.items():
            f = fragment(src)
            if name == "choice":
                f = f.fill(
                    "options", "def astichi_elif():\n if True: return 1", order=4
                )
                f = f.fill(
                    "options", "def astichi_elif():\n if True: return 9", order=0
                )
            defs.append(f.definition(name))
        defs.append("""
open AstichiLean
def emptyEnv : Locals := fun _ => none
example : (packed basic emptyEnv).1 = .error (.returned (.tuple [.int 1,.int 2,.int 3,.int 4])) := by rfl
example : (caught basic emptyEnv).1 = .error (.returned (.text "bad")) := by rfl
example : (caught basic emptyEnv).2 "ex" = none := by rfl
example : (cleanup basic emptyEnv).1 = .error (.returned (.int 7)) := by rfl
example : (cleanup basic emptyEnv).2 "e" = none := by rfl
example : (escape basic emptyEnv).1 = .error (.unsupported "unbound unknown") := by rfl
example : (deleted basic emptyEnv).1 = .error (.returned (.tuple [])) := by rfl
example : (deleted basic emptyEnv).2 "x" = none := by rfl
example : (combine basic emptyEnv).1 = .error (.returned (.int 10)) := by rfl
example : (display basic emptyEnv).1 = .error (.returned (.text "bad 3")) := by rfl
example : (spread basic emptyEnv).1 = .error (.returned (.items [.int 1,.int 2,.int 3,.int 4])) := by rfl
example : (choice basic emptyEnv).1 = .error (.returned (.int 9)) := by rfl
example : (maker basic emptyEnv).1 = .error (.unsupported "function") := by rfl
def dictionaries : Machine Locals := {basic with
  mapping := fun pairs => pureE (.items (pairs.map fun (k,v) => .tuple [k,v]))}
example : (comp dictionaries emptyEnv).1 = .error (.returned (.items [.tuple [.int 3,.int 5]])) := by rfl
""")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "Extras.lean"
            path.write_text("\n\n".join(defs))
            result = subprocess.run(
                ["lean", "-DwarningAsError=true", path.name],
                cwd=tmp,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
