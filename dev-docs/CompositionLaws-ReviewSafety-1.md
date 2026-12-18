# CompositionLaws — SAFETY-AXIS REVIEW

**Review object:** Astichi Lean `c909bea1baf0c9e3cfef2bf4944dd6be32c45e66`, `dev-docs/CompositionLaws.md` (DRAFT revision 1), `CompositionLawsProbes.md` and `CurrentProgramCheckpoint.md` entry, 18 December 2026

**Baseline:** Astichi Lean `c07fd6d2ab1446c81525fc9be964e4c10a30936e`, Astichi `eef76bd8e8633b330486623e7da2617a0a8acf66`. Committed sources via `git show HEAD:` and `git diff`.

**Date:** 18 December 2026

**Axis:** Safety across staging, supplier selection, evidence loss and serialization. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: GO** — no blocking design findings. Runtime acceptance remains open.

---

## Prior-finding closure table

Independently reran both original Safety witnesses in memory on both engines.

| Safety ID | Revised prediction and observed evidence | Design status |
|---|---|---|
| P2-1 | §4 distinguishes fresh input from preservation. Direct suffix history rejects, ordinary import gives `(33,33,44)`. Both fresh bodies give that tuple under authored compilation and both provenance settings. Legacy text alone cannot certify either history. | Closed |
| P2-2 | L4 gives explicit wiring precedence. Outer pass, outer import and independently bound child each returned 22 with wiring, 7 or 5 without. Equalizing the local to 22 leaves the wrong declaration detectable by §3. | Closed |

## Changed-range analysis

Since `38d71fa799791c7e0b61155e0036fde1f173e830`, L1 fixes the expected order across cuts, L4 specifies precedence, §4 separates claims and §6 splits capture witnesses. Parameter histories returned 11 and 22 directly, both 11 fresh, always 42 for constant fills. Only the staged `y=5` collision exposed failures across the reader variants. No new architectural cause identified.

## 0. Evidence base

Verified both HEADs before and after. Read draft lines 1–466, probes 1–148, checkpoint diff, both prior design reviews and RemPlan-1, observer and function contracts, Decision-2, observer remediation plans, State reviews 1/2 and Code review 1. Checked Astichi’s active summary, coding rules, observer requirements 1–7 and reference pages on markers, hygiene, ordering and emission.

Python 3.14.3, Python and native modes, fresh producer export. Probe A reproduced 11 and five staged-reuse failures per mode. Probe B reproduced identical bodies and differing direct results. Shared lowering remains possible. No Lean rerun.

## Problem, requirement provenance, and scope

The operator requested broader design and independent review after agreement on wrong compositions. Requirements 2–7 justify checking actual Astichi decisions against independent expectations and rejecting missing evidence. Local rules and fixture proposals suffice. Only Astichi Lean `dev-docs` is authorized for revision. Runtime, Astichi, YIDL and Lifecycle remain read-only. No dependency or format prerequisite emerged.

## 2. Invariant analysis

| Prior State ID | Design coverage |
|---|---|
| P0-1 | L1/L4 count two swaps yielding 11 and one retained swap yielding 22. |
| P0-2 | L5 protects 22 across both sibling orders and permits shared 5. |
| P0-3 | L3/§4 reject visible completed/open overlap even fresh. |
| P0-4 | §3 withholds unsupported symbolic forwarding in both orders. |
| P2-1 | L6/§3 require predecessor and supplier through overlays. |

An inventory bijection rejects coordinated selection and output deletion against fixed inputs. Unsupported versions, foreign events and failed callbacks cannot produce a stronger result. Claim identity prevents silent downgrade.

## 3. Risks and next action

**Separate runtime finding.** In `fn(x)` put `v=astichi_pass(x)` solely inside fallback `a`, bind `x→y`, then place an outer pass of `x` at `b`. Replace `a` with `v=0`. Both engines returned 22 from `fn(7)` directly and staged, ordinary and observed. The observed candidate still cited the discarded supplier. L2/L4 require 7 after replacement and 22 with fallback active. Retain this witness for separately authorized supplier remediation. It does not block the design.

Accept the revised design for planning within its stated boundary.
