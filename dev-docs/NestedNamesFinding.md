# Historical counterexamples for nested outer names

The observations and reproduction below describe the original review
revision. The [focused correction](AstichiLeanNestedNames.md) requires
the two incorrect equalities in this reproduction to fail.

Final [Code P0-8](AstichiLean-ReviewCode-3.md) and
[State P0-6](AstichiLean-ReviewState-3.md) independently identified
the same underlying error. At `804deb8e76e2f9f9186a695d108445329b83aaf9`
the [emitter](../src/astichi_lean/lean.py#L328) turns a nested
`OuterName` into a fixed name even when the outer binding is still a
parameter. A Lean proof about that term may apply to the wrong variable.

| Case with x = 11 and renamed = 22 | Expected | Observed |
|---|---:|---:|
| Child reads the parent's explicitly supplied outer name | 22 | 11 |
| Independently emitted middle with its own outer read and an inserted outer read | 45 | 34 |

The second result is `22 + (11 + 1)`. The fully open form and both
complete assembly orders give `22 + (22 + 1)`. The following reproduction
was run against the committed revision from the package root with Python
3.12 and Lean on PATH. **Success here demonstrates the defect.** Lean
accepts the two different results by definitional equality.

```sh
PYTHONPATH=src python - <<'PY'
import ast,subprocess
from astichi_lean import compile_fragment as f, prelude
parent=f("astichi_import(x,outer_bind=True)\nastichi_hole(body)")
read=f("return astichi_pass(x,outer_bind=True)")
filled=parent.fill("body",read)
outer=f("astichi_import(x)\nastichi_hole(n)")
middle=f("return astichi_pass(x,outer_bind=True)+astichi_hole(b)")
leaf=f(ast.parse("astichi_pass(x,outer_bind=True)+1",mode="eval"))
assembled=middle.fill("b",leaf)
first=outer.bind_identifier(x="renamed").fill("n",middle).fill("b",leaf)
last=outer.fill("n",assembled).bind_identifier(x="renamed")
defs=[prelude()]+[v.definition(k) for k,v in locals().copy().items() if isinstance(v,type(parent))]
print(filled.definition()[:220],assembled.definition()[:255])
proof="""
open AstichiLean
def env : Locals := fun k => some (.int (if k = "renamed" then 22 else 11))
example : (parent basic "renamed" (read basic "renamed") env).1 = .error (.returned (.int 22)) := rfl
example : (filled basic "renamed" env).1 = .error (.returned (.int 11)) := rfl
example : (outer basic "renamed" (assembled basic "renamed") env).1 = .error (.returned (.int 34)) := rfl
example : (outer basic "renamed" (middle basic "renamed" (leaf.operand basic "renamed")) env).1 = .error (.returned (.int 45)) := rfl
example : (first basic env).1 = .error (.returned (.int 45)) := rfl
example : (last basic env).1 = .error (.returned (.int 45)) := rfl
"""
p=subprocess.run(['lean','-DwarningAsError=true','--stdin'],input="\n\n".join(defs+[proof]),text=True,capture_output=True)
print(p.returncode, p.stdout[:640])
raise SystemExit(p.returncode)
PY
```

Closure requires keeping explicit outer names parameterized through
intermediate emission and proving the open, separately emitted, fully
filled and Astichi-materialized routes agree with the same supplied
bindings. Retain row-local masking at a host comprehension and explicit
outer access inside a child-owned comprehension as separate controls.
