# Evidence and limits of Astichi Lean

## What ran

The wheel installed offline without runtime dependencies in fresh Python
3.12, 3.13, 3.14 and 3.15 environments. All 59 tests passed in each
environment with Lean 4.37.0 available. The standard-library tests
exercise guards, loops, comprehensions, exceptions, refactoring, fallbacks,
ordered argument insertion, identifier binding and nested imports. The
package can emit the Lean modules without launching Lean.

[The optional survey](examples/survey.py) read the actual Astichi trees in
the compiled Lifecycle base concept. It checked the following snapshot.

| Lean representation | Resources |
|---|---:|
| Whole block, including declarations | 84 |
| Argument payload | 14 |
| Parameter contribution | 5 |
| Conditional clause | 18 |
| Unsupported | 0 |
| **Total** | **121** |

Lean accepted one direct definition per resource. The previous survey
admitted 104 resources and used function-body projections for 43 of them.
The current survey has no projection fallback. It stops at any untranslatable
resource. Leanchecker replayed the survey, scope, guard, factory, graph and
renamed graph modules. The count measures translation. Some definitions
are open terms or require client implementations of machine operations.

## Cycle checker

[The graph proof](examples/graph/Proof.lean) uses the same lowering and
emitter as the other resources. The client identifies names using
[bindings](examples/graph-bindings.json). No earlier Python traversal
translator participates. The proofs about paths and ordering in
[Graph.lean](examples/graph/Graph.lean) reuse the mathematical argument
from YIDL's traversal experiment. The new proof establishes that the
generated visitor and root loop compute that reference traversal.

1. The survey compares the Astichi tree with the generated YIDL operation
   after its context initialization. It emits the complete operation and
   selects the relevant subtrees from the very same IR.
2. The input theorems check both keyed sorts. Setup checks initialization,
   the nonlocal flag, parameters and installation of the visitor. The
   first-report theorem checks that incrementing a clean counter causes
   the skip-publication branch to execute.
3. A client machine models sets, the active stack, reverse output order,
   ordered adjacency and recursive calls. Membership reads use the
   current frame. The callback runs with a decreasing recursion budget.
   The proof establishes agreement at every depth and proves that one
   more than the number of input vertices suffices on a closed graph.
4. For any finite list of vertices whose edges stay in the list, acceptance
   is equivalent to acyclicity. Rejection identifies a vertex on a cycle.
   On success, output contains exactly the input vertices, once each, and
   each provider occurs before every consumer that depends on it.
5. Lean reports only standard axioms for these claims. The example also
   passes when every mapped identifier is renamed and the same proof
   is used with corresponding bindings.

### Evidence against accidental success

The optional client exercise ran the full Python operation with synthetic
records and compared its result with the generated Lean traversal on all
531 directed graphs of zero through three vertices, including self-loops.
It used forward and reverse ordering for each graph. All 1,062 runs agreed
on the exact order or first cycle witness.

Thirty-two isolated source mutations failed during the proof. They altered
the two record sort keys, two membership guards, publication order,
recursive argument, stack cleanup, cycle flag, finished-set update,
initialization, root visit, diagnostic counter or publication gate.
Nineteen controls came from review. They include reading a root in place of a
neighbor, passing the record instead of its key, using a string in place of
an ID, losing the recursive path or its lookup, skipping the cycle check,
raising after setting the flag and breaking counter setup or capture.
The second review added two attempts to access the root collection from
the callback and one read of the flag immediately after setting it.
The last six cover a missing diagnostic local, two out-of-scope key reads,
a null subscript, a zero slice step and a mutating generator in the search.
The client only abstracts rendering over its diagnostic witness. It still
trusts that rendering is pure and that the diagnostic write succeeds.
Each changed program still translated. A failed proof indicates a broken
argument and does not itself establish a counterexample.

### What a green proof means

The initial implementation passed all 1,062 comparisons but also accepted
a deliberately broken recursive call. In a two-vertex graph where 0 needs
1, Python visited 0 again and returned a false cycle. The first graph
machine used one value for the current root and provider. It also treated
the string `'here'` as a reference to the current vertex. Both mistakes
could erase a source change before Lean saw its effect.

