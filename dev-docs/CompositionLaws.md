# Laws for Astichi composition and its Lean observer

**DRAFT for initial design review · 18 December 2026**

A binding must survive an edit that preserves the author's wiring.
The decisive test is whether a later legal insertion can tell two
supposedly equivalent builds apart. For example, insert the same swap
twice, save the host, then attach a reader of `x`. It must still see
`x`. The [baseline probes](CompositionLawsProbes.md) show both engines
returning `y`. They also show two different pending owner maps emitting
identical source. These need different remedies.

## Brief and boundary

The operator requested a broader design and an initial independent
review after repeated binding failures. The question is how to justify
correctness across combinations of edits before attempting another fix.
Earlier directions require the actual Astichi operations to supply Lean,
Python and native parity, and explicit failure on unsupported evidence.

This review changes only design and review documents in Astichi Lean
`dev-docs`. All runtimes, tests, packaging, Astichi, YIDL and Lifecycle
are read-only. The workspace scope rule and Astichi's review rule reserve
implementation, including internal changes, for a later decision. No
new dependency, public format, API change, release or full proof of Python
is authorised here.

The [paired contract](CompositionObserver.md), [function contract](AstichiLeanFunctionBindings.md)
and Astichi `dev-docs/proposals/AstichiCompositionObserverRequirements.md`
requirements 1–7 govern the examples. See also Astichi
`dev-docs/AstichiSingleSourceSummary.md` and its `docs/reference` pages
cited below. This proposal supersedes no clause. It distinguishes the
existing interface from a proposed stronger check of individual builds.
The [placement decision](CompositionObserver-Decision-2.md) still holds.
All outstanding implementation defects remain open.

## 1. Specify the result before lowering

Start with a finite acyclic assembly, a selected root, immutable original
pieces, the ordered builder actions and the requested projection. Use a
small reference language in the test harness. Its author supplies named
ports, declarations, uses, Python scopes, marked sharing, ordered holes,
alternatives and distinct external values **before** generating any
Astichi syntax. The harness renders these facts into snippets and builder
calls. It computes the expected graph directly on the facts. It must
never read the observer's selected set, final paths, renamed identifiers,
cache keys or executable to choose the expected result.

For the first implementation target, require positive coverage of nested
block insertion into ordinary functions and branches, identifier maps
on imports, passes and supported name and parameter slots, retained shells,
private and explicitly shared writes, supported keep and name overlays,
and the positive controls in section 6. Preserve prior supported examples.
Distinguish a legal assembly with unavailable proof evidence from an
illegal assembly. The latter must fail even with observation off.

Use four kinds of identity. The labels below are mathematical handles,
not a proposed public API.

| Identity | Definition and lifetime |
|---|---|
| Template site | Original piece revision and a distinct syntax occurrence or hole within it. A copy keeps ancestry. Tree paths can locate sites only in that revision. |
| Insertion | Root occurrence, then parent insertion, target hole **occurrence**, selected edge occurrence and expansion ordinal. Expand every real use of a shared subtree recursively. An alias introduced only to address an existing occurrence carries its reference. |
| Binding | Owner insertion plus original declaration or exposed input port, with lexical scope. Two ports may ultimately denote one external input. Track the supplier route separately from the final Python storage cell. |
| Operation application | A successful request on its original piece has a batch and input-site selection. A realized application pairs that request with the owner occurrence, target occurrence and preceding derivation. A forwarded use additionally cites the supplying owner operation. |

Define a **physical use** by insertion and template site, with a replica
ordinal for a declared expansion. A prebound template may be selected once
and instantiated twice. Each copy needs its own physical uses. When a
saved assembly is reused, prefix the whole relative graph, including
internal references and still open sites. Preserve sharing inside each
copy. A synthetic wrapper cannot create or delete a map application.
An edge-local request is real even on a wrapper. Record its distinct
operation and the insertion boundary where it acts. Resolve addresses
before erasing shells. Stable identity cannot come from object equality,
a map's bytes, spelling, a list index after mutation or the number of
shells crossed.

### What counts as equal

