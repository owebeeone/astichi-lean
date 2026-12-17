# What the dependency proof covers

Assessed at `804deb8e76e2f9f9186a695d108445329b83aaf9`.

The review question was whether the proof reaches the checker in the
generated Python. It reaches a model of the generated visitor and driver.
It assumes they receive the right resolved graph.

## Read the argument in four steps

1. [The client](../examples/graph/__init__.py) emits the complete operation
   and selects subtrees of the same lowered IR. A
   [binding map](../examples/graph-bindings.json) relates client names to
   abstract roles. The generator has no knowledge of factory semantics.
2. [The machine](../examples/graph/Proof.lean) supplies meanings for reads,
   calls, sets, the active stack and output. `runVisit` uses the generated
   `callback`, and `run` uses the generated `driver`. The theorem
   `refinement` equates the visitor with a separately written recursive
   search by induction on the recursion budget. `driverRefinement`
   establishes the corresponding equality for the root loop.
3. In [the graph specification](../examples/graph/Graph.lean),
   `Closed` requires every dependency of a listed node to occur in the
   input. `Path g u u` requires at least one edge. A previously finished
   provider shared by two consumers does not by itself form a cycle.
   `visitCorrect` maintains ancestor paths and distinct active nodes.
   These bounds make one more than the input length sufficient fuel.
4. `correct` transfers the verdict to the generated model. The verdict
   rules out exhaustion or unsupported outcomes. Rejection returns a
   vertex on a cycle. Success lists all and only the input vertices once
   each, with every provider before its consumer. `accepts` and `rejects`
   establish both directions. This holds for arbitrary finite closed
   inputs. It does not promise one unique ordering among independent nodes.

## What broke, and what still passes

All changes below were made to test copies in memory. No Lifecycle source
was changed. The examples use the Python lowering engine and the
[comparison fixture](../examples/lifecycle_checks.py).

* **Aliased variables in the original proof client.** In comparison 10
  node 0 requires node 1. The correct order is `[1, 0]`. Replacing the
  recursive argument `provider_id` with `field.field_id` visited the
  original root again. Python reported a false cycle at 0. The first
  machine treated both references as the same row. Both reviewers
  independently reproduced this. A distinct counterexample replaced
  `field_id in visited` with `'here' in visited`, causing Python to
  emit `[1, 0, 1]`. Both changes passed the original proof and fail
  the revised checks.
* **Dependency on generated code.** Starting with the regenerated
  standalone file, delete one Lean definition at a time and run
  `lean -DwarningAsError=true --stdin`. Removing either `callback` or
  `driver` fails elaboration. Removing the complete `operation`
  definition still passes. The graph theorems depend on the projections.
  The other controls mutate the bodies while retaining their signatures.
* **Input construction remains trusted.** Replace
  `graph[consumer.field_id].add(provider.field_id)` with `pass` before
  calling `proof_module`. Only the complete operation changes in the
  emitted Lean file. The proof passes. Comparing `python_results` before
  and after this change gives 1,038 differences out of 1,062. A single
  self-loop becomes an accepted singleton. Dropping edges can preserve
  closure while changing acyclicity.
* **Publication remains outside the comparison.** The comparison observes
  the sequence of evaluation step IDs or the first diagnostic ID. In
  separate probes, writing zero into every `eval_order` or every
  `consumer_eval_order` changed those attributes in 56 and 52 cases
  respectively. The proofs and the existing comparisons still passed.
  Counts came from capturing the corresponding attributes of all facts in
  the same fixture. This says nothing adverse about the unmodified code.

## Follow-up outside the traversal contract

The missing evidence for an end-to-end claim is that the edges equal
those required by the declared parameters and that the exported ranks
encode the computed order. An independent declaration-to-edge obligation
and checks on the published rank fields would address those limits.
Neither is required for the theorem about a given graph. Message formatting,
helper effects, later unwinding and Python resource limits remain subject
to the [documented assumptions](../VALIDATION.md#proof-boundary).
