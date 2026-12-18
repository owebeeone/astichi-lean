# CompositionLaws — CONSISTENCY-AXIS REVIEW

**Review object:** Astichi Lean `c909bea1baf0c9e3cfef2bf4944dd6be32c45e66`, `dev-docs/CompositionLaws.md` DRAFT revision 1, `CompositionLawsProbes.md` and `CurrentProgramCheckpoint.md` entry, 18 December 2026

**Baseline:** Astichi Lean `c07fd6d2ab1446c81525fc9be964e4c10a30936e`, Astichi `eef76bd8e8633b330486623e7da2617a0a8acf66`. Committed sources via `git show HEAD:` and `git diff`.

**Date:** 18 December 2026

**Axis:** Consistency and Surface. Independent, adversarial, read-only. The other axis runs in parallel. Nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: GO** — zero open design findings. Runtime acceptance remains separate.

---

## Prior-finding closure table

I reran each original Consistency witness in both engine modes. Closure concerns the specification only.

| ID | Independent replay and revised expectation | Design status |
|---|---|---|
| P2-1 | All three readers returned 22 with explicit wiring and 7 or 5 without it. L4 chooses the explicit route even when the local value equals 22. Section 3 rejects substituting that losing route. | Closed |
| P2-2 | Direct parameter histories returned 11 and 22. Both reloads and freshly authored bodies returned 11. Constant fills returned 42 throughout. Section 4 refuses historical certification from either text alone. | Closed |
| P3-1 | Staged `renamed=5` passed all four combinations. Staged `y=5` and direct `renamed=5` exposed capture and unbound errors through reload. Section 6 separately requires 22 for each private case. | Closed |

## Changed-range analysis

Since `38d71fa799791c7e0b61155e0036fde1f173e830`, L1 fixes the reference order across cuts, L4 defines supplier priority and section 4 separates fresh compilation from preservation. The revised controls address the previous architectural cause of competing supplier roles and the known loss of source information. **No new architectural cause identified.**

## 0. Evidence base

Verified both HEADs before and after. Read the complete draft and probes, checkpoint lines 5–56, previous design reviews and plan, paired contracts, Decision-2, RemPlan-1/2, Code and State reviews, Astichi requirements 1–7, active summary §§1–2 and 5, and applicable references. Inspected `examples/composition.py:56–485`, `observer.py:101–240` and `evidence.py:41–98`.

Python 3.14.3 in both modes reproduced Probe A’s 11 and five failures, Probe B and the erased-suffix import pair. Only the first original rejected `y→z`. Both fresh versions returned `(33,33,44)`. No Lean checker rerun.

## Problem, requirement provenance, and scope

The operator requested broader design and independent review following recurrent false compositions. Requirements 2–7 justify checking actual Astichi decisions against independent expectations. The proposed finite relation addresses agreement on wrong answers while retaining trusted extraction. Local rules and fixtures suffice. Only Astichi Lean `dev-docs` is authorized for revision. Runtime, Astichi, YIDL and Lifecycle remain read-only. No dependency or format prerequisite emerged.

## Surface

Read `README.md:52–94` and Astichi `docs/reference/materialize-and-emit.md:3–64` cold. Named swap and default whole-module sessions generated candidates. Context exit ends observation. Section 3 specifies failure and recovery. Section 4 introduces no new switch or implicit downgrade.

## 2. Invariant analysis

| Prior Code ID | Required control |
|---|---|
| P0-1 | Two real swaps yield 11, one retained swap yields 22 |
| P0-2 | Both staged reader forms avoid private `y` |
| P0-3 | Function import and pass both yield 22 |
| P2-1 | Only the relocated return retains its origin |
| P2-2 | Both addresses preserve one return and separate cached 42/17 |
| P3-1 | Both projection forms are specified |

L1 detects the observed staged tie reversal. L2 distinguishes an empty replacement yielding 3 from a missing fallback external raising `ValueError`. No superseded clause found.

## 3. Risks and next action

**Separate runtime follow-up.** In `fn(x)` put the only `astichi_pass(x)` in a fallback, bind `x→y`, then replace it with an outer pass of `x`. Both engines returned 22 for `fn(7)`. L2 excludes the discarded supplier, leaving 7 under L4. The dormant identifier inventory also differed between engines. Investigate selection before forwarding and compare inventories under separate authorization. This challenges runtime correctness without blocking design review.

Record the design verdict and retain the runtime gate.