Compare selected contributions in effective order, live ports and their
completion, sites, actual declaration and external links, ordered
supplier applications, captures, and resulting control, errors and
observable values. Compare open results under the same legal future
fills. Allow a consistent bijection on private identifiers, occurrence
numbers and template labels after expansion. Preserve sharing, public
names, pins, targets and distinct occurrences. Erase administrative
wrappers and unused requests only from this semantic comparison.
Retain their dispositions in a run's evidence. One eager bind reused
twice can have a different event count from two fresh binds.

Staging equivalence requires the same selected graph, still addressable
holes, projection and effective order. Move a cut only across actions
that keep those conditions. A stage is an open `build()`, with no
implicit fallback choice, publication or flattening of remaining
owner maps. Recompilation has a separate rule in section 4. Reordering equal
priority effects, supplying a different parent or deliberately sharing a
different slot changes the input. The laws must detect such changes.

## 2. Reference rules and falsification tests

**L1. Expand before counting.** Resolve builder targets in the
pre-insertion index for that build, including nested functions and
control-flow bodies. A selected edge contributes once per selected target
instance. Do not let inserted shells become new targets of the same
lookup. Registration paths that refer to one insertion are aliases.
A later build may target its descendants. For a variadic target sort by
`(order, edge registration ordinal)`, ascending, as in `builder-api.md`.
Changing registration order across unequal priorities cannot affect
execution. Equal priority statements appending 1 and 2 must reverse
their trace when their registration order reverses.

**L2. Account for all alternatives.** Compute reachability from the
root. Retain the distinct states of an open site, a selected empty
contribution, a selected nonempty contribution and a selected default.
At materialization, no targeting insert selects the default of a
defaulted block. A targeting insert replaces that default even if its
legal contribution is empty. An inactive fallback creates no demand.
A selected fallback with a missing input fails. A discarded branch
cannot donate a supplier. A Python `if False` still contributes lexical
bindings. Apply each site's cardinality rules, including required scalar
sites and parameter lists, before treating anything as an empty sequence.
See `marker-holes.md`. Test a dormant missing demand against the same
fallback when selected. Compare explicit zero parameters with an
unfilled required parameter hole.

**L3. Substitute simultaneously.** For each owner take a snapshot of the
eligible boundary sites. An import selects the declaration and its
resolved references in that Astichi scope. A pass or suffix selects
the actual marker site. A plain same-spelled use alone never makes it a
request participant. For each selected site look up its original key
once in the batch and record completion even for an identity mapping.
A second identical request on the same known inputs is idempotent.
Conflicting or ambiguous same-piece rebinding fails atomically, including
after an empty external bind. Preserve a distinct unfilled input.
`x → y, y → x` exchanges two operands. Sequentially redirecting the
ambiguous `y` on that same piece raises `ValueError`.

**L4. Forward through owners.** At the child boundary start with its
explicit target or the requested immediate outer key. Walk the enclosing
Astichi owners from inner to outer. At each boundary consult the
declared supplier for that key in the pre-rewrite interface. Apply the
owner's simultaneous map once. Follow the resulting exposed port to
the next owner. An explicit local declaration terminates lookup.
A transparent wrapper introduces no supplier. Never search sideways,
skip a missing required immediate supplier, or consume an unrelated
same-spelled declaration. Finish at a declared local or an external input.
An unresolved mandatory demand cannot be executed. Keep a child's prior
derivation when its exposed port is redirected at a parent edge.
Import and pass with `outer_bind=True` use the same rule even inside a
Python function. A parent's explicit pass input can supply a redirect.
See `marker-overview.md` and `scoping-hygiene.md`.

For a chain of total maps `M₁ … Mₙ` listed outside in, a read of `k`
must have the route `[n, …, 1]` and final key `M₁(… Mₙ(k))`.
Recording only the key loses evidence. Three equal swaps look like one.
One retained owner plus wrappers gives one step. Two real uses of that
owner give two steps, even across an in-memory cut.

**L5. Preserve lexical resolution.** Resolve intended links first.
In the small reference language a private writer belongs to its
insertion and its own Python declaration domain. An explicitly shared
writer points to the imported declaration. A private identifier slot
mapped to the external spelling still owns a private write. Reserve
the actual external and shared uses across all contributing siblings
before allocating private names, including ordinary reads resolved to
a piece-wide import. Avoid capturing a free variable anywhere along its
Python lookup path, including enclosing functions. Keep unrelated
functions and unused imports independent. Honor pins or fail on an
irreconcilable conflict. Check that resolving the emitted occurrences
under Python's lexical rules gives the intended storage links, even
for delayed reads and writes after a return. A shared writer before the
read may change its value. A private writer in either order may not.
For intricate Python scopes retain existing regression controls and
withhold stronger claims where the reference language lacks rules.

