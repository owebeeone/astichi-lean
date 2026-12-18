# CompositionObserver — CODE-AXIS RE-VERDICT 2

**Review object:** Astichi `eef76bd8e8633b330486623e7da2617a0a8acf66` and Astichi Lean `eeae6890c0c0e69889c63b6dc308fbb5b3de81e6`. `dev-docs/CompositionObserver.md` DRAFT, 18 December 2026.
**Baseline:** `5ad4927` / `af818c2`. Read committed diffs and matching source.
**Date:** 18 December 2026
**Axis:** Code and Surface. Independent, adversarial, read-only and peer-blind. Filed verbatim by the lane owner.

**Placement verdict: GO. Overall verdict: NO-GO.** Three P0 and one P2 remain open on this axis.

## Prior-finding closure table

| ID | Disposition | Verified on corrected tree | Status |
|---|---|---|---|
| P0-1 | Reused swaps deferred | Unchanged, outside correction | Open |
| P0-2 | Private capture deferred | Unchanged, outside correction | Open |
| P0-3 | Function import forwarding deferred | Unchanged, outside correction | Open |
| P2-1 | Stale edge origins deferred | Unchanged, outside correction | Open |
| P2-2 | Resolve deferred syntax and cache identity | Original and branch probes below | Closed |
| P3-1 | Projection documentation deferred | Unchanged | Open |

## Changed-range analysis

Astichi `builder/handles.py:501–557` resolves concrete syntax for descendant validation. `cache.py:200–231` uses that syntax throughout the manifest. Regression coverage, the Lean fixture and documentation changed accordingly. No new architectural cause identified.

## 0. Evidence base

Verified both HEADs before and after and compared changed producer sources with the isolated copy. On Python and native Rust, recompiled the original saved host with both provenance settings and used fluent and explicit addresses. Ordinary and observed trees agreed, with exactly one return of 42. Lean accepted all eight corresponding assembly and value checks with warnings fatal.

Alternating two reloaded branches yielded 42, 17, 42, 17 in every combination, with two keys and two hits. Used production key generation and payload decoding with in-memory storage to avoid writes.

## Problem, requirement provenance, and scope

The user authorized staged placement and review. The native placeholder hid descendants and conflated cached hosts. Astichi’s existing resolver suffices. Lean coverage stays within scope. YIDL and Lifecycle remain reference-only.

## Surface and invariant analysis

The updated addressing reference matches both public forms. Repeated sibling builds returned 42/17 with two returns. Unknown descendants rejected.

## Risks and next action

No new placement findings. Retain the broader NO-GO pending separate direction on binding corrections.
