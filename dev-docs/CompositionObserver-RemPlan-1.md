# Composition observer remediation plan 1

**Proposed, unapplied.** The [decision](CompositionObserver-Decision.md)
records the reviewed pair, authority and scope. This plan records the
disposition of each finding from [Code](CompositionObserver-ReviewCode.md)
and [State](CompositionObserver-ReviewState.md). An ID belongs to its
own report. Every blocking row remains open. The plan grants no permission
to edit production code.

## Architecture and scope

The two highest leverage changes are to retain the immediate supplier of
each selected insertion and to obtain the affected occurrences from the
binding operation itself. Before a transformation obscures an input, the
producer must be able to explain where the input went. The final tree
checks the consumer's reconstruction. It cannot supply missing intent.

These are proposed implementation choices. A localized equivalent is
acceptable if it satisfies the same cases. No full Python semantics, proof
of the entire allocator, new library dependency or YIDL integration is
required. A scoped fallback to the common resolver may be preferable to
extending the native overlay. Disclose which paths exercise native work.

## Blocking dispositions

| Findings | Owner and disposition | Closure test |
|---|---|---|
| Code P0-2, State P0-1 | Astichi must resolve pending imports against the actual enclosing insertion before flattening. Keep the selected supplier through emission. | Use the nested wrapper and the two independent parent examples from both reports. Reverse target spelling order and parent order. Require the immediate supplier for pass and import, including after serialization. |
| Code P2-1, State P2-1 | Astichi must identify actual participating occurrences even when spelling does not change. Stop observation if participation is ambiguous. | Bind x to itself with an unrelated parameter, a suffix and a plain read. Repeat the insert. Only the participating inputs receive origins. Compare with a nonidentity rename. |
| Code P2-2, State P2-2 | Astichi must preserve evidence across ordinary materialization or identify that history has been erased and refuse observation. | Compare direct observation with same-session and subsequent-session materialization. Require equivalent links and children or an explicit refusal. Explicit source recompilation remains a new input. |
| Code P0-3, State P0-3 | Astichi must keep binding metadata and origins through empty external binding. | Insert both empty forms between the two sequential swap steps and on the bound host. Require the same ambiguity error and unchanged 22 respectively. Keep the simultaneous swap and replay rejection controls. |
| Code P0-1 | Astichi must preserve the completed status of suffixed boundary operands independently of the keys in another piece. | Bind the unreachable sibling from y to z and the reader from x to y. Both suffix import and pass must return 22 before and after recompilation on both engines and in the observed model. |
| State P0-2 | Astichi must restrict native value-form rewrites to the selected operands. | Run reproduction A from the decision with and without observation. Require the same single substitution and (5, 22) on both engines, in Lean and after recompilation. |
| Code P0-4 | Astichi must protect explicitly bound pass reads from private writers. The pass-only expectation in the requirements at line 107 settles the question previously left open in VALIDATION.md. | One and two private writers leave the read at 22. Explicit sharing still produces 5. |
| Code P2-3 | Astichi must reserve each used piece-wide import in the consuming lexical domain. | Add the private writer to the sibling and module import variants. Require execution and observed evaluation to yield 22 without generating an unbound name. |
| State P2-3 | Astichi must exclude nested completion before dispatching callbacks. | Attempt recursive finish from compose. Require rejection, at most one published result and successful recovery in a fresh session. |
| Code P0-5 | Astichi Lean must check sibling imports before treating an exception handler as a catch-all. | Try a BaseException to KeyError substitution in selection, projection and whole-source lowering. Require a safe refusal or correct propagation of ValueError. Retain the real catch-all case. |
| State P0-4 | Astichi Lean must account for a pass supplied by a function import when detecting a private collision, or refuse the source-only model. | Both pass spellings and both binding orders must agree with the observed private result 22 and shared result 5, or explicitly refuse missing evidence. |
| State P0-5 | Astichi Lean must honor an explicitly forwarded child or refuse the unsupported source-only derivation. | In both binding orders the independently bound child in the forward example must yield 22 or be refused. A closed model returning 11 fails. |

The deliberately replaced nodes in reproduction B are a sensitivity
control for evidence loss. The test must distinguish selected input
loss from a legitimate cancellation or an unselected fallback. It adds
no separate obligation for Lean to prove the internals of Python.

## Nonblocking observation

Code P3-1 concerns diagnostics after keep-name and external transformations.
The consumer can refuse unsupported inputs. A message that says to start
earlier is misleading when observation was already active. Explain the
unsupported transformation and the supported order, or retain the links.
This is independent of the blocking verdict.

## Next gate

If authorized, submit the corrections as one paired revision with
regression tests. Re-run the existing parity matrix, independent value
checks and fault controls. Preserve the distinction between observed and
source-only evidence. If resolution ownership or the shared interface
changes, use two fresh reviewers who inherit the open findings on their
respective axes. Only independent retracing can close a finding.