**L6. Transport origins through every edit.** Before copying, replacing,
wrapping or splicing, map each incoming site to its surviving destination,
selected replicas or documented removal. Give each new node its own
source. Relocate paths in the result before the next overlay. Keep,
external, and name overlays retain the unaffected links. A redirect
retains both its predecessor, if any, and its supplier. A hygienic rename
changes spelling while preserving the link. Check coverage in both
directions. A lost, duplicated, moved-to-the-wrong-site or fabricated
link fails even when both operands print the same text.

## 3. Where the evidence comes from

Keep Astichi responsible for resolving an assembly once, upstream of
both backends. Give the observer a language-neutral account of the
inputs and decisions. Keep Lean optional. These are proposed data
requirements, independent of callback names or storage layout.

| Phase | Independent input to preserve | Decision to validate |
|---|---|---|
| Definition and bind | Original syntax, site and port inventories, scope boundaries, open holes, requests in order | Selected original sites, simultaneous outputs, completed and still open ports, explicit no-change operations |
| Select and place | Root, target index, requested edges, orders, alternatives and insertion context | Expanded owner tree, actual target instances, order, selections, unresolved sites and reasons for exclusions |
| Forward and transform | Pre-edit sites, enclosing interfaces and request associations | Per-use chain with original key, boundary, before and after key, predecessor, supplier, and correspondence to surviving sites |
| Rename and finish | Live lexical uses, intended targets, pins, projection and supported semantic vocabulary | Lexical choices, emitted occurrence map and separately lowered final executable |

Capture before information disappears. Ordinary builds need the same
semantic decisions without retaining a session log. Observing a run must
leave the executable and binding choices unchanged. The optional consumer
uses detached inputs and updates its open model as operations arrive.
A later phase may resolve a pending link. It must never invent a missing
earlier event from the finished tree.

**Proposed check for one assembly.** Define a finite relation between
the recorded original facts, proposed derivation and emitted occurrences.
From the independent inventory enumerate the expected active targets and
uses. Require a bijection to realized ones after authorized removals and
replications. For each use require a unique, acyclic sequence of eligible
owner steps in the expected order, correct lookup at every step,
well-founded predecessor and supplier references in this run, and a
terminal declaration or input matching the final lexical link. Validate
omissions as well as additions. Distinguish a batch selecting a template
once from replay of the same event. Evidence for discarded inputs
cannot discharge a live use. Validate the full dependency context before
projecting a function, including imports declared outside that function.

Have Astichi Lean check these finite relations for the supported facts
and compare the composed term to a fresh lowering of the executable.
For each positive fixture also check the independently predicted route,
observable result or error in Lean and in actual Python execution.
Lean need not implement a second allocator. For example, check that
no private binder intercepts a protected read in its reported lexical
chain. The harness separately compares generated inputs to inventories,
and checks actual executed values. Mutate the selection and output
together so they still agree with each other while contradicting the
original request. The relation must reject that pair. Mutate the input
inventory too and the independent harness must catch the change.

The existing [consumer](../src/astichi_lean/observer.py) and
[equations](../src/astichi_lean/evidence.py) check reported decisions.
Their checks cannot recover an omitted site. The proposed relation
would still trust extraction from real syntax, Python scope facts,
the executable translator and the model of runtime primitives.
A Lean theorem about a supplied inventory applies to that inventory.
A parity run can refute an implementation claim. Neither proves the
extractor correct for arbitrary Python.

### Interface and failure rules

- Start a fresh `astichi.observe` before the first binding, including
  compile-time mappings. An unbound shared template can be enrolled from
  its pristine definition. Require the original facts before selection.
  Missing prebound history, partial inputs, unsupported versions, stale
  or malformed links cannot earn the stronger result. No automatic
  downgrade to a weaker proof.
- Keep the existing projection default. For example, `with astichi.observe(CompositionObserver()) as run:`
  followed by `plan = run.finish(astichi.compile("v = 1"))` in the block
  selects the whole module. `CompositionObserver(function="fn")` selects
  that function with its enclosing binding context. A missing or ambiguous
  projection fails. Plan construction only produces a candidate.
