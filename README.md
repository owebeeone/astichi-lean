# Astichi Lean

Astichi Lean generates a Lean 4 model from a Python syntax tree. A block
with an open hole becomes a function taking the missing computation as an
argument. The same contract can therefore quantify over every continuation.

The experimental package targets Python 3.12 and later. It uses only the
standard library at runtime. The build uses Hatchling. Generation needs
neither a Lean installation nor a client library. Checking the output
requires Lean 4 with its standard library, tested with 4.37.0.

## Try a guard

Run from the repository root after installing the package or setting
`PYTHONPATH=src`. For a temporary checkout-only session use
`export PYTHONPATH=src` in a fresh subshell and exit it when finished.
Remove `GuardModel.lean` after checking it if you do not need the file.
For an installed copy use `python -m pip install .` in a virtual environment
and `python -m pip uninstall astichi-lean` to remove it.

```python
import ast
from pathlib import Path
from astichi_lean import BlockHole, compile_fragment

tree = ast.parse("""
if not active:
    raise error
astichi_hole(body)
""")
guard = compile_fragment(tree, origin="guard")
assert guard.holes == (BlockHole("body"),)
complete = guard.fill("body", "return 7")
assert complete.closed
assert guard.holes == (BlockHole("body"),)

Path("GuardModel.lean").write_text(
    guard.lean("guarded") + complete.definition("edited") + "\n",
    encoding="utf-8",
)
```

Check the resulting file with `lean -DwarningAsError=true GuardModel.lean`.
That checks the definitions. A behavioural claim also needs an independently
specified theorem. [The test](tests/test_lean.py) proves that an inactive
guard raises the designated error and preserves the input state for **any**
continuation. It also proves that an active guard runs the continuation and
that splitting a conditional into two tests preserves the example's behaviour.

## Astichi integration

### Observe a build from the first binding

Start observation before a piece receives identifiers, including
`compile(..., arg_names=...)`. The client needs an Astichi checkout with
`observe`. Astichi Lean itself imports only the standard library and its
own modules.

```python
from pathlib import Path
import astichi
from astichi_lean import CompositionObserver

with astichi.observe(CompositionObserver(function="fn")) as run:
    piece = astichi.compile("def fn(): return astichi_pass(x), astichi_pass(y)")
    swapped = piece.bind_identifier(x="y", y="x")
    plan = run.finish(swapped)

Path("Swap.lean").write_text(plan.lean("swap"), encoding="utf-8")
```

Run `lean -DwarningAsError=true Swap.lean` to check the assembly equations.
The [parity example](examples/composition.py) also supplies independent
expected results. A generated file alone is a proof candidate.

[CompositionObserver](src/astichi_lean/observer.py) consumes the identifier
requests and selected occurrences from Astichi. Each occurrence has an
operation number and input path. A forwarded use can name both the
previous occurrence and the operation that supplied its new spelling.
At composition the observer fills surviving statement holes in placement
order and leaves name arguments open. `open_fragment` exposes that
intermediate model. Each lexical decision must match a live input.

A [selection check](src/astichi_lean/selection.py) follows physical insertion
paths across saved assemblies. Two copies of the same bound fragment may
select different defaults. For each attempted forwarding, Lean checks that
the owner encloses the reader and that a declaration for that request and
key survives all enclosing defaults. The model uses this result to choose
between the incoming and forwarded names. See the
[discarded fallback example](examples/fallbacks.py).

The [Lean evidence](src/astichi_lean/evidence.py) checks the request
lookups, predecessor and supplier links, and surviving uses for this
assembly. The final equations compare the applied model with a fresh
translation of the executable. The observer uses Astichi's selected
paths and lexical decisions directly. These remain trusted inputs.
`compile_fragment` on source alone can explore symbolic compositions.
It cannot certify how Astichi actually bound a cross-piece use.
Use a fresh observer per build. Missing history stops verification.