The corrected client uses separate binding and symbol constructors, checks
which loop owns each value and requires a record key at the root. The
`childBinding` and `rootBinding` equations check the actual arguments for
any machine. The recursive machine checks that each supplied path extends
the active ancestors with the requested vertex. Losing the path used to
pass even when Python raised `ValueError` on a self-loop. The client now
checks that the searched ID occurs on the path. The reporter setup checks
counter initialization, capture and the position of the increment relative
to delivery. The driver has the actual root list. A visitor has no such input and
rejects attempts to read it. The same frame sees the stored flag after
a diagnostic. A separate theorem tests entry after the cycle flag is set.

The chain to inspect is `refinement` (generated callback), `driverRefinement`
(generated root loop) and `correct` (the verdict for every closed input).
`accepts`, `rejects` and `ordered` give the consequences. Neither that
chain nor `fromRecords` executes the generated definition `operation`.
The latter theorem takes a resolver as a parameter and assumes its graph
is closed. A resolver that silently drops a real dependency can still
satisfy that premise. The full-operation comparisons test this gap only on
the enumerated inputs. Neither injected fault is evidence of a defect in
the original Lifecycle traversal.

### Proof boundary

The graph proof assumes resolved dependencies and the neighbor order
delivered by sorting. Parameter resolution, the correctness of the
complete fact builder and end-to-end execution of generated classes
remain unproved. The proof checks separate projections of one operation.
Its handwritten argument depends on the visitor's control structure,
including the two initial guards and single inner loop.

The abstract machine stops at the first reported cycle. Diagnostic text,
path rendering, external I/O, side effects during later unwinding and
CPython recursion limits are outside the contract. Observation of the
counter and its gate assumes a successful diagnostic write and shared
storage. The Python-to-IR translation, binding map, machine interpretation
and correspondence to Python remain trusted. The finite comparison is
independent evidence for that boundary.

## Composition checks

[The scope fixture](examples/scope.py) compares nested imports and
comprehension insertions with independently materialized Astichi trees
for arbitrary machines. Regression tests use different local and outer
values, tuple unpacking, duplicate targets and stateful truth tests.
The open predicate, imported block, shadowed row and keyed sort are
also compared with the terms produced after filling their holes.
For the [nested name cases](dev-docs/AstichiLeanNestedNames.md), Lean
compares the open application with a separately emitted intermediate
definition for every machine and supplied name. Five ways of filling
and binding each example match the translation of Astichi's executable
tree for `x="renamed"`.
The intermediate row example returns `[45, 45]`. Two argument payloads
carry the same rename across an inner comprehension. With positional
and keyword calls respectively, both insertion orders return `[23, 23]`
and `[[23], [23]]` on the example machine. Their independently emitted
arguments require no additional name for the bound import.

A host row renamed to `renamed` survives insertion of a second row named
`x`. The two-element example returns `[[2,2],[3,3]]`. Function-local
imports instead leave the target spelling alone. Whole-function and body
checks both yield `[23,23]`. The fixture also checks dictionary and
generator binders, an intervening export and a prefilled conditional
clause. The conflict test rejects overlapping independent renames. In
one such assembly with an outer `x="renamed"`, a middle `x="other"` and
a leaf asking for the outer `x`, Astichi emitted `other + (renamed + 1)`.
Resolving both reads to `other` would silently change their meaning.

For a four-part chain with a transparent wrapper, all five ways to
group the insertions return 22. The signature example binds the default
of parameter `k` to `renamed` regardless of whether the parameter or the
name is supplied first. The mixed middle and leaf return 45 with both
a serialized `bound=True` marker and a leaf bound through Astichi's API.

The [resolution checks](examples/resolution.py) extend the scope fixture
from 168 to 363 Lean examples. They exercise all five binding and insertion
orders for the exception alias, class bases, class decorators and the
paired comprehension cases. For flat unpacking, both binding orders and
the standalone bound loop agree with the materialized trees. Lean checks
the independent terms for arbitrary machine and supplied name. The
materialized comparison uses the concrete spelling `renamed`.

With the exception object in `error`, the handler returns 22, deletes
`x` and preserves `renamed`. The loop returns 1 and writes the first
component to `renamed`. With the same supplied name, the inner row
returns `[10]` through the importing block and `[23]` through a transparent
block. The cases cover explicit, serialized and Astichi API-bound reads.
As negative controls, Lean rejected the old exception result, loss of
`renamed`, writing to `x` instead of `renamed` and both swapped row results.