- Permit one transition from collecting to finishing, then either a
  single published candidate or terminal failure. Reject recursive and
  repeated completion before callbacks can publish again. On cancellation,
  missing evidence, rejected callback or error, discard the unfinished
  result. Reject foreign and duplicate events, including cached events.
  A fresh run after failure starts clean. Do not execute arbitrary
  user code in the verifier to discover missing facts.
- Diagnose the first failed stage, run-local site or hole, owner chain
  and expected versus observed decision where available. Distinguish
  unsupported evidence, invalid composition, failed proof attempt,
  checked counterexample and checked theorem. Only a checked theorem
  discharges the named obligation. Missing evidence must prevent a
  success report even if the emitted Python happens to work.
- Source-only `compile_fragment` can model closed local operations. For
  cross-piece forwarding, collisions or catch selection whose meaning
  depends on unavailable ownership, require explicit refusal before
  publishing an unsupported closed model. Never turn a symbolic result
  into evidence for an actual observed build.

## 4. Preservation across boundaries

| Boundary | Contract |
|---|---|
| Open in-memory build | Preserve relative identities, remaining holes and owner interfaces. Rebase once per reuse. Within a single observation preserve full history. A fresh observation of already bound work without that evidence must refuse. |
| Materialization | Preserve completed behaviour. Where history is erased, reject subsequent attempts to certify the original assembly. |
| Emit and recompile | New observation of the parsed input. Retain all expressible completion and open-demand distinctions. Respect `bound=True` even without a session. No claim of recovering the prior event log. |
| Cache | Key all semantic inputs including actual deferred syntax, effective edge order, ownership, bindings and projection where relevant. Reuse evidence only from a validated current run. An executable alone cannot satisfy an observation. Recompute from original inputs or refuse. |

**A decision required before extending resumable source.**
[Probe B](CompositionLawsProbes.md) gives an information loss argument.
On current text, a completed swap and identity can be indistinguishable.
Repeating a known identical request in memory is safe. Guessing the
original request from `bound=True` is unsafe. Reject a same-piece
redirect of a name shared by a completed and an unresolved marker.
An independent still-open demand must remain fillable.

For an edit requiring a lost historical domain or map, the conservative
policy proposed here is to refuse continuation of that old mapping,
with a diagnostic at the affected owner. A new compilation can still
use explicit, unambiguous ports in its own source. Preserve behavior
for finalizing closed code, unrelated inserts such as `return 42` and
the existing completed and open round trips. Do not claim preservation
of an erased history. In particular, the two ambiguous reloads in
probe B must either be distinguished from sufficient retained semantics
or both refuse the dependent fill. Returning `x` from both cannot pass
a preservation test.

If the requirement is to resume **every** such edit after emission,
one candidate is to preserve original input keys, simultaneous
correspondence, owner boundaries and completion on the relevant ports
in the reparsed body. No session IDs or reliance on the optional
provenance tail. An older reader must reject an unsupported representation
before interpreting it, and a newer reader must detect missing information
in legacy inputs. Exercise provenance on and off, edited source, old and
new readers, and malformed or stripped data. A versioned representation
and migration would need their own compatibility decision. This draft
neither changes `materialize-and-emit.md` nor makes a new format a
prerequisite for in-memory correctness.

## 5. Search for counterexamples

First extend the existing [parity fixture](../examples/composition.py)
with named witnesses. Then generate families from the reference facts.
These are proposed future gates. The [two baseline probes](CompositionLawsProbes.md)
are the only new experimental results in this draft.

1. Enumerate chains of one to four owners, all words over identity
   and exchange, then noncommuting pairs on three names. Cross fresh
   and shared owners, cloned saved subtrees, single versus redundant
   address wrappers, all legal prefix cuts and both addressing forms.
   Include the same reader under two independently bound parents.
2. Enumerate a second small family with a function, two insertion
   sites and a writer and reader. Vary sibling or nested placement,
   before or after, private or intentionally imported writer, shared
   versus independent scopes, pass or import reader, and direct or
   overlaid wiring. Include a false runtime branch, an unselected
   fallback, equal and unequal priorities, and an identity bind.
   Pair each legal assembly with one changed assumption and a
   separately predicted outcome. For example, use a continued
   trace instead of an early return to observe both write orders.
