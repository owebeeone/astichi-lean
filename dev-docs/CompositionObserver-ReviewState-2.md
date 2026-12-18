# CompositionObserver — STATE-AXIS REVIEW 2

**Review object:** Astichi `eef76bd8e8633b330486623e7da2617a0a8acf66` and Astichi Lean `eeae6890c0c0e69889c63b6dc308fbb5b3de81e6`.
**Baseline:** Astichi `5ad4927fc3508a4e0d5b8b3f3e893ee6ef7290d5` and Astichi Lean `af818c24fcdc7783606fddbdcb306f85b967c7a7`.
**Date:** 18 December 2026
**Axis:** Staged placement, reuse and cache identity. Independent, adversarial, read-only.

**Placement verdict: GO. Overall verdict: NO-GO.** Four prior State P0 findings and one P2 remain open.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| Code P2-2 | Resolve concrete host | Both engines, addressing APIs and provenance settings pass | Placement witness closed |
| State P0-1 | Deferred | Repeated supplier unchanged | Open |
| State P0-2 | Deferred | Sibling capture unchanged | Open |
| State P0-3 | Deferred | Serialized completion unchanged | Open |
| State P0-4 | Deferred | Source-only forwarding unchanged | Open |
| State P2-1 | Deferred | Overlay predecessor handling unchanged | Open |

Deferred witnesses retain their previous evidence. Code P0-3 and P3-1 also remain outside this correction.

## Changed-range analysis

Astichi `builder/handles.py:501–557` resolves deferred syntax for descendant placement. `cache.py:200–233` uses the same syntax for the manifest and ownership. The remaining changes cover tests, examples and documentation. No new architectural root identified.

## 0. Evidence base

Verified both HEADs before and after. Compared isolated producer sources with the checkout. Read committed diffs, checkpoint and `CompositionObserver-RemPlan-2.md`.

Python 3.14.3 selected `python` and `native-rust`. All native reloads demonstrably used placeholders. Independent observed branch probes passed Lean through `--stdin -DwarningAsError=true`.

## Problem, requirement provenance, and scope

The user authorized exactly-once placement below functions. Placeholder lookup rejected valid descendants and placeholder cache keys conflated distinct branches. The existing concrete-tree resolver suffices. Astichi owns placement and caching. Astichi Lean supplies integration evidence. No dependency change needed. YIDL and Lifecycle remain reference-only.

## 2. Invariant analysis

Each addressing and provenance combination returned 42, 17, 42 with two distinct cache keys. In-memory cache hits survived caller mutation. Repeated uncached builds inserted one return of 42. Reloaded siblings remained independent across reuse. Unknown paths rejected. No new placement defects found.

## 3. Risks and next action

Accept the placement correction separately. Keep general composition unaccepted pending direction on the recorded binding failures.