After [review](dev-docs/AstichiLeanResolution-RemPlan-1.md), two wrapper
groupings and five completed assemblies each agree on `[10]` for an
importing statement block and an argument payload. The direct keyword
and conditional clause payloads also produce `[10]` across six orders.
The inserted parameter retains its spelling and its default evaluates
to `[23]`. Lean rejected the opposite result in each of the four cases.
The translator rejects a replaceable exception filter, including when
the filter name also appears as the handler alias.

The [second remediation](dev-docs/AstichiLeanResolution-RemPlan-2.md)
compares projections with the materialized conditional branch. Both
projection routes store `[10]`. For overlapping imports, independent
clause and argument applications allow distinct read and row spellings,
producing `[23]`. Binding a single ambiguous spelling instead blocks
emission in every order. The renamed sort checks an unbound read and
a successful call whose machine records the lookup. Four further
negative controls failed as intended, covering the projected branch,
both overlapping carriers and the erased callee.

The [last local correction](dev-docs/AstichiLeanResolution-RemPlan-3.md)
adds projections of the inner assignment and the branch slice. Both store
`[10]`. A row authored in the carrier gives `[23]`, and combining the
explicit read and the authored read gives 34. Renaming a keyed call to
`sorted` restores builtin behavior in all five orders. The reverse case
still records the call. A duplicate lambda parameter introduced by
substitution fails in every order. Seven more incorrect equations were
rejected, bringing the total to 20 negative scope controls.

The [single resolution phase](dev-docs/AstichiLeanNamePhase.md) extends
the same fixture to 425 Lean examples. The added cases compare plain
and explicit callees, including `outer_bind=True` and `bound=True`,
against the executable tree and independent application in both rename
directions. They also compare projection before and after filling the
inserted body and a nested branch. With `x = 11` and `renamed = 22`,
an explicit read plus one returns 23. An ordinary read plus one returns
12. The diagnostic checks in [test_review.py](tests/test_review.py)
cover lambda shadowing and the limit of splicing whole operands into a
specialized call.

The [first remediation](dev-docs/AstichiLeanNamePhase-RemPlan-1.md)
extends this to 456 examples. Independent, bound and materialized calls
agree for symbolic receivers, keyword names, binder names and external
attributes. Three empty argument shapes preserve sorting. A supplied
opaque key produces an unsupported result on the open host and blocks
static emission when supplied to a known sort. Projection and symbolic
parameter collision controls run in both orders. The offline wheel
passed 36 tests on each supported Python version.

The [second remediation](dev-docs/AstichiLeanNamePhase-RemPlan-2.md)
checks live parameter and statement bindings and discarded fallback
inputs. The forwarding checks compare symbolic and literal callees with
empty keyword payloads in both orders. The scope fixture now has 465
examples. All 38 wheel tests passed on each supported Python version.

The [final local correction](dev-docs/AstichiLeanNamePhase-RemPlan-3.md)
retains a named function's excluded bindings in a return slice. It
checks local import collisions against the local spelling and standalone
serialized suppliers against their default spelling. The same serialized
fragments under a distinct enclosing rename agree with the materialized
tree in all five orders. This brings the fixture to 475 Lean examples
and the offline suite to 40 tests per supported Python version.

The [binding identity fixture](examples/identity.py) brings Scope to
515 examples. It checks the private write against a real Astichi name,
explicit writes through imports, separate reads of the original spelling,
loop targets and both binding orders. The ambiguous raw composition and
its projections must fail before Lean emission. The offline wheel suite
at this point had 42 tests per supported Python version.

[Binding remediation 1](dev-docs/AstichiLeanBindingIdentity-RemPlan-1.md)
adds real client checks of competing supplied writes, operand reads,
class bases and suites, and comprehension targets. CPython runs the
fixed fixtures with only `renamed` initialized to 22. An unbound read
raises `NameError` in Python. Lean's basic machine reports that exact
unbound name as unsupported. This checks detection of a missing binding.
It does not model Python exception handling. The two positive controls
use explicit sharing and a noncompeting row respectively. Scope reaches
535 examples, 41 incorrect equations fail separately and the offline
wheel passes 43 tests on each supported version.

