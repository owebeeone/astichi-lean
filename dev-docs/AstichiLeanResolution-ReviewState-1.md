# Astichi Lean name resolution — STATE-AXIS REVIEW

**Review object:** `astichi-lean` at `54be5371f2d2c792af979f49b5851f8ffa6b2bad`, DRAFT `dev-docs/AstichiLeanResolution.md`.
**Baseline:** `2be969e2f9b673e70fa7a507c5ae9ea3f2068ab2`. Read checkout and Git diffs. Verified HEAD and clean status twice.
**Date:** 2026-12-18
**Axis:** Composition and failure direction. Independent, adversarial, read-only replacement reviewer. Nothing relies on the parallel review. Filed verbatim by the lane owner.

**Verdict: NO-GO** — two P0 findings block.

---

## 0. Evidence base

Read checkpoint, DRAFT, README, VALIDATION, historical findings, prior State reports, remediation plan, `examples/{resolution.py:1–354,scope.py:1–491}` and implementation below. Survey help passed. Replayed historical witnesses in memory. Lean accepted Scope’s 320 examples and both counterexamples via stdin with warnings fatal.

## Problem, requirement provenance, and scope

The user requires independently generated terms to compose through filling. Both failures violate the DRAFT’s agreement with executable trees. Local resolver and lowering changes suffice. Astichi, YIDL and Lifecycle remain reference-only. No infrastructure prerequisite emerged.

## 1. Findings

### [P0-16] Carrier substitution merges row and read spellings

`fragment.py:129–153,315–316` substitutes one port for both. In `resolution.py:301–354`, prepend `astichi_import(x)` to each host, bind `x="renamed"` and change carrier and leaf `x` to `y`. Bind Astichi’s carrier `y="x"`. Both executable trees contain `[renamed+1 for x in [9]]`. Lean proved `[23]` there and `[10]` across six orders with either `y="x"` or effective `y="renamed"`. Independent leaf application succeeds with read `renamed` and map `y→x`. Prefilled `inScope` ignores that map. Preserve both spellings through filling or reject ambiguous chains. Regress both carriers.

### [P0-17] Sort specialization erases a replaceable callee

`lower.py:453–473` bypasses late resolution. Use ordinary importing root and middle with `sorted` replacing `x`, supplied as `renamed`. Insert `sorted([],key=lambda v:v.rank)`. Astichi calls `renamed`. Lean proved an unbound read on empty locals there, versus successful `[]` through independent and completed applications. Even with standard empty-sort behavior, only materialization recorded the machine’s read. Preserve the callee or reject changed specialization. Regress both states.

## 2. Invariant analysis

Lean rejected the historical marker/simple equality. Parameter and expression defaults remained distinct.

## 3. Risks and next action

No persistence changes. Remediate together before acceptance.

## Prior-finding closure table

| ID | Disposition claimed | Verified on corrected tree | Status |
|---|---|---|---|
| P0-12 | Separate rows | Five orders `[10]` versus `[23]` | Closed |
| P2-7 | Class suppliers | Both headers matched Astichi across five orders | Closed |
| P0-13 | Scoped wrappers | Both stages and five groupings `[10]` | Closed |
| P0-14 | Direct carriers | Both carriers, six orders `[10]` | Closed witness |
| P0-15 | Reject replaceable filters | Both aliases rejected before and after binding | Closed |

## Changed-range analysis

Since `ef1613a73f881a38a69a5ce3a2cba12e6df41c84`, scoped wrappers, carrier substitution, parameter boundaries, filter rejection, fixtures and documentation changed within scope. P0-16 recurs within row identity. P0-17 parallels premature filter specialization. No new architectural cause identified.
