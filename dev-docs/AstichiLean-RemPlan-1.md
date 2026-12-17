# Astichi Lean remediation 1

The initial review of `4eda8b5d00ff8a3f27d643384da1a453c0ab07d5` returned NO-GO on both axes. The user requires open composition, all 121 translations and a meaningful graph proof through the generic generator. All fixes and review evidence stay in this repository. Astichi, YIDL, Lifecycle and workspace infrastructure are read-only. No new dependency or general Python verification requirement follows from the findings.

| Reviews and IDs | Disposition | Closure evidence required |
|---|---|---|
| Code P0-1, State P0-2 | Pass the current comprehension machine to contributions under a row binding. | Lean equality of open application, filled and materialized terms for the reviewers' distinct outer values and offsets. |
| Code P0-2 | Link insertions in their containing declaration scope. | Bind before and after insertion, compare with Astichi's nested return. |
| Code P0-3, State P0-1 | Carry free imported names into nested scopes and respect local shadowing or refuse ambiguity. | Compare nested and outer reads with materialization and distinct Lean values. |
| Code P2-1, State P3-1 | Distinguish root records and child IDs in the proof. | The root-as-child mutation must fail proof. Python comparison 10 gives a false cycle. |
| Code P2-2 | Separate internal graph symbols from Python strings. | Literal `'here'` in place of the current ID must fail. |
| Code P2-3, State P2-2 | Preserve singleton destructuring or fail closed. | Contrast scalar and singleton tuple targets including wrong arity. |
| Code P2-4, State P2-3 | Use the final value for repeated targets or fail closed. | Repeat the two-value dictionary counterexample. |
| Code P2-5 | Keep scalar insertion paths. | Unsupported division must name the inserted origin and the hole. |
| Code P2-6 | Save only to a new output after all requested checks succeed. | Attempt to overwrite the input, aliases and prior output. Verify unchanged bytes. |
| State P2-1 | Compile Boolean conditions as branches with one truth test per reached operand. | Count observable truth calls on both paths. |
| Code P3-1 | Document defaults and temporary use. | Check help against the README walkthrough. |

Both reviewers independently observed the same two false compositions, tuple unpacking and precedence errors and graph alias. Owner probes additionally lost the path on a self-loop, confused a record with its key, bypassed the cycle flag and allowed a broken shared counter. Extend the proof controls for these cases. Keep first-report semantics and the limits of projection explicit. Check the standalone module, mutation outcomes, finite comparisons, replay and Python version matrix. The change to open terms under row binders calls for fresh reviewers inheriting the prior counterexamples.