[Binding remediation 2](dev-docs/AstichiLeanBindingIdentity-RemPlan-2.md)
uses the same declaration and lexical lookup functions during collection
and emission. A projected class body must still satisfy enclosing
collision checks. The new fixtures check class storage, bindings supplied
by a writer's own import and the effect of late substitution on inline
expressions. All 541 Scope examples check. Lean rejects 47 deliberately
wrong equations, and each installed wheel run passes 44 tests.

[Binding remediation 3](dev-docs/AstichiLeanBindingIdentity-RemPlan-3.md)
covers a class-local supplier in an unreachable branch and chains with
an omitted intermediate import. One early diagnostic test assumed the
writer was shared in both cases. The client's output shows why only the
uninterrupted chain can use the host key in that example. Scope now has
563 examples. Lean rejects all 51 deliberately wrong equations.

Hand-wired open terms require matching name arguments, the generated
operand pair and any applicable [shell rename](README.md#a-rename-applied-after-insertion).
Both sides use the same lowerer and Lean semantics. These are model
equalities for the listed assemblies. The tests leave general Python
correspondence and client hygiene as assumptions.

The [factory fixture](examples/factory.py) takes
`InitVarDefaultFactoryEvalNoInit` and `DefaultFactoryLocalArg` from
Lifecycle. It passes the bodies and names to Astichi Lean and independently
uses the Astichi builder to obtain an executable tree. The
[theorems](examples/Factory.lean) establish three properties.

- Applying the open factory to the contribution's named arguments agrees
  with filling the hole, for any model machine.
- The result equals the translation of Astichi's executable tree for this
  assembly. The same comparison succeeds on the inserted
  `RequiresValidationBranch` for transaction index one. The surrounding
  dispatch chain is outside that theorem.
- With a helper that returns its sole `size` argument, an arbitrary provider
  value reaches the result slot. Binding the provider to a different
  variable returns a different result for the supplied witness.

As a negative control, changing just the `"count"` read in the generated
`composedFactory` to `"different"` broke `plugging`, `materialized` and
`usesProvider`. The independent obligation and the builder input stayed fixed.
Both translation paths still use the same Python lowering and Lean semantics.

The guard example checks a stronger and narrower property. It models
the helper that requires an active transaction, then proves that the
generated setter reaches that helper with the supplied group and preserves
the pending value on rejection. It leaves the comparison body open.
The separate `plugIdentity` theorem checks that inserting the identity
comparison preserves both outer names. An active example reads the
setter locals `current` and `next_value` and writes 7 over a current
value of 0. Distinct integers cannot be identical. The fixture leaves
identity of equal integers unsupported.
The expected group comes from the example. Changing the binding from one
to zero causes the wrong-group witness to succeed when only zero is active.
The example does not prove the upstream group assignment or real helper.

## Composition observer

**[GO for staged placement](dev-docs/CompositionObserver-Decision-2.md).
NO-GO for general composition.** The independent [Code](dev-docs/CompositionObserver-ReviewCode-1.md)
and [State](dev-docs/CompositionObserver-ReviewState-1.md) reviews closed
the previous cases and found new binding failures. See the
[dispositions](dev-docs/CompositionObserver-RemPlan-2.md). The results
below cover the named fixtures.

The [live fixture](examples/composition.py) checked 142 programs on both
lower engines across Python 3.12 through 3.15. All eight runs produced
byte-identical Lean modules and event digests. Lean 4.37.0 accepted 995
checks and Leanchecker replayed the module.

| Checks | Count | Comparison |
|---|---:|---|
| Binding evidence | 564 | Selected outputs against requests, predecessor links, forwarding suppliers and surviving inputs |
| Assembly | 284 | Open application and executable correspondence for each program, quantified over the model's machine |
| Basic machine | 139 | Independently expected return values |
| Emission and recompilation | 6 | Bound and recompiled model equations for swaps |
| Early binding | 1 | Direct pass swap against the first term built at binding time |
| Class body | 1 | The projected class stores 22 then 11 |

All 142 programs also ran in Python with independent expectations.
The fixture compares observed and ordinary builds, including sibling
bindings, multiple owners in both orders, nested and staged insertions,
private and shared writers, and recompiled input. In the staged case,
an inner `x → z` followed by an enclosing `z → y` must yield `y`.
Changing the enclosing request to `x → y` must leave `z` intact. A saved
root wrapped twice must perform a requested swap only once.
Attribute access and a nested call use Python for the concrete result.
The class case has the separate projection above.

Seven controls refuse altered or incomplete evidence, capture, duplicate
batches and unsupported syntax. The [observer tests](tests/test_observer.py)
also change just one request in the generated Lean, leaving the executable
and selected result intact. Lean rejects the change. Two requests leading
to the same final syntax retain distinct evidence. The tests disable the
symbolic resolver to check that it cannot supply a missing observation.

The [replay](src/astichi_lean/evidence.py) checks whether the reported
selections obey the requests for this assembly. Astichi still decides
which occurrences belong to a request, which parent supplies them and
which lexical renames are legal. A consistent but wrong choice can
satisfy the equations. Independent behavioural expectations matter here.
Only the surviving statement layout has separate placement evidence.
Expressions, signatures and clauses arrive already composed. Missing
history, already lowered input, unrolling, explicit supplier wiring and
unsupported identifier changes stop observation. A source-only model
cannot establish which decisions Astichi made.

The native runs used a fresh Rust extension in an isolated checkout.
The fixture checks that native specialization ran. Overlapping requests
use the common plan. A native candidate with different syntax also uses
the common result. Both paths share materialization. These runs test
the public engines, including fallback. They leave correctness of the
Rust optimization on its own unproved.

The full Astichi suite passed 2,755 tests with 15 skips and one expected
failure on Python 3.14. The 102 focused observer, staging and cache tests passed on
each of Python 3.12 through 3.15. The cache control swaps which saved root
owns an input while keeping the same bound tree and merged name list.
Both engines formerly reused the other root's result on a cache hit.
The new key distinguishes the owners.

With Astichi and its native extension available, run from this repo.
The commands leave the Lean module and the two event summaries in a
temporary directory.

```sh
out=$(mktemp -d)
for engine in python native; do
  ASTICHI_LOWER_ENGINE="$engine" python examples/composition.py \
    > "$out/$engine.lean" 2> "$out/$engine.trace" || exit 1
done
cmp "$out/python.trace" "$out/native.trace" || exit 1
cmp "$out/python.lean" "$out/native.lean" || exit 1
cp "$out/python.lean" "$out/Observer.lean"
(cd "$out" && lean -DwarningAsError=true -o Observer.olean Observer.lean && \
  LEAN_PATH=. leanchecker -v Observer)
```

### Fallback selection and repeated insertions

Run the two-engine commands above with `examples/fallbacks.py` in place
of `examples/composition.py`. The [example](examples/fallbacks.py) compares
ordinary and observed trees and executes nine functions, including a default inside another default. With `cost=7`
and `price=41`, a reader returns 41 while its supplying default is live and
7 after replacement, even in a later build. A second live declaration
preserves 41. The tenth model reuses a saved assembly twice. One copy
keeps the default and the other replaces it. They share an origin but
have distinct owner paths. The observer also rejects an event stream
that claims a discarded supplier still applied.

Three further functions nest one bound layer inside itself and replace
only the inner default, with the assembly saved never, before or after
the reader is added. Each must return 41 and match the tree built from
two separately bound layers. The reader's route declines the inner use
and then applies the enclosing use of the same request. These cases
returned 7 on the [reviewed pair](dev-docs/FallbackIdentity-Decision.md).

Four more functions declare the import inside the default without making
it the default's direct statement. Under an ordinary conditional, an
inserted reader returns 41 while the default is selected and 7 after
replacement. With the import in a nested function or class and the
default replaced, the host's own `return cost` still returns 7. On the
reviewed pair the first case kept forwarding after replacement and the
other two renamed the host's read. The basic machine has no model of
function or class creation, so the selected nested cases have no value
check here.

Three placement cases complete the twenty programs. One edge fills the
same target in both arms of a conditional and yields two owners. A sole
root saved twice has its default replaced through both wrappers. An
assembly with a replaced default is emitted, recompiled and built again.
The reviewed pair gave the first one shared path and refused the other
two. The [consumer](src/astichi_lean/selection.py) now also refuses a
repeated forwarding step and a second answer from the same owner for
one use. Supply sites are declarations only, so the generated offer
tables are shorter than on the reviewed pair.

The source-only resolver now refuses a child's bound pass when a piece
around it redirects that name with a pass of its own. Astichi forwards
such a read, and source alone records no step for it. Both binding
orders used to publish a model that read the unforwarded name. The
[review test](tests/test_review.py) covers both orders and two controls.
The 121 resource definitions, 1,062 execution comparisons and 32 fault
rejections of the survey are unchanged.

Lean recomputes default eligibility and supplier availability from the
reported replacement sites, owner paths, requests and enclosing defaults.
The [negative tests](tests/test_observer.py) change the replacement set,
owner path or key in generated Lean and require checking to fail. This
checks individual assemblies. It assumes the event producer identifies
the actual sites and supplies the complete request inventory. It leaves
the correctness of extraction and the choice of intended user requests
outside the proof.

### Separate observations

- **Nested placement in a later build.** Both engines previously accepted
  a saved child's address inside an ordinary function and then missed
  the hole. The fixture now fills it with a constant return and, separately,
  a forwarded read. The expected results are 42 and 22, respectively,
  both before and after emission and recompilation. An additional case
  reloads the host *before* adding the constant return. The producer
  suite also varies the addressing API, provenance and cached branch.
- **Local build mismatch.** The pre-existing native extension produced 16
  failures even on the baseline, including native handoff and performance
  counter tests. Rebuilding in isolation and copying the changed sources
  there let the full dual-engine suite run. Refresh the local extension
  before relying on its results. No installed binary was changed.
- **Earlier capture of a bound pass.** Two private writers used to change
  a host's bound read from 22 to 5 on both engines. The current fixture
  requires 22 with one or two private writers and 5 for explicit sharing.
  See [the original P0-4 finding](dev-docs/CompositionObserver-ReviewCode.md).

### Reference evaluator

Astichi's `tests/reference` computes the expected result of a build
from the author's wiring, under the [reference rules](dev-docs/ReferenceRules.md).
The [reference fixture](examples/reference.py) observes 37 of its
recorded cases and has Lean check the model's value against the
evaluator's value. Both engines give byte-identical modules, and Lean
and Leanchecker accept them. Thirteen cases are outside the basic
machine or are open findings.

```sh
out=$(mktemp -d)
PYTHONPATH=src:../astichi/src:../astichi python examples/reference.py > "$out/Reference.lean"
(cd "$out" && lean -DwarningAsError=true -o Reference.olean Reference.lean && \
  LEAN_PATH=. leanchecker Reference)
```

The fixture also corrupts one link of a route at a time. This
package's consumer refuses four of six corruptions. It accepts a
deleted declined step, and a step that cites another owner holding a
live offer. See the [findings](dev-docs/ReferenceFindings.md).

## Binding snapshots

The [earlier review](dev-docs/BindingIdentityReviewFindings.md) compared
against the Python engine. On the class example that engine lost an explicit
alias. The wrapper declared `astichi_import(x)` and bound `x` to `renamed`.
An inserted reader requested `outer_bind=True`. Native read 22. Python
kept the old declaration and emitted a read of a private unbound name.
Using the resolved declaration directly gave 22 on both engines. The user
authorized a Python stitcher correction for this case in addition to the
snapshot interface and the Lean consumer. Native, YIDL and Lifecycle stayed
read-only.

The [live fixture](examples/binding_snapshot.py) now produces byte-identical
Lean files from both engines on Python 3.12, 3.13, 3.14 and 3.15. Lean
checked the module and Leanchecker replayed it. The 47 checks cover the
following cases.

| Input | Independent expectation |
|---|---|
| Inserted class with an imported read | The class sees 22. |
| Inserted class with a write | The class stores 5 and the enclosing function returns 22. |
| A class under `if False` | The host assignment remains visible and the function returns 5. |
| Two sibling insertions, one with multiple statements | The parameter survives both insertions. Grouping successive statements preserves early exits. |
| Function import with a competing private assignment | Both original and resolved reads see 22. The private local holds 5. |
| Function import read only by a forwarded pass | The inserted read still sees 22. |
| Explicitly shared write | Both forms of the return read 5. |
| A slice excluding a read that affects renaming | The slice and the complete function both return 22. |

To reproduce, install or expose both packages and build the native extension
for the selected interpreter. Use a fresh output directory.

```sh
out=$(mktemp -d)
for engine in python native; do
  ASTICHI_LOWER_ENGINE=$engine python examples/binding_snapshot.py > "$out/$engine.lean" || exit 1
  lean -DwarningAsError=true "$out/$engine.lean" || exit 1
done
cmp "$out/python.lean" "$out/native.lean"
```

Check that native loading is available before comparing engines. The
Astichi regression tests exercise both binding the wrapper and binding its
insertion edge. The earlier snapshot revision passed
2,699 tests, with 15 skips and one expected failure. The pre-existing local
extension gave 16 failures with identical test IDs on the unchanged revision.

The source-only tests refuse to guess a class binding and replay excluded
occurrences after a late substitution. The snapshot consumer replays
occurrence decisions into a copy of the template, checks the result against
the executable tree and reopens surviving block insertions. It rejects
missing, duplicate or stale name records and missing statement records.
Replacing an emitted name in the open application alone breaks Lean's
equality check. The combined Scope module has 610 examples. A separate
negative run rejected all 62 deliberately incorrect equations.
The full survey replayed six modules including Scope. The cycle module
was byte-identical to the prior result. All 1,062 execution comparisons
agreed and all 32 deliberate cycle faults still failed verification.

Both sides of the equality use the same translator and Lean semantics.
This tests assembly under the model. The small class machine discards the
class namespace on exit and lets the body read the outer environment.
It does not implement general Python class construction. The client still
owns provenance, the correctness of the binding choices and correspondence
to execution. Block ownership cannot be recovered after native assembler
lowering. Fresh snapshots are needed for different compositions.

## Astichi integration findings

The [function-local follow-up](dev-docs/AstichiLeanFunctionBindings.md)
resolves the earlier discrepancy. A private assignment before an imported
read could leave a native return with no bound name. Both engines now
preserve the imported name on use. Source-only Lean also resolves ordinary
function imports, including matching comprehension targets. The scope
fixtures cover the consequences for local and projected rows and shared
writes. Each of the four offline wheel installations passed all 50 tests.

- **Documentation discrepancy.** The marker reference describes `_=`
  as a payload declaration carrier. The tested compiler rejects both
  `astichi_funcargs(_=3)` and `astichi_funcargs(_=astichi_import(src))`.
  Use `__astichi_ph_0__=astichi_import(src)` instead. The reference examples
  should be aligned with the supported spelling.
- **Nested name collision.** With `astichi_import(x)`, a nested
  `def fn(x): return x`, and a following outer `return x`, binding
  `x="other"` produced a parameter named `other` and a nested read of
  `other__astichi_scoped_1` on the tested Python engine. This can leave
  the read unbound. Investigate hygiene for this combination in Astichi.
  The adapter rejects ambiguous source shadowing. This does not block
  the checked corpus or authorize changes in Astichi.
- **Tree visibility limit.** After `bind_identifier(src="other")` on
  `astichi_funcargs(v=src, __astichi_ph_0__=astichi_import(src))`, the public
  tree still mentions `src` while the assembled call emits `v=other`.
  A consumer of that tree alone cannot infer the resolved name. Pass the
  same binding to the model or inspect the materialized tree. A documented
  way to retrieve pending identifier bindings alongside the tree would help.

## PastaLean comparison

Examined the [PastaLean source at the tested revision](https://github.com/siddhartha-gadgil/PastaLean/tree/cb7bae468344cf75178723e8fdf02c96ab4e3218).
Its [package metadata](https://github.com/siddhartha-gadgil/PastaLean/blob/cb7bae468344cf75178723e8fdf02c96ab4e3218/pyproject.toml)
requires Python 3.13 or later and declares two Python runtime dependencies.
Neither its source nor its runtime was imported into this package.

I compared PastaLean's Python front end with explicit function body
projections in this package. Both produced representations of integer
addition, a loop summing positive numbers, a countdown, a filtered list
comprehension and a guard with an Astichi hole. PastaLean represented
the last hole as a call with an argument. Here it is a parameter accepting
an arbitrary block. Lean and Leanchecker accepted the five new definitions.
This comparison did not run PastaLean's full Lean backend or establish
equivalent behaviour. The samples do not demonstrate feature parity.

## Further work

A useful next benchmark is to change one implementation in several
semantically equivalent ways while keeping its contract fixed. The guard
refactoring test covers the first case. More demanding targets include
the graph resolver, object and container aliasing, precise exception
behaviour and the connection from generated declarations to live Python
objects. Keep syntax coverage, executable interpretations, discharged
obligations and correspondence to emitted Python as separate measures.