See the [coverage and limits](VALIDATION.md#composition-observer) for
the supported operations and what Lean actually checks.

### Inspect one materialization

For a complete composition, request a binding snapshot **before** calling
`materialize()`. This requires an Astichi checkout with `binding_snapshot`.
Astichi Lean consumes the records through a structural interface and
has no runtime dependency on Astichi or YIDL.

```python
from pathlib import Path
import astichi
from astichi_lean import compile_bindings

b = astichi.build()
b.add.Host(astichi.compile("def fn():\n astichi_hole(a)\n return renamed"))
wrapper = astichi.compile("class C:\n astichi_import(x)\n astichi_hole(b)")
b.add.Wrapper(wrapper.bind_identifier(x="renamed"))
b.add.Leaf(astichi.compile("astichi_import(x, outer_bind=True)\nz=x"))
b.Host.a.add.Wrapper()
b.Wrapper.b.add.Leaf()
snapshot = b.build().binding_snapshot()
plan = compile_bindings(snapshot, function="fn")
Path("Bindings.lean").write_text(plan.lean("exampleFn"), encoding="utf-8")
```

Run `lean -DwarningAsError=true Bindings.lean`. This checks two equalities
for any machine. Applying the open definitions with Astichi's names and
block arguments must produce the bound model. That model must also equal
a separate translation of the executable tree. Use `plan.definition(name)`
when the prelude is already present. `plan.fragment` alone omits these checks.
The [working example](examples/binding_snapshot.py) also checks values under
a small class model.

Each assembly has a `template` with open slots, `bindings` pairing identifier
slots with decisions, ordered `children` pairing block slots with assemblies,
a bound `fragment` and its `reference`. Slot names and occurrence numbers are
local to a snapshot. Only surviving statement insertions are reopened.
Expression, clause and signature insertions are already realized. A snapshot
proves nothing about other assemblies or the correctness of Python itself.

To model an open source fragment without a built client, use
`compile_fragment(piece.tree, origin="setter", function=setter_name)`.
Generating a model never executes the Python source or imports the libraries
mentioned in it.

[The guard consumer](examples/guard.py) accepts two trees. It binds the
transaction index and slot names, selects the default comparison or fills
the comparison hole, and appends [a small helper model and
theorems](examples/Guard.lean). Lean checks rejection for arbitrary values,
pending slots and continuations. A positive example permits an active write.
A deliberately wrong group allows an unauthorized pending edit.

This demonstrates the API from the client side. Production Astichi and
YIDL do not yet invoke the new package automatically.

## Compose a factory call

```python
from astichi_lean import compile_fragment

target = compile_fragment("result = compute(**astichi_hole(args))")
argument = compile_fragment(
    "astichi_funcargs(param__astichi_arg__="
    "astichi_pass(provider__astichi_arg__, outer_bind=True))"
)
bound = argument.bind_identifier(param="size", provider="count")
call = target.fill("args", bound)
assert call.closed
print(target.definition("openFactory"))
print(bound.definition("sizeArgument"))
print(call.definition("filledFactory"))
```

The assembled call represents `result = compute(size=count)`. The open
factory takes a list of named computations. The contribution supplies that
list via `(sizeArgument m).keywords`. Reading `count` happens when the call
evaluates its arguments. An exception skips the remaining arguments and
the invocation.

| Call site | Lean parameter | Accepted contribution |
|---|---|---|
| `f(astichi_hole(args))` | `Arguments S` | Positional and named arguments. Named entries follow the call's explicit keywords. |
| `f(*astichi_hole(xs))` | `List (Expr S)` | Positional arguments only |
| `f(**astichi_hole(kw))` | `List (String × Expr S)` | Named arguments only |

Use `astichi_funcargs()` for an explicit empty contribution. Call sites
retain their authored order, and each site sorts contributions by `order`
with insertion order breaking ties. The generator rejects duplicate known
keywords, including collisions introduced by a later binding. A duplicate
supplied directly to an open Lean call produces `Exit.unsupported`.

The [Lifecycle example](examples/factory.py) builds the factory from two
real composables, then independently asks Astichi for its executable AST.
[Lean compares the models](examples/Factory.lean) and checks which provider
reaches a test helper. The example also compares an imported transaction
index against the one in a materialized dispatch branch.

## API

| Operation | Result |
|---|---|
| `compile_fragment(source, origin=..., function=...)` | Snapshot Python source or an AST module, statement, expression or expression tree. A named function projects its body only. Arguments and enclosing names are supplied by the caller. |
| `fragment.root` | Immutable [operation tree](src/astichi_lean/ir.py) with no Lean dependency. |
| `project(fragment, node, start=..., stop=...)` | Select an existing block or loop by identity. Optional statement bounds select a slice of a block. |
| `fragment.holes` | Unresolved blocks, expressions, call arguments, sequence elements, parameters, clauses, externals, identifiers and imported names in traversal order. Repeated references to one external share one parameter. |
| `fragment.arguments` | True for an argument contribution, which has Lean type `Arguments S`. |
| `fragment.fill(name, child, order=0)` | Return a new fragment. Variadic contributions accumulate in order. An expression accepts one expression. Child holes remain open. |
| `fragment.fallback(name)` | Select the authored default block. An explicit empty insertion replaces the default with a no-op. |
| `fragment.bind(**values)` | Bind scalar externals to an integer, Boolean, string or `None`. |
| `fragment.bind_identifier(**names)` | Supply Python identifiers for `name__astichi_arg__`, `astichi_import(name)` and value-form `astichi_pass(name)`. These become Lean strings. |
| `fragment.issues`, `fragment.closed` | Inspect static limitations and check for unresolved holes or unsupported syntax. A closed fragment can still need outer names or a runtime helper contract. |
| `fragment.structure()` | Inspectable JSON containing the syntax snapshot, insertions, bindings and unsupported nodes. This experimental representation is not a stable wire format. |
| `fragment.definition(name)` | A Lean definition for a shared prelude. Unsupported syntax raises `Unsupported` with origin, location and insertion path. |
| `prelude()`, `fragment.lean(name)` | Get the shared Lean semantics or a complete standalone file. Use fresh Lean identifiers for names. |

String inputs are statement blocks except when filling an expression hole.
Use `ast.parse(text, mode="eval")` to compile a standalone expression.
Keep block and argument hole names unique. At module level a direct
`astichi_import(x)` threads the same identifier through authored reads,
writes and comprehension targets, including free uses in nested definitions.
An import declared inside a function supplies inserted fragments and holes
in its signature. Ordinary references to the imported identifier in its body
follow the resolved name. When a private insertion competes for that name,
use a binding snapshot so Lean receives the actual hygiene decisions. A class import supplies
base and decorator holes as well as body holes. Imports propagate
through intermediate insertions, including wrappers with no declarations. Argument payloads
declare imports with `__astichi_ph_0__=astichi_import(x)`. The directive
contributes no Python call argument.

The distinction follows the Python AST. Each target in a flat unpacking
loop is a name node, so an imported identifier can select its storage
slot. The alias in `except BaseException as x` is a string. It stays
`x`, including the deletion on exit, even when the read inside the
handler becomes `renamed`. Class and function names also keep their
spelling unless they have an explicit `__astichi_arg__` identifier slot.

Use `outer_bind=True` for a same-name outer reference. An enclosing
`astichi_export(x)` can supply a direct import. This closes the import hole
but leaves the external spelling as a Lean name argument until an enclosing
import resolves it. For a standalone export and reader, apply the composed
term as `shared m "x"`. A further enclosing rename can reach the reader
without renaming the exporting fragment's own assignment to `x`.

The client owns hygienic renaming and wiring across siblings. Bind separate
siblings before insertion if they need different names. For a nested
definition rebinding an inherited import, or two nested fragments supplying
incompatible bindings for one import, use the materialized tree. The
source interface reports these conflicts as unsupported. An open import
and an independently fixed name can become compatible after matching
`.bind_identifier` calls.

**Binding limits.** The source-only interface rejects the ambiguous class
and late-bound slice from the [earlier review](dev-docs/BindingIdentityReviewFindings.md).
Ordinary names affected by a class import also require binding evidence.
Call `compile_bindings` on the whole assembly before selecting the slice.
See the [parity checks and limits](VALIDATION.md#binding-snapshots).

Inside a function, use an explicit `astichi_pass` to share a read across
fragments, including a read of an injected parameter. Two ordinary reads
with the same spelling in different fragments can refer to distinct names
after Astichi allocates storage. The resolver conservatively rejects
overlaps that lack a shared binding. Inline expressions, comprehension
targets and class headers participate even in unreachable code.
For an ordinary write to share the host's storage through a chain of
blocks, forward the import through each intervening block. A wrapper
without that import can preserve the spelling while Astichi allocates
a private variable for the write.

An inserted `astichi_import(x, outer_bind=True)`
followed by `x = 1` writes through the host's binding for `x`. An ordinary
local assignment in another fragment has its own identity. If that
private name collides with a host read, `.definition()` raises
`Unsupported`. Use the executable tree or keep the assignment target
open as `slot__astichi_arg__` and call `.bind_identifier(slot=fresh)`
with the actual private name from Astichi. The [worked example](examples/identity.py)
compares both binding orders and the independently emitted terms with
the client's tree. Guessing the allocator's suffix can invalidate a proof.

### Plugging independently generated terms

For an expression named `checkX`, the generator emits a value computation
`checkX` and a companion `checkX.operand` of type `Operand S`. Supply the
companion at expression holes. Its `value` and `test` computations are two
ways to evaluate the same syntax. Only the selected one runs. In
`if x or False` a truthy `x` jumps immediately. In
`return not (x or False)`, the inner expression returns `x` and the
negation tests it again. A client constructing a pair by hand is responsible
for the relationship between the two computations.

A free `astichi_pass(x, outer_bind=True)` or
`astichi_import(x, outer_bind=True)` takes an explicit `_outer_x : String`
parameter. Repeated uses of the same free name share one parameter across
all nested parts. Parameters appear in first-use order alongside holes.
If `openName` imports `x` and takes a block and `readName` returns that
outer reference, use `openName m "other" (readName m "other")`. Independently
supplied names must agree. Apply independent terms only to valid
bindings. Check the same names with `bind_identifier` before relying on
an application. A caller passing raw strings to Lean can otherwise bypass
the assembly's checks for shadowing or duplicate parameters.
Those checks use live contributions. A parameter or assignment inserted
into a function can shadow the effective name of an import. A replaced
fallback no longer contributes a local binding or identifier demand.

An Astichi composable can already contain a marker such as
`astichi_pass(x, bound=True)` after calling Astichi's
`.bind_identifier(y="x")`. The marker can still be renamed by an
enclosing import. Pass the composable's public tree to `compile_fragment`
to preserve that behavior. With no supplier this marker also takes
`_outer_x`. Astichi Lean's `Fragment.bind_identifier`
supplies a final Lean string. Use it once you know the effective name.
For a chain `y` to `x` to `renamed`, the final string is `"renamed"`.

Each assembly keeps its authored syntax. A single resolution phase links
name occurrences, records what later fills can supply, checks binder
conflicts and selects the call interpretation. It runs again on each
new assembly. Use nodes from `fragment.root` for `project`. A projected
statement block retains enclosing suppliers for future explicit reads
without applying those substitutions to its ordinary names.

Python's `.fill` links references to visible suppliers. Any free outer
name left after filling still needs an argument, even when `.closed` is
true. For example, if `middle` contains only a filled block that reads
an outer `x`, apply `middle m "other"` for the rename or `middle m "x"`
to keep the original spelling. Earlier versions silently chose `"x"` for
nested reads. Regenerate those definitions and pass any newly exposed
name arguments explicitly.

A computation in a comprehension filter or result takes the current
machine. The hole in `[astichi_hole(element) for x in xs]` has type
`Machine S → Operand S`. Use `fun row => checkX.operand row "x"` to read
the row's local `x`. After filling this hole with a free outer read, pass
`"x"` to the filled term for the same result. An ordinary unbound
`astichi_pass(x)` still needs a supplier such as `.bind_identifier(x="x")`.

If a module-level import renames a host row to `"renamed"`, supply
`fun row => checkX.operand row "renamed"` to read that row. An inserted
comprehension with its own target `x` keeps its separate key when the
host was bound before insertion. Conversely,
a function-local import can supply `"renamed"` to a child while the row
itself remains `"x"`. A separate import in an argument payload remains
visible through rows that bind other names.
The same extra machine argument applies to call arguments and element
lists used there. Identifier and external value parameters stay constant.
See the [scope comparisons](examples/scope.py) for working applications.

#### A rename applied after insertion

Suppose a root imports `x` as `renamed`. Its middle block returns an
expression supplied by a leaf. The leaf is
`[astichi_pass(x,outer_bind=True)+1 for x in [9]]`. Both versions read
`renamed`. Which value they read depends on the middle block.

| Middle block | Effective expression | Result with renamed = 22 |
|---|---|---|
| `return astichi_hole(b)` | `[renamed+1 for x in [9]]` | `[23]` |
| `astichi_import(x,outer_bind=True)` followed by the same return | `[renamed+1 for renamed in [9]]` | `[10]` |

`fill` tracks the difference automatically. When applying independent
Lean terms, the explicit read and the enclosing rename are separate
inputs. Use the ordinary operand in the first case. In the second,
apply the generated `inScope` companion with the enclosing rename.

```lean
def renameX (k n : String) := if n = "x" then k else n
-- For a machine m and the effective spelling k
-- transparentMiddle m (leaf.operand m k)
-- importingMiddle m k (leaf.inScope m k (renameX k))
```

The last argument of `inScope` maps authored names to their effective
spellings. It returns an operand for expressions, so use its `.value`
for a value-only insertion. Argument and parameter payloads keep their
usual result types. A block or clause containing a plain open shell
import also gets this companion, even through a transparent wrapper.
Use it on the prefilled intermediate when a parent supplies that import
after insertion. Both independently emitted groupings of a wrapper and
an importing child take the same map.

Statement and parameter contributions start fresh scopes. An inserted
parameter keeps its spelling and the ordinary names in its default.
An explicit outer read can still cross that boundary. A default supplied
as an expression to an existing parameter follows expression rules.
In contrast, Astichi applies argument and conditional clause imports
to the assembled payload, including expressions inserted later. Bind
those imports with their effective names even for direct application.
Projection retains the enclosing name declarations when selecting a
whole conditional branch, an inner block or a slice. A slice still
omits executable statements outside its selected range.

An argument or clause import can give the row and the read different
spellings. For example, a payload maps `y` to `x` and the parent maps
`x` to `renamed`. The inserted row binds `x` but its explicit outer read
uses `renamed`. For an independent payload with one import, use
`payload.inScope m "renamed" (fun n => if n = "y" then "x" else n)`.
The same map applies to ordinary names authored in the carrier itself.
The final string alone cannot describe this chain. When a carrier
binding overlaps another enclosing import's source or destination,
the fragment reports an ambiguous binding. Compile the materialized
tree in that case. This conservative check can also reject two names
that deliberately share a destination.

Earlier definitions lacked this distinction. Regenerate affected terms
and use the matching map when wiring them by hand. Lean can check an
equation about the wrong wiring if the caller supplies the wrong map.
The [resolution fixture](examples/resolution.py) checks these applications
against the names in the executable tree.

Signature holes accept `def astichi_params(...): pass` fragments of type
`Parameters S`. A conditional target accepts `def astichi_elif(): ...`
contributions of type `Clause S`. Each clause receives the remaining chain
as its continuation. A starred hole in a tuple or list receives a sequence
of element expressions. The generator checks known parameter names and
their order after each insertion and binding.

## Check a recursive algorithm

[The graph example](examples/graph/__init__.py) translates a complete
operation and selects the visitor, driver and supporting statements from
that same immutable tree with [`project`](src/astichi_lean/projection.py).
The [Lean proof](examples/graph/Proof.lean) shows that the generated
callback implements one step of depth-first search and that the generated
driver agrees with the [reference graph traversal](examples/graph/Graph.lean).
This statement concerns the model of the two projections with the example's
machine. For a closed finite graph, success is equivalent to acyclicity. On success
each vertex occurs once and every prerequisite occurs earlier.

The Python package has no graph algorithm, domain names or dependency on
its client. The example supplies [names](examples/graph-bindings.json),
an abstract machine and a hand-authored mathematical argument. This
argument uses the visitor's control structure and may need revision for
a different algorithm. It starts with a resolved graph. The conversion
of declarations into that graph remains a separate obligation.

## Meaning and limits

[The lowering pass](src/astichi_lean/lower.py) translates statements and
expressions independently. [The emitter](src/astichi_lean/lean.py) composes
them using [the Lean library](src/astichi_lean/Semantics.lean).
An effect returns both an outcome and the state at that point. Only normal
completion continues the surrounding sequence. Return, raise, loop control
and unsupported operations have distinct outcomes.

- Supported forms include scalar literals, local assignments, selected
  arithmetic and comparisons, short-circuit Boolean expressions, conditions,
  positional and named calls, attribute and indexed loads and stores,
  and ordered blocks. A call with named arguments uses `Machine.invokeNamed`.
  A call with no remaining keywords uses `Machine.invoke`.
- Tuple construction, starred sequence elements, dictionary and set
  literals, simple dictionary comprehensions, generator expressions,
  slices, local deletion, formatted strings, flat loop unpacking and
  `try/except BaseException` are represented. The filter must denote the
  standard catch-all. The translator rejects a filter subject to a shell
  import since it could become a narrower exception type. Only a raised exception
  enters that handler. Return and unsupported effects propagate.
- A declaration passes its evaluated defaults or bases, decorators,
  explicit nonlocals and delayed body to the relevant operations.
  `Machine.closure` and `Machine.buildClass` supply function and class
  creation. Import resolution, generator iteration, context protocols,
  formatting and collection operations can also require a client model.
  Clients are responsible for lexical scope, recursion and object semantics.
- The loop model covers finite list iteration, break, continue, loop else,
  bounded while and single-generator list comprehensions. A while loop needs
  an explicit iteration budget. Exhaustion produces an unsupported outcome.
  Keyed calls resolving to `sorted` with a single direct attribute key
  such as `lambda v: v.rank` assume the standard sorting function, pure
  total integer keys and finite input lists. A local callee may be a
  plain name or an explicit `astichi_pass` reference. Both use the same
  resolved spelling. A shadowed shell import in a lambda is unsupported.
  For a sort whose callee or key syntax is itself assembled from an
  expression hole, use the materialized tree. An independent operand
  carries computations and cannot communicate that syntax to the caller.
  A rename to a different callee uses ordinary lookup, lambda construction
  and call semantics. The declared keyword, lambda binder, receiver
  and attribute can take symbolic names. An external attribute requires
  a text value. The specialized key lambda must be present in the host.
  Supplying it inside a combined or keyword payload is unsupported. Empty
  payloads alongside an authored key are valid.
  A keyed sort with a call hole takes an argument
  contribution. The specialized model requires exactly one positional
  input and no extra keywords.
- A `Machine S` supplies the state and operations for a given client. The
  reference `basic` machine implements a limited scalar and list model.
  Object identity, mutation through aliases, helper functions and method
  dispatch require explicit interpretations. Missing operations propagate
  `Exit.unsupported` rather than silently allowing an edit. An obligation
  must require the intended result, including the correct exit kind.
- Unsupported syntax retains its structure and blocks executable emission.
  Typed exception filters, `finally`, arbitrary dynamic argument expansion,
  annotation evaluation, asynchronous execution and payload-local exports
  remain outside the subset. A function may forward its own variadic
  positional parameter.
- The proof applies to the model, subject to the client's assumptions.
  AST extraction, lowering, correspondence to the final materialized
  Python and helper contracts are trusted. No universal Python correctness
  or automatic proof discovery is claimed.

## Reproduce

```sh
PYTHONPATH=src python -m unittest discover -s tests -v
uv build
```

The Lean tests skip when `lean` is absent. The optional [resource
survey](examples/survey.py) also needs the sibling checkouts and a
compatible YIDL development environment. It checks every definition and
the guard, factory and graph proofs in a temporary directory. The command
below adds independent replay and saves a standalone Lean file. Use
`--exercise` only with a trusted fixture. That option executes the Python
operation, compares results and runs identifier-renaming and fault checks.
Both `--exercise` and `--replay` default to off. Without `--cycle-output`,
all output is temporary. With it, the command creates a new file only
after every requested check passes. Choose a fresh path each time. Remove
the saved proof when finished, for example with `rm dist/Cycle.lean`
if you created that file below.

```sh
mkdir -p dist
PYTHONPATH=src:../astichi/src:../yidl/src ASTICHI_LOWER_ENGINE=python \
  ../yidl/.venv/bin/python examples/survey.py \
  ../yidl-lifecycle/src/yidl_lifecycle/yidl/lifecycle_base.yidl \
  --replay --exercise --cycle-output dist/Cycle.lean
lean -DwarningAsError=true dist/Cycle.lean
```

See [validation notes](VALIDATION.md) for coverage, the PastaLean comparison
and the limits of those measurements.