3. For each applicable case compare fresh and warm builds, ordinary
   and observed execution, Python and native modes, open staging,
   and permitted source round trips with both provenance settings.
   For a deliberately unsupported shape expect the specific refusal.
   Record which native work occurred, including fallback to the common
   result. A fallback gives public parity evidence only.
4. Corrupt one link at a time, then coordinated groups as in section 3.
   Include deletion, duplication, reorder, equal-spelling exchange,
   stale paths after splice, forged empty or fallback selections,
   wrong owner, silent catch-all, cross-session reuse, callback failure,
   recursive completion and cache reuse after changing just one branch.
   Require rejection at the layer owning each check.
5. Keep a manifest of input choices, expected category and reason,
   actual route, normalized comparison, observed value or exception,
   engine path, version and Lean disposition. Report generated, legal,
   checked, refused by reason, skipped and failing counts separately.
   Count an unexpected refusal of a positive control as a failure.
   Reduce failures by deleting branches, owners, cuts and mappings
   while preserving the failing relation and legality. Save the
   smallest input and expected graph as a replayable fixture.

A future implementation gate requires zero unexplained differences,
all positive controls executed, all negative controls detected and no
silent loss of supported coverage. Start with small exhaustive families,
then seeded larger graphs with repeats, mixed operations and invalid
inputs. Publish bounds, seeds and skips. Retain the previous parity
matrix and Lean replay as regression evidence. Passing finite samples
does not establish an unbounded law. A later proof could use induction
on owner paths and expansion, with explicit assumptions about extraction
and the Python model.

## 6. Required witnesses and review decision

IDs below refer to the prior [Code](CompositionObserver-ReviewCode-1.md)
and [State](CompositionObserver-ReviewState-1.md) reviews. These rows
specify future implementation acceptance, with no claim of closure.
Use distinct globals `x = 11`, `y = renamed = 22` and `z = 33`.

| Prior finding | Decisive check |
|---|---|
| Both P0-1 | Two swaps give 11 and two ordered supplier applications. A single retained swap gives 22 and one, including when addressed through multiple wrappers. Compare fresh, reused and staged owners. Apply section 4 on reload. |
| Both P0-2 | Insert a private `renamed = 5` and a bound read in either sibling order. Pass and import see 22 without unbound errors. An explicitly shared writer before the read gives 5. Preserve supported reloads. |
| Code P0-3 | A function in a child with an outer import of `x` must read the host's supplied `y` just like an outer pass. Both give 22. |
| State P0-3 | Bind `x → y` on the pair of passes of `x, y`. Redirecting ambiguous `y → z` on the same piece must raise `ValueError` directly and after reload. Never return `(33, 33)`. |
| State P0-4 | Host `v = astichi_pass(x)` bound to `renamed`, child pass of `slot` bound to `x`. Observed result 22. Source-only composition must withhold unsupported verification in both orders. |
| Code P2-1 | Insert `z = 4` before an unrelated outer read of `y` and a return mapped from `x` to `y`. Keep overlay or none, only the return carries that origin. |
| State P2-1 | For the independently bound child and an importing parent redirected at an edge, preserve the predecessor and supplier in direct, staged and overlay forms. Reject missing links. |
| Code P2-2, previously closed | Reload and fill a saved descendant exactly once. Distinguish cached 42 and 17 across addresses and provenance. |
| Code P3-1 | Exercise default whole module and named projection from section 3. Future public instructions should show both. |

Retain the [earlier controls](CompositionObserver-RemPlan-1.md),
including an unrelated sibling, empty bind, identity on a suffix beside
a parameter, `(5, 22)`, a real catch-all versus a redirected exception,
materialization and recursive finish. A new unsupported feature cannot
excuse losing an already supported witness.

**Decision sought.** Can two reviewers independently derive the required
outcomes, distinguish proposed policies from established obligations
and produce a legal counterexample that still passes the proposed checks?
A design GO would allow planning within those limits. It would grant
neither implementation authority nor a runtime GO. The smallest next
experiment would compare the ordered maps and live use inventory in
probe A before touching serialization. Probe B is a separate decision
about preserving additional semantics on disk.
