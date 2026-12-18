# Insertion identity and fallback selection

**DRAFT for a dual implementation review.** The two verdicts cover Code
including Surface and State. The decision records the exact pair of commits.

## Authority and boundary

The operator asked to “extend the observer with persistent insertion
identities and explicit fallback selection events, fix the discarded fallback
defect and verify parity across Python, native and Lean.” The follow-up asks
for commits in both repositories and a new review loop to determine whether
the underlying architectural problem is solved. Changes cover Astichi's
composition, binding, native operation plan, observation and cache, plus
the Astichi Lean consumer, tests, examples and documentation. YIDL, Lifecycle
and workspace configuration are reference inputs. The current review
does not authorize further runtime changes under Astichi's review rule.

Use the [observer brief](CompositionObserver.md), the Astichi
observer requirements, the [composition laws](CompositionLaws.md) and
[probes](CompositionLawsProbes.md). The latter are a reference for the
broader architectural question. The prior design approval authorized
no runtime changes. The subsequent operator request above sets the
implementation boundary. Separate any pre-existing limitations from
regressions and from failures of the specific requested change.

## Questions to decide

1. Does each physical use keep its identity when assemblies are saved,
   copied, nested and completed later in one observation? Check both ends
   of forwarding. Recompiling emitted source starts a new observation.
2. Can a discarded default still supply an outer reader? For the
   [worked example](../examples/fallbacks.py), cost is 7 and price is 41.
   A live cost-to-price source forwards 41. Removing its last declaration
   restores 7 unless a different legitimate owner supplies the read.
   A surviving declaration on the same owner keeps the binding.
3. Do both modes select the same branches and deliver equivalent traces
   and programs? Identify any shared code and distinguish the native plan
   from common execution. Do the [Lean checks](../src/astichi_lean/selection.py)
   establish the claimed facts? Identify trusted inputs and the effect of
   losing or misattributing evidence.
4. Which previously reported failures in the [last implementation decision](CompositionObserver-Decision-2.md)
   survive? Can equivalent staging or reuse change a binding while all
   consumers agree? Give separate conclusions on the specific change
   and the general architecture. A passing example cannot establish
   universal correctness.

The implementation under review starts after Astichi `4015098`, including
the early partial commit `2065d33`, and Astichi Lean `535e57d`.
