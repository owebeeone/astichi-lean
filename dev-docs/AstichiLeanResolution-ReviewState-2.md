# Astichi Lean name resolution — STATE-AXIS REVIEW

**Review object:** `astichi-lean` at `1dcb9d62d8bb5e778506dcb2f47f9432f02b7819`, DRAFT `dev-docs/AstichiLeanResolution.md`.
**Baseline:** `2be969e2f9b673e70fa7a507c5ae9ea3f2068ab2`. Read checkout and Git diffs. Verified HEAD and clean status twice.
**Date:** 2026-12-18
**Axis:** Composition and failure direction. Independent, adversarial, read-only replacement reviewer. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — two P0 findings block.

---

## 0. Evidence base

Read checkpoint, DRAFT, README, VALIDATION, historical findings, prior State reports, remediation plan, `examples/{scope.py:1–200,300–491,resolution.py:1–477}` and implementation below. Survey help passed. Adapted the historical script in memory. Lean accepted Scope’s 342 examples and both counterexamples via stdin with warnings fatal.

## Problem, requirement provenance, and scope

The user requires independent representations to compose through filling. Both failures violate the DRAFT’s agreement with executable trees. Local lowering and emission corrections suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-18] Carrier-authored rows still share the explicit read’s port

`lower.py:331–335` converts the target to a port. `fragment.py:162–174` maps only strings. In `resolution.py:393–419`, move the comprehension into each carrier as `[astichi_hole(b) for y in [9]]`. Insert `astichi_pass(y,outer_bind=True)+1`. Astichi still emits `[renamed+1 for x in [9]]`. Lean proved `[23]` there and `[10]` using README’s exact `stage.inScope` arguments. Preserve authored carrier names separately through lowering. Regress both prefilled applications.

### [P0-19] Keyed calls renamed to sorted bypass specialization

`lower.py:459–489` recognizes only the original spelling. Reverse `resolution.py:433–468` to import `ordering` as `sorted` and insert `ordering([],key=lambda v:v.rank)`. Astichi emits `sorted`. Lean proved `[]` there versus `unbound sorted` independently and across five orders. With `trackingSort.invokeNamed` returning `[]`, only composition records `seen="sorted"`. Select specialization by resolved callee and regress both states.

## 2. Invariant analysis

Lean rejected the historical marker/simple equality. Parameter and expression defaults remained distinct.

## 3. Risks and next action

Keep acceptance blocked pending both corrections.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-12 | Separate rows | Five orders `[10]` versus `[23]` | Closed |
| P2-7 | Class suppliers | Both headers closed across five orders | Closed |
| P0-13 | Scoped wrappers | Both stages and five groupings `[10]` | Closed |
| P0-14 | Direct carriers | Both carriers, six orders `[10]` | Closed |
| P0-15 | Reject replaceable filters | Both aliases rejected before and after binding | Closed |
| P0-16 | Split spellings | Both `[23]`, 24 ambiguous assemblies rejected | Closed witness |
| P0-17 | Preserve callee | Lookup failure and recorded success matched | Closed witness |

## Changed-range analysis

Since `54be5371f2d2c792af979f49b5851f8ffa6b2bad`, carrier provenance, delayed substitution, overlap rejection, sort emission, fixtures and documentation changed within scope. Both findings recur within established causes. No new architectural cause identified.
